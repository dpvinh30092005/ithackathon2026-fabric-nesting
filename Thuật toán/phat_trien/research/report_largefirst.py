"""Report measured large-first experiments; never launch a solver.

Run from anywhere with the repository's Python wrapper.  Missing/partial CSVs are
reported as progress, and cannot select a configuration or support comparisons.
"""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime, timezone
import csv
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUN_REL = Path("runs/largefirst_20261213")
SPLIT_REL = Path("research/largefirst_split_20261213.json")
CONFIGS = ("contact", "large25", "large50")
CANDIDATES = CONFIGS[1:]
RATIOS = {"large25": 0.25, "large50": 0.5}
WA_TOLERANCE = 0.01  # mm², the tie tolerance documented in docs/SPEC.md
COMMON_ARGS = ["--threads", "2", "--time", "20.0", "--seed", "1",
               "--variants", "32", "--param", "startSort=1",
               "--param", "contactSamples=2"]


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def load_split(root):
    split = read_json(root / SPLIT_REL)
    if split.get("seed") != 1313:
        raise ValueError("authoritative split must have seed 1313")
    for group in ("train", "holdout"):
        names = split.get(group, [])
        if len(names) != 500 or len(set(names)) != 500:
            raise ValueError(f"{group}: expected exactly 500 unique filenames")
        if any(Path(name).name != name or not name.endswith(".json") for name in names):
            raise ValueError(f"{group}: invalid dataset filename")
    if set(split["train"]) & set(split["holdout"]):
        raise ValueError("train and holdout overlap")
    return split


def boolean(value):
    if value not in ("True", "False", "true", "false"):
        raise ValueError(f"invalid Boolean {value!r}")
    return value.lower() == "true"


def numeric(value, name):
    result = float(value)
    if not math.isfinite(result) or result < 0:
        raise ValueError(f"invalid {name}: {value!r}")
    if name == "n" and not result.is_integer():
        raise ValueError(f"noninteger n: {value!r}")
    return int(result) if name == "n" else result


def summarize(rows):
    if not rows:
        return None
    count = len(rows)
    return {
        "files": count,
        "valid": sum(row["valid"] for row in rows),
        "timeouts": sum(row["timeout"] for row in rows),
        "total_n": sum(row["n"] for row in rows),
        "mean_n": sum(row["n"] for row in rows) / count,
        "total_WA": math.fsum(row["WA"] for row in rows),
        "mean_time_s": math.fsum(row["time_s"] for row in rows) / count,
        "max_time_s": max(row["time_s"] for row in rows),
    }


def check_metadata(path, expected, config):
    """Check the recorded protocol, without treating an executable path as a hash."""
    errors = []
    try:
        meta = read_json(path)
        signature = meta["signature"]
        args = signature["solver_args"]
        wanted = list(COMMON_ARGS)
        if config in RATIOS:
            # Accept the equivalent textual forms 0.5 / 0.50 and 20 / 20.0.
            wanted += ["--large-first", str(RATIOS[config])]
        actual = list(args)
        for values in (actual, wanted):
            for flag in ("--time", "--large-first"):
                if flag in values:
                    pos = values.index(flag) + 1
                    values[pos] = str(float(values[pos]))
        if actual != wanted:
            errors.append("solver_args differ from the 20 s / 2-thread protocol")
        if meta.get("solver_args", args) != args:
            errors.append("top-level solver_args differ from the signature")
        if meta.get("jobs") != 8:
            errors.append("jobs is not 8")
        if Path(str(meta.get("solver", "")).replace("\\", "/")).name != "nest_largefirst.exe":
            errors.append("recorded solver is not nest_largefirst.exe")
        digest = signature.get("solver_sha256", "")
        if len(digest) != 64 or any(c not in "0123456789abcdef" for c in digest.lower()):
            errors.append("missing or malformed solver SHA-256")
        inputs = signature.get("inputs", {})
        if set(inputs) != set(expected):
            errors.append("signed input filenames differ from the fixed split")
        if any(not isinstance(v, str) or len(v) != 64 for v in inputs.values()):
            errors.append("missing or malformed input SHA-256")
        files = meta.get("files", [])
        if len(files) != len(expected) or set(files) != set(expected):
            errors.append("metadata files differ from the fixed split")
        dimensions = meta.get("input_sheet_dimensions", {})
        if any(dimensions.get(n) != {"L": 6000, "W": 1500} for n in expected):
            errors.append("recorded original sheets are not all 6000 × 1500 mm")
        return {"ok": not errors, "errors": errors,
                "solver_sha256": digest, "input_sha256": inputs,
                "solver_args": args, "jobs": meta.get("jobs"),
                "hard_timeout_s": meta.get("timeout")}
    except (OSError, ValueError, KeyError, TypeError, IndexError) as error:
        return {"ok": False, "errors": [f"cannot verify meta.json: {error}"]}


