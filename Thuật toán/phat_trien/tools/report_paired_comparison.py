"""Verify and summarize the complete paired leader/contact campaign by cloth dimensions."""
import csv
import hashlib
import json
import argparse
from collections import defaultdict
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
DEFAULT_RUN=ROOT/"runs/leader_vs_contact_20261214"
DEFAULT_TABLE=ROOT/"data/leader_vs_contact_20261214"
FROZEN_LEADER_BINARY_SHA256="666a308e89edef55533afcac7718e7ff6fc4e2edf8eb6b732b7f5ed172d76f07"
FROZEN_LEADER_BINARY_SHA256="666a308e89edef55533afcac7718e7ff6fc4e2edf8eb6b732b7f5ed172d76f07"


def load(run_root,group,config):
    folder=run_root/group/config
    meta=json.loads((folder/"meta.json").read_text(encoding="utf-8"))
    rows=list(csv.DictReader((folder/"results.csv").open(encoding="utf-8")))
    return meta,rows


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--run-dir",type=Path,default=DEFAULT_RUN)
    ap.add_argument("--data-dir",type=Path,default=DEFAULT_TABLE)
    ap.add_argument("--split-file",type=Path,default=ROOT/"research/leader_vs_contact_split_20261214.json")
    ap.add_argument("--manifest-file",type=Path,default=None)
    ap.add_argument("--markdown",type=Path,default=ROOT/"docs/LEADER_VS_CONTACT_20261214.md")
    args=ap.parse_args()
    run_root=args.run_dir.resolve();data_dir=args.data_dir.resolve();split_path=args.split_file.resolve()
    protocol=json.loads((run_root/"protocol.json").read_text(encoding="utf-8"))
    if protocol["programs"]["leader"]["sha256"] != FROZEN_LEADER_BINARY_SHA256:
        raise ValueError("leader executable differs from the frozen upstream binary")
    if protocol.get("scheduling") != "for each input, leader and contact processes start concurrently; pair results are committed together":
        raise ValueError("run did not execute both algorithms simultaneously per input")
    split=json.loads(split_path.read_text(encoding="utf-8"))
    manifest_path=args.manifest_file.resolve() if args.manifest_file else (split_path.parent/"manifest.json")
    input_manifest=json.loads(manifest_path.read_text(encoding="utf-8"))
    source={r["file"]:r for r in input_manifest["records"]}
    report={"inputs":800,"solver_outputs_checked":1600,"all_outputs_valid":True,
        "paired_input_hashes_verified":True,"distinct_input_hashes":len(set(r["sha256"] for r in input_manifest["records"])),
        "fabric_size_left_as_given":True,"protocol":{"time_budget_s":20,"threads":1,"seed":1,"paired_solver_processes":2,
        "original_solver_sha256":protocol["programs"]["leader"]["sha256"],
        "development_solver_sha256":protocol["programs"]["contact"]["sha256"]},"groups":{}}
    for group in ("train","holdout"):
        expected=set(split[group])
        loaded={alg:load(run_root,group,alg) for alg in ("leader","contact")}
        for alg,(meta,_) in loaded.items():
            if meta.get("pair_concurrency")!=8:raise ValueError("expected exactly8 matched input pairs concurrently")
            if meta.get("solver_sha256") != protocol["programs"][alg]["sha256"]:
                raise ValueError(f"{group}/{alg}: run binary hash differs from campaign protocol")
        maps={}
        for alg,(meta,rows) in loaded.items():
            if meta.get("pair_concurrency") != 8:
                raise ValueError(f"paired concurrency mismatch: {group}/{alg}")
            if meta["time_budget_s"]!=20 or meta["threads"]!=1 or meta["solver_seed"]!=1:
                raise ValueError(f"protocol mismatch {group}/{alg}")
            if set(meta["input_sha256"])!=expected:raise ValueError(f"meta inputs mismatch {group}/{alg}")
            if len(rows)!=400 or {r["file"] for r in rows}!=expected:raise ValueError(f"run incomplete: {group}/{alg}")
            if len({r["file"] for r in rows})!=len(rows):raise ValueError(f"duplicate CSV rows: {group}/{alg}")
            for r in rows:
                name=r["file"]; raw=(data_dir/name).read_bytes()
                if hashlib.sha256(raw).hexdigest()!=meta["input_sha256"][name] or meta["input_sha256"][name]!=source[name]["sha256"]:
                    raise ValueError(f"paired input hashes differ: {group}/{alg}/{name}")
                d=json.loads(raw)
                if [d["L"],d["W"]]!=[source[name]["L"],source[name]["W"]]:raise ValueError(f"sheet changed: {name}")
                if r["valid"]!="True" or r["timeout"]!="False":raise ValueError(f"invalid/timeout: {group}/{alg}/{name}")
            maps[alg]={r["file"]:r for r in rows}
        by_size=defaultdict(lambda:{"cases":0,"leader_n":0,"contact_n":0,"leader_WA":0.0,"contact_WA":0.0,"wins":0,"losses":0,"ties":0,"delta_n":0})
        for name in sorted(expected):
            a,b=maps["leader"][name],maps["contact"][name]
            dim=[source[name]["L"],source[name]["W"]];key=f"{dim[0]}x{dim[1]}";bucket=by_size[key]
            na,nb=int(a["n"]),int(b["n"]);wa,wb=float(a["WA"]),float(b["WA"]);saved=wa-wb
            bucket["cases"]+=1;bucket["leader_n"]+=na;bucket["contact_n"]+=nb
            bucket["leader_WA"]+=wa;bucket["contact_WA"]+=wb;bucket["delta_n"]+=nb-na
            bucket["wins"]+=saved>=0.01;bucket["losses"]+=saved<=-0.01;bucket["ties"]+=abs(saved)<0.01
        wa_a=sum(x["leader_WA"] for x in by_size.values());wa_b=sum(x["contact_WA"] for x in by_size.values())
        allr=[]
        for size,b in sorted(by_size.items()):
            b["WA_saved"]=b["leader_WA"]-b["contact_WA"];b["WA_saved_pct"]=100*b["WA_saved"]/b["leader_WA"] if b["leader_WA"] else None
            allr.append((size,b))
        report["groups"][group]={"cases":400,"leader_valid":400,"contact_valid":400,"leader_total_n":sum(x["leader_n"] for x in by_size.values()),
            "contact_total_n":sum(x["contact_n"] for x in by_size.values()),"delta_total_n":sum(x["delta_n"] for x in by_size.values()),
            "leader_WA":wa_a,"contact_WA":wa_b,"WA_saved":wa_a-wa_b,"WA_saved_pct":100*(wa_a-wa_b)/wa_a if wa_a else None,
            "leader_mean_time_s":sum(float(r["time_s"]) for r in loaded["leader"][1])/400,
            "leader_max_time_s":max(float(r["time_s"]) for r in loaded["leader"][1]),
            "contact_mean_time_s":sum(float(r["time_s"]) for r in loaded["contact"][1])/400,
            "contact_max_time_s":max(float(r["time_s"]) for r in loaded["contact"][1]),
            "wins":sum(x["wins"] for x in by_size.values()),"losses":sum(x["losses"] for x in by_size.values()),
            "ties":sum(x["ties"] for x in by_size.values()),"by_dimension":dict(allr)}
    train=report["groups"]["train"]; holdout=report["groups"]["holdout"]
    wa_leader=train["leader_WA"]+holdout["leader_WA"]
    wa_contact=train["contact_WA"]+holdout["contact_WA"]
    report["combined_800_case_summary"]={"cases":800,
        "leader_total_n":train["leader_total_n"]+holdout["leader_total_n"],
        "contact_total_n":train["contact_total_n"]+holdout["contact_total_n"],
        "delta_total_n":train["delta_total_n"]+holdout["delta_total_n"],
        "leader_WA":wa_leader,"contact_WA":wa_contact,"WA_saved":wa_leader-wa_contact,
        "WA_saved_pct":100*(wa_leader-wa_contact)/wa_leader if wa_leader else None,
        "wins":train["wins"]+holdout["wins"],"losses":train["losses"]+holdout["losses"],
        "ties":train["ties"]+holdout["ties"],
        "note":"Descriptive combined total; holdout result remains the independent generalization check."}
    (run_root/"results_summary.json").write_text(json.dumps(report,indent=2,ensure_ascii=True)+"\n",encoding="utf-8")
    lines=["# Bảng so sánh ghép cặp: solver leader và NFP contact", "",
        "## Phạm vi", "",
        "Đã tạo bảng mới gồm 800 JSON dùng schema leader: 400 train và 400 holdout, lấy từ 800 case đa khổ chưa dùng ở lượt sàng lọc 100/100. "
        "Mỗi cặp gọi hai executable cùng lúc trên **cùng một file JSON gốc byte-for-byte**; hai process nhận đúng cùng L/W, vertices, quantity và seed. "
        "Các input đều là synthetic dimension augmentation, không phải hình rập mới/official data.", "",
        "Bản gốc chạy từ binary frozen `build/nest_baseline.exe`, đúng mã gốc leader đã lưu. "
        "Bản phát triển là `build/nest_contact.exe`. Ngân sách **20 giây/solver**, một luồng/process, seed 1, "
        "tối đa 16 solver process chạy cùng lúc. Mỗi output được chấm bằng `tools/checker.py` trên L/W trong JSON đó. "
        "Không có lệnh nào sửa kích thước vải hoặc hình học mảnh. Binary leader cũ không xử lý được path Windows có dấu; "
        "vì vậy hai bên chạy trên bản staging ASCII đã xác minh hash trùng byte với cùng một table. "
        "Các lượt khởi chạy trước bị lỗi đường dẫn hoặc bị xếp lần lượt đã được cách ly và loại khỏi report; "
        "chỉ `runs_paired` là kết quả cuối với hai solver đồng thời trên từng input.", "",
        "## Kết quả toàn nhóm", "",
        "| Split | Case hợp lệ L/C | Bộ L → C | Δ bộ | WA L (mm²) | WA C (mm²) | WA giảm | Thắng/thua/hòa | Thời gian L TB/max (s) | C TB/max (s) |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for group,s in report["groups"].items():
        direction="giảm" if s["WA_saved"]>=0 else "tăng"
        lines.append(f"| {group} | {s['leader_valid']}/400 · {s['contact_valid']}/400 | {s['leader_total_n']} → {s['contact_total_n']} | {s['delta_total_n']:+d} | {s['leader_WA']:,.2f} | {s['contact_WA']:,.2f} | {direction} {abs(s['WA_saved']):,.2f} ({abs(s['WA_saved_pct']):.2f}%) | {s['wins']}/{s['losses']}/{s['ties']} | {s['leader_mean_time_s']:.2f}/{s['leader_max_time_s']:.2f} | {s['contact_mean_time_s']:.2f}/{s['contact_max_time_s']:.2f} |")
    combined=report["combined_800_case_summary"]
    lines += ["", f"Train và holdout gộp mô tả: WA contact giảm {combined['WA_saved']:,.2f} mm² "
              f"({combined['WA_saved_pct']:+.2f}%), chênh {combined['delta_total_n']:+d} bộ, "
              f"{combined['wins']}/{combined['losses']}/{combined['ties']} thắng/thua/hòa. "
              "Đánh giá độc lập chính vẫn là dòng holdout riêng.", ""]
    lines += ["", "## Kết quả theo khổ vải", "", "Train:", "", "| Khổ | n | Δ bộ | WA giảm/tăng | Thắng/thua/hòa |","|---|---:|---:|---:|---:|"]
    for group,s in report["groups"].items():
        if group=="holdout":lines += ["", "Holdout:", "", "| Khổ | n | Δ bộ | WA giảm/tăng | Thắng/thua/hòa |","|---|---:|---:|---:|---:|"]
        for size,b in s["by_dimension"].items():
            direction="giảm" if b["WA_saved"]>=0 else "tăng"
            lines.append(f"| {size} | {b['cases']} | {b['delta_n']:+d} | {direction} {abs(b['WA_saved']):,.2f} mm² ({abs(b['WA_saved_pct']):.2f}%) | {b['wins']}/{b['losses']}/{b['ties']} |")
    lines += ["", "Mỗi file có WA riêng vì tổng diện tích mỗi bộ khác nhau; tổng WA tính bằng tổng các file của cùng split. "
        "Không so trực tiếp train với holdout. “Thắng” nghĩa tiết kiệm WA ≥0,01 mm², “hòa” khi chênh dưới 0,01 mm².", "",
        "## Lặp lại", "", "Bảng 800 input đã khóa tại `D:\\Hackathon\\leader_contact_20261214`; không chạy lại lệnh tạo bảng vì lệnh đó cố ý từ chối ghi đè.",
        "Tại `phat_trien`, tiếp tục hoặc dựng lại lượt ghép cặp trên bảng đã staged:", "", "```powershell",
        ".\\scripts\\python.ps1 tools/compare_two_solvers.py --data-dir D:\\Hackathon\\leader_contact_20261214\\data --split-file D:\\Hackathon\\leader_contact_20261214\\split.json --output-dir D:\\Hackathon\\leader_contact_20261214\\runs_paired",
        ".\\scripts\\python.ps1 tools/report_paired_comparison.py --data-dir D:\\Hackathon\\leader_contact_20261214\\data --split-file D:\\Hackathon\\leader_contact_20261214\\split.json --manifest-file D:\\Hackathon\\leader_contact_20261214\\manifest.json --run-dir D:\\Hackathon\\leader_contact_20261214\\runs_paired", "```", "",
        "So sánh dùng lại bảng đã khóa và lưu hash; nếu đã tồn tại, lệnh tạo bảng mới từ chối ghi đè. "
        "Tiến độ/results CSV cho phép tiếp tục các lượt còn thiếu. Các case invalid/timeout được tính n=0 theo contest checker. "
        "Đây là đánh giá thực nghiệm trên tập synthetic đa khổ, không chứng minh tối ưu toàn cục hoặc bao phủ mọi L/W.", ""]
    report_path=args.markdown.resolve()
    report_path.parent.mkdir(parents=True,exist_ok=True)
    report_path.write_text("\n".join(lines),encoding="utf-8")
    print(json.dumps({"report":str(report_path),"groups":{k:{x:v[x] for x in ["cases","delta_total_n","WA_saved_pct","wins","losses","ties"]} for k,v in report["groups"].items()}},indent=2))


if __name__=="__main__":main()