def load_run(root, group, config, expected):
    rel = RUN_REL / group / config
    path = root / rel / "results.csv"
    result = {"group": group, "config": config, "csv": (rel / "results.csv").as_posix(),
              "expected_files": len(expected), "csv_exists": path.exists(),
              "complete": False, "issues": [], "rows": [], "summary": None}
    if not result["csv_exists"]:
        result["status"] = "missing"
        return result
    try:
        with path.open(encoding="utf-8-sig", newline="") as source:
            reader = csv.DictReader(source)
            required = {"file", "n", "WA", "time_s", "valid", "timeout"}
            if not required <= set(reader.fieldnames or []):
                raise ValueError("missing required CSV columns")
            for index, raw in enumerate(reader, 2):
                try:
                    row = {"file": raw["file"], "valid": boolean(raw["valid"]),
                           "timeout": boolean(raw["timeout"])}
                    for key in ("n", "WA", "time_s"):
                        row[key] = numeric(raw[key], key)
                    if not row["file"]:
                        raise ValueError("empty filename")
                    result["rows"].append(row)
                except (ValueError, TypeError) as error:
                    result["issues"].append(f"CSV line {index}: {error}")
    except (OSError, ValueError, csv.Error) as error:
        result["issues"].append(f"cannot read CSV: {error}")
    names = Counter(row["file"] for row in result["rows"])
    result["missing_files"] = sorted(set(expected) - names.keys())
    result["unexpected_files"] = sorted(names.keys() - set(expected))
    result["duplicate_files"] = sorted(name for name, count in names.items() if count > 1)
    if result["unexpected_files"]:
        result["issues"].append("CSV includes files outside the fixed split")
    if result["duplicate_files"]:
        result["issues"].append("CSV includes duplicate filenames")
    result["complete"] = not result["missing_files"] and not result["issues"]
    result["status"] = "complete" if result["complete"] else "partial"
    result["metadata"] = check_metadata(root / rel / "meta.json", expected, config)
    # A partial sum can look deceptively good; publish coverage only until complete.
    if result["complete"]:
        result["summary"] = summarize(result["rows"])
    return result


def comparability(a, b):
    errors = []
    for run in (a, b):
        if not run["complete"]:
            errors.append(f"{run['group']}/{run['config']} is {run['status']}")
        elif not run.get("metadata", {}).get("ok"):
            errors.append(f"{run['group']}/{run['config']}: metadata cannot verify protocol")
    if errors:
        return errors
    for key, label in (("solver_sha256", "executable SHA-256"), ("input_sha256", "input SHA-256")):
        if a["metadata"][key] != b["metadata"][key]:
            errors.append(f"{label} differs")
    return errors


def compare(a, b):
    """Positive savings/delta_n mean the candidate b improves on reference a."""
    errors = comparability(a, b)
    result = {"reference": a["config"], "candidate": b["config"], "group": a["group"],
              "available": not errors, "issues": errors}
    if errors:
        return result
    old = {row["file"]: row for row in a["rows"]}
    changes = []
    for row in b["rows"]:
        previous = old[row["file"]]
        changes.append({"file": row["file"], "reference_n": previous["n"], "candidate_n": row["n"],
                        "delta_n": row["n"] - previous["n"], "reference_WA": previous["WA"],
                        "candidate_WA": row["WA"], "WA_saved": previous["WA"] - row["WA"]})
    wa_a, wa_b = a["summary"]["total_WA"], b["summary"]["total_WA"]
    result.update({"files": len(changes), "reference_WA": wa_a, "candidate_WA": wa_b,
                   "WA_saved": wa_a - wa_b,
                   "WA_reduction_pct": (wa_a - wa_b) / wa_a * 100 if wa_a else None,
                   "delta_total_n": sum(row["delta_n"] for row in changes),
                   "wins": sum(row["WA_saved"] >= WA_TOLERANCE for row in changes),
                   "losses": sum(row["WA_saved"] <= -WA_TOLERANCE for row in changes),
                   "same": sum(abs(row["WA_saved"]) < WA_TOLERANCE for row in changes),
                   "n_increased": sum(row["delta_n"] > 0 for row in changes),
                   "n_decreased": sum(row["delta_n"] < 0 for row in changes),
                   "n_same": sum(row["delta_n"] == 0 for row in changes),
                   "top_savings": sorted((r for r in changes if r["WA_saved"] >= WA_TOLERANCE),
                                         key=lambda r: (-r["WA_saved"], r["file"]))[:5],
                   "top_regressions": sorted((r for r in changes if r["WA_saved"] <= -WA_TOLERANCE),
                                             key=lambda r: (r["WA_saved"], r["file"]))[:3]})
    return result


def archive_change(root):
    before_path = root / RUN_REL / "best_before.json"
    after_path = root / "runs/best_all_20261212/manifest.json"
    if not before_path.exists() or not after_path.exists():
        return None
    try:
        before, after = read_json(before_path), read_json(after_path)
        common = sorted(before.keys() & after.keys())
        changes = [{"file": n, "reference_n": numeric(before[n]["n"], "n"),
                    "candidate_n": numeric(after[n]["n"], "n"),
                    "WA_saved": numeric(before[n]["WA"], "WA") - numeric(after[n]["WA"], "WA")}
                   for n in common]
        wa_before = math.fsum(float(before[n]["WA"]) for n in common)
        wa_after = math.fsum(float(after[n]["WA"]) for n in common)
        return {"common_files": len(common), "before_files": len(before), "after_files": len(after),
                "added_files": sorted(after.keys() - before.keys()),
                "removed_files": sorted(before.keys() - after.keys()),
                "WA_before": wa_before, "WA_after": wa_after, "WA_saved": wa_before - wa_after,
                "WA_reduction_pct": (wa_before - wa_after) / wa_before * 100 if wa_before else None,
                "delta_total_n": sum(r["candidate_n"] - r["reference_n"] for r in changes),
                "wins": sum(r["WA_saved"] >= WA_TOLERANCE for r in changes),
                "losses": sum(r["WA_saved"] <= -WA_TOLERANCE for r in changes),
                "same": sum(abs(r["WA_saved"]) < WA_TOLERANCE for r in changes)}
    except (OSError, ValueError, TypeError, KeyError) as error:
        return {"error": str(error)}


def collect_report(root=ROOT, winner_override=None):
    split = load_split(root)
    train = {config: load_run(root, "train", config, split["train"]) for config in CONFIGS}
    comparisons = {f"train/{c}": compare(train["contact"], train[c]) for c in CANDIDATES}
    eligible = all(c["available"] for c in comparisons.values())
    selection = {"available": eligible,
                 "rule": "Candidates ranked by total WA, mean time, then config name; holdout is never used to select."}
    chosen = None
    if eligible:
        ranked = sorted(CANDIDATES, key=lambda c: (train[c]["summary"]["total_WA"],
                                                 train[c]["summary"]["mean_time_s"], c))
        chosen = ranked[0]
        selection.update({"winner": chosen, "ranking": ranked,
                          "beats_contact_on_train_WA": comparisons[f"train/{chosen}"]["WA_saved"] >= WA_TOLERANCE})
    if winner_override and chosen and winner_override != chosen:
        selection["override_issue"] = f"requested {winner_override} differs from train choice {chosen}"
    selected = winner_override or chosen
    holdout_configs = ("contact", selected) if selected else CONFIGS
    holdout = {config: load_run(root, "holdout", config, split["holdout"]) for config in holdout_configs}
    if chosen and not selection.get("override_issue"):
        comparisons[f"holdout/{chosen}"] = compare(holdout["contact"], holdout[chosen])
        # Holdout must retain the same binary/options used to choose this candidate.
        for config in ("contact", chosen):
            h = holdout[config].get("metadata", {})
            t = train[config].get("metadata", {})
            if h.get("solver_sha256") and h.get("solver_sha256") != t.get("solver_sha256"):
                comparisons[f"holdout/{chosen}"]["available"] = False
                comparisons[f"holdout/{chosen}"]["issues"].append("holdout executable differs from train")
    new_records = None
    records_path = root / RUN_REL / "largefirst_new_records.json"
    if records_path.exists():
        new_records = read_json(records_path)
    return {"generated_at_utc": datetime.now(timezone.utc).isoformat(),
            "split": {"path": SPLIT_REL.as_posix(), "seed": split["seed"],
                      "train_files": len(split["train"]), "holdout_files": len(split["holdout"]),
                      "new_dataset": False},
            "protocol": {"time_s": 20, "jobs": 8, "threads": 2, "solver_seed": 1,
                         "solver": "nest_largefirst.exe", "sheet_mm": [6000, 1500]},
            "runs": {f"train/{k}": v for k, v in train.items()} | {f"holdout/{k}": v for k, v in holdout.items()},
            "selection": selection, "comparisons": comparisons, "archive_change": archive_change(root),
            "new_records": new_records}


def percentage(value):
    return "n/a" if value is None else f"{value:+.3f}%"


def render_report(report):
    selection = report["selection"]
    holdout = next((c for key, c in report["comparisons"].items() if key.startswith("holdout/")), None)
    lines = ["# Thử nghiệm large-first ngày 13/12/2026", "",
             f"Báo cáo tạo từ CSV tại {report['generated_at_utc']}. "
             "Đây là các lượt chạy mới trên 1.000 JSON gốc đã có, không phải 1.000 dữ liệu mới. "
             "500 file tuning chọn ngưỡng và 500 file holdout đánh giá cấu hình trong thí nghiệm này; "
             "các file này có thể đã xuất hiện trong thí nghiệm cũ.", "",
             "## Kết luận hiện có", ""]
    if not selection["available"]:
        lines += ["**Chưa đủ kết quả hoàn tất để chọn ngưỡng.** Không xếp hạng từ tổng WA của các lượt còn thiếu file.", ""]
    else:
        chosen = selection["winner"]
        train_result = report["comparisons"][f"train/{chosen}"]
        lines += [f"Chọn **{chosen}** trong hai cấu hình large-first theo tổng WA trên 500 file tuning "
                  "(hòa tổng WA thì xét thời gian trung bình, sau đó tên cấu hình). "
                  f"So với contact, chênh WA tiết kiệm {train_result['WA_saved']:,.2f} mm² "
                  f"({percentage(train_result['WA_reduction_pct'])}; số âm nghĩa là WA tăng); "
                  f"chênh tổng số bộ {train_result['delta_total_n']:+d}. "
                  "Đây chỉ là cấu hình tốt hơn trong hai ngưỡng large-first, không đồng nghĩa tốt hơn contact.", ""]
        if selection.get("override_issue"):
            lines += [f"**Không đánh giá holdout:** {selection['override_issue']}.", ""]
        elif holdout and holdout["available"]:
            direction = "giảm" if holdout["WA_saved"] >= 0 else "tăng"
            lines += [f"Trên **500 file holdout**, {chosen} so với contact: "
                      f"WA {direction} **{abs(holdout['WA_saved']):,.2f} mm²** "
                      f"(**{abs(holdout['WA_reduction_pct']):.3f}%**); "
                      f"{holdout['wins']} thắng / {holdout['losses']} thua / {holdout['same']} hòa theo WA; "
                      f"chênh tổng số bộ **{holdout['delta_total_n']:+d}**.", ""]
            if holdout["WA_saved"] < 0:
                lines += ["**Không chọn large-first làm mặc định:** tổng vải thừa cao hơn contact, "
                          "dù có một số case được lợi. Giữ riêng các lời giải tốt hơn từng file.", ""]
        else:
            lines += ["**Chưa có so sánh holdout hoàn tất và xác minh được cùng giao thức.**", ""]
    lines += ["## Các lượt đã đo", "",
              "Chỉ đưa tổng WA, số bộ và thời gian vào bảng khi CSV có đúng toàn bộ 500 tên file của nhóm, "
              "không trùng và đọc được. “Một phần” chỉ thể hiện tiến độ. "
              "Kết quả có metadata không khớp vẫn được ghi nhận nhưng không dùng để chọn/so sánh.", "",
              "| Nhóm / cấu hình | Tiến độ | Giao thức | Hợp lệ | Tổng bộ | Bộ/file | Tổng WA (mm²) | TB / max (s) | Timeout |",
              "|---|---:|---|---:|---:|---:|---:|---:|---:|"]
    for key, run in report["runs"].items():
        count = len(run["rows"])
        label = f"[{key}](../{run['csv']})" if run["csv_exists"] else key
        state = "Hoàn tất" if run["complete"] else "Một phần" if run["csv_exists"] else "Chưa có CSV"
        verified = "Khớp" if run.get("metadata", {}).get("ok") else "Chưa xác minh"
        summary = run["summary"]
        metrics = (f"{summary['valid']}/500 | {summary['total_n']:,} | {summary['mean_n']:.3f} | "
                   f"{summary['total_WA']:,.2f} | {summary['mean_time_s']:.2f} / {summary['max_time_s']:.2f} | {summary['timeouts']}"
                   if summary else "— | — | — | — | — | —")
        lines.append(f"| {label} | {state}: {count}/500 | {verified} | {metrics} |")
    lines += ["", "## So sánh cùng tập file và ngân sách", "",
              "Thắng/thua/hòa xét WA (hòa khi chênh < 0,01 mm²). WA = L × W − n × A_bộ; "
              "tổng số bộ được báo riêng vì diện tích một bộ khác nhau giữa các file. "
              "Tiết kiệm WA và chênh số bộ dương nghĩa là cấu hình mới tốt hơn đối chứng.", ""]
    for key, comparison in report["comparisons"].items():
        if not comparison["available"]:
            lines += [f"- **{key}: chưa so sánh** — {'; '.join(comparison['issues'])}."]
            continue
        lines += [f"- **{key} so với contact:** WA tiết kiệm {comparison['WA_saved']:,.2f} mm² "
                  f"({percentage(comparison['WA_reduction_pct'])}); "
                  f"{comparison['wins']} thắng / {comparison['losses']} thua / {comparison['same']} hòa; "
                  f"chênh tổng số bộ {comparison['delta_total_n']:+d} "
                  f"({comparison['n_increased']} file tăng / {comparison['n_decreased']} giảm / {comparison['n_same']} bằng)."]
    for key, comparison in report["comparisons"].items():
        if not comparison["available"]:
            continue
        if comparison["candidate"] != selection.get("winner"):
            continue
        # Prefer held-out examples once they exist; all comparisons remain in JSON.
        if comparison["group"] == "train" and holdout and holdout["available"]:
            continue
        for field, title in (("top_savings", "File tiết kiệm WA nhiều nhất"), ("top_regressions", "File giảm chất lượng nhiều nhất")):
            if not comparison[field]:
                continue
            lines += ["", f"### {title}: {key}", "",
                      "| File | Bộ contact → mới | Chênh bộ | WA tiết kiệm (mm²) |",
                      "|---|---:|---:|---:|"]
            for row in comparison[field]:
                layout = f"../{RUN_REL.as_posix()}/{comparison['group']}/{comparison['candidate']}/out/{row['file']}"
                lines.append(f"| [{row['file']}]({layout}) | {row['reference_n']} → {row['candidate_n']} | "
                             f"{row['delta_n']:+d} | {row['WA_saved']:+,.2f} |")
    issues = []
    for key, run in report["runs"].items():
        issues += [f"- `{key}`: {problem}." for problem in run["issues"]]
        issues += [f"- `{key}`: {problem}." for problem in run.get("metadata", {}).get("errors", [])]
    if issues:
        lines += ["", "## Điểm chưa xác minh", ""] + issues
    lines += ["", "## Thiết kế và thay đổi thứ tự xếp", "",
              "Danh sách cố định: [largefirst_split_20261213.json](../research/largefirst_split_20261213.json), "
              "seed 1313, hai nhóm không giao nhau. Chọn ngưỡng chỉ dùng tuning; holdout không tham gia chọn. "
              "Cả ba cấu hình dùng cùng `nest_largefirst.exe`, seed solver 1, `--time 20`, "
              "8 tiến trình × 2 luồng. Thời gian trong bảng là wall time đo thực tế, bao gồm khởi động/ghi kết quả; "
              "giới hạn cứng của công cụ benchmark được lưu riêng trong meta.json, không phải ngân sách tìm kiếm 20 giây.", "",
              "| Cấu hình | Tham số ngoài `--time 20 --threads 2 --seed 1` |",
              "|---|---|",
              "| contact | `--variants 32 --param startSort=1 --param contactSamples=2` |",
              "| large25 | như contact, thêm `--large-first 0.25` |",
              "| large50 | như contact, thêm `--large-first 0.50` |", "",
              "Với diện tích gốc từng loại mảnh, lấy `maxArea` là diện tích lớn nhất; loại có "
              "`area >= maxArea × ngưỡng` thuộc nhóm lớn. Duyệt nhóm lớn theo ưu tiên giảm dần hiện có, "
              "mỗi vòng lấy một bản sao của từng loại còn hoạt động, đến khi đủ `quantity × N` của mọi loại lớn. "
              "Sau đó xếp toàn bộ nhóm nhỏ thành khối theo ưu tiên giảm dần. `N` là số bộ đang thử; "
              "“một bản sao mỗi lượt” không giả định các loại có cùng quantity.", "",
              "Hai pha dùng cùng BLF instance và cùng danh sách vật cản; nhóm nhỏ tiếp tục tìm từ `x0 = 0`, "
              "nên có thể lấp khe cũ trên cả tấm vải. “Nhỏ sau cùng” chỉ là **thứ tự đặt**, "
              "không phải yêu cầu đặt nhóm nhỏ ở bên phải. Mỗi loại vẫn có đủ `quantity × N` bản sao. "
              "Tấm vải gốc vẫn là **6000 × 1500 mm**; "
              "không đổi đường viền, kích thước, số lượng mảnh hoặc khe 1 mm. "
              "Đây là heuristic thay thứ tự khởi tạo, sau đó vẫn dùng tìm kiếm contact/GLS hiện có.", "",
              "## Cách hiểu và giới hạn", "",
              "Mỗi cấu hình được đo một lượt/seed; lịch CPU và thời điểm dừng có thể làm kết quả dao động. "
              "Chưa có bằng chứng đạt tối ưu toàn cục hoặc thắng trên mọi test ẩn. "
              "Tập holdout chỉ độc lập với bước chọn ngưỡng của thí nghiệm này, không phải dữ liệu chưa từng xem "
              "trong toàn bộ quá trình phát triển. Không cộng kết quả tuning với holdout rồi gọi đó là "
              "1.000 đánh giá độc lập.", "",
              "Cột hợp lệ dựa trên kết quả `tools/checker.py` do benchmark ghi vào CSV. "
              "Báo cáo chỉ đọc các số đo và metadata đã lưu; không tự chạy lại solver hoặc validator. "
              "Lời giải lỗi/timeout được công cụ benchmark chấm `n = 0`, `WA = L × W`.", ""]
    archive = report["archive_change"]
    records = report.get("new_records")
    if records:
        lines += ["## Case thành công riêng lẻ", "",
                  f"Qua các cấu hình/ngưỡng đã thử có {records['distinct_largefirst_wins_over_same_budget_contact']} "
                  "file khác nhau mà large-first vượt contact ở cùng 20 giây. Đây là phép hợp kết quả nhiều cấu hình, "
                  "không phải thành tích của một cấu hình duy nhất.", "",
                  f"Trong đó {records['records_beyond_both_old_best_and_current_contact']} file có số bộ "
                  "vượt cả kho cũ lẫn đối chứng contact của lượt này. Các kỷ lục cũ này đến từ lượt phase-1-only "
                  "15 giây, nên không gọi đây là thắng một bản chạy 60/120 giây. "
                  "[Danh sách và nguồn đối chứng](../runs/largefirst_20261213/largefirst_new_records.json).", "",
                  "Ví dụ holdout `set_000873`: contact 7 bộ → large50 8 bộ, WA giảm 874.600,88 mm². "
                  "Cả hai cùng ngân sách 20 giây và đã qua checker. "
                  "[Hình so sánh](../research/visuals/largefirst_holdout_large50_set_000873_comparison.png).", "",
                  "Hướng xem xét tiếp: giữ các biến thể cũ và chỉ thêm thử nghiệm xen kẽ một cặp mảnh lớn "
                  "có hình dạng/số lượng gần nhau. Đây là giả thuyết, chưa được đo trong lượt này.", ""]
    if archive and not archive.get("error"):
        lines += ["## Thay đổi kho best offline — ngân sách hỗn hợp", "",
                  "So [best_before.json](../runs/largefirst_20261213/best_before.json) với "
                  "[manifest hiện tại](../runs/best_all_20261212/manifest.json) trên các tên file chung. "
                  "Kho chọn lời giải tốt nhất từ nhiều lượt/ngân sách; số liệu này không phải benchmark "
                  "cùng 20 giây và không quy toàn bộ cải thiện cho large-first.", "",
                  f"{archive['common_files']:,} file chung: tổng WA {archive['WA_before']:,.2f} → {archive['WA_after']:,.2f} mm²; "
                  f"tiết kiệm {archive['WA_saved']:,.2f} mm² ({percentage(archive['WA_reduction_pct'])}); "
                  f"chênh tổng số bộ {archive['delta_total_n']:+d}; "
                  f"{archive['wins']} tốt hơn / {archive['losses']} kém hơn / {archive['same']} bằng. "
                  f"Thêm {len(archive['added_files'])} file, mất {len(archive['removed_files'])} file; "
                  "các file thêm/mất không nằm trong tổng chênh trên.", ""]
    elif archive:
        lines += [f"Không đọc được chênh kho best: {archive['error']}.", ""]
    lines += ["## Tạo lại báo cáo", "", "Tại thư mục `phat_trien`:", "", "```powershell",
              ".\\scripts\\python.ps1 research/report_largefirst.py --check",
              ".\\scripts\\python.ps1 research/report_largefirst.py", "```", "",
              "`--check` chỉ in trạng thái, không ghi file. Lệnh thường ghi báo cáo này và "
              "[report_summary.json](../runs/largefirst_20261213/report_summary.json). "
              "Có thể chạy lại trong lúc benchmark đang chạy: CSV còn thiếu chỉ được báo là một phần.", ""]
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--winner", choices=CANDIDATES, help="record an explicit winner; must match train ranking")
    parser.add_argument("--check", action="store_true", help="show status only; do not write reports")
    args = parser.parse_args(argv)
    report = collect_report(winner_override=args.winner)
    # Per-row measurements already live in CSV; keep the summary compact and traceable.
    for run in report["runs"].values():
        run["measured_files"] = len(run["rows"])
    markdown = render_report(report)
    compact = json.loads(json.dumps(report))
    for run in compact["runs"].values():
        del run["rows"]
        metadata = run.get("metadata", {})
        if "input_sha256" in metadata:
            metadata["signed_input_files"] = len(metadata.pop("input_sha256"))
    if args.check:
        print(json.dumps({"runs": {k: {"status": v["status"], "files": v["measured_files"],
                                        "protocol_ok": v.get("metadata", {}).get("ok", False)}
                                   for k, v in compact["runs"].items()},
                          "selection": compact["selection"]}, indent=2, ensure_ascii=False))
        return 0
    (ROOT / "docs").mkdir(exist_ok=True)
    (ROOT / RUN_REL).mkdir(parents=True, exist_ok=True)
    (ROOT / "docs/LARGE_FIRST_20261213.md").write_text(markdown, encoding="utf-8")
    (ROOT / RUN_REL / "report_summary.json").write_text(
        json.dumps(compact, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8")
    print("Wrote docs/LARGE_FIRST_20261213.md and runs/largefirst_20261213/report_summary.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
