"""Summarize completed stratified multi-size contact/large-first screening runs."""
from collections import defaultdict
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPLIT = json.loads((ROOT / "research/multisize_benchmark_split.json").read_text())
MANIFEST = json.loads((ROOT / "research/generated_multisize_manifest.json").read_text())
META = {r["file"]:r for r in MANIFEST["records"]}
RUNS = ROOT / "runs/multisize_20261213"


def rows(group, config):
    path = RUNS / group / config / "results.csv"
    if not path.exists():
        return []
    result = list(csv.DictReader(path.open(encoding="utf-8")))
    for row in result:
        row["n"] = int(row["n"])
        row["WA"] = float(row["WA"])
        row["valid"] = row["valid"].lower() == "true"
        row["timeout"] = row["timeout"].lower() == "true"
    return result


def compare(group, candidate):
    ref, alt = rows(group,"contact"), rows(group,candidate)
    expected = set(SPLIT[group])
    for label, values in (("contact",ref),(candidate,alt)):
        names=[r["file"] for r in values]
        if len(names)!=len(expected) or set(names)!=expected or len(names)!=len(set(names)):
            raise ValueError(f"{group}/{label} is partial or has duplicate/unexpected inputs")
        if any(not r["valid"] or r["timeout"] for r in values):
            raise ValueError(f"{group}/{label} contains an invalid or timed-out layout")
    old={r["file"]:r for r in ref}
    by_size=defaultdict(lambda:{"count":0,"wins":0,"losses":0,"same":0,"WA_saved":0.0,"delta_n":0})
    wins=[]; losses=[]
    for row in alt:
        prior=old[row["file"]]
        size=tuple(META[row["file"]]["dimensions_mm"])
        bucket=by_size[size];bucket["count"]+=1
        saved=prior["WA"]-row["WA"]; dn=row["n"]-prior["n"]
        bucket["WA_saved"]+=saved;bucket["delta_n"]+=dn
        bucket["wins"]+=saved>=0.01;bucket["losses"]+=saved<=-0.01;bucket["same"]+=abs(saved)<0.01
        if saved>=0.01:wins.append({"file":row["file"],"size":list(size),"delta_n":dn,"WA_saved":saved})
        if saved<=-0.01:losses.append({"file":row["file"],"size":list(size),"delta_n":dn,"WA_saved":saved})
    WA_ref=sum(r["WA"] for r in ref);WA_alt=sum(r["WA"] for r in alt)
    return {"group":group,"candidate":candidate,"files":len(alt),"valid":len(alt),
        "total_n_contact":sum(r["n"] for r in ref),"total_n_candidate":sum(r["n"] for r in alt),
        "WA_contact":WA_ref,"WA_candidate":WA_alt,"WA_saved":WA_ref-WA_alt,
        "WA_saved_pct":100*(WA_ref-WA_alt)/WA_ref,
        "wins":sum(v["wins"] for v in by_size.values()),"losses":sum(v["losses"] for v in by_size.values()),
        "same":sum(v["same"] for v in by_size.values()),
        "by_size":{f"{L}x{W}":value for (L,W),value in sorted(by_size.items())},
        "top_savings":sorted(wins,key=lambda x:-x["WA_saved"])[:10],
        "top_regressions":sorted(losses,key=lambda x:x["WA_saved"])[:10]}


def main():
    report={"source":"synthetic size variants with canonical piece geometry; not new official garment patterns",
            "sheet_dimensions_unchanged_within_each_input":True,"train_files":len(SPLIT["train"]),
            "holdout_files":len(SPLIT["holdout"]),"seed":SPLIT["seed"],"time_s":12,
            "jobs":8,"threads_per_job":2,"fabric_scenarios":{},"comparisons":{}}
    for group in ("train","holdout"):
        for name in SPLIT[group]:
            rec=META[name];key=f"{rec['dimensions_mm'][0]}x{rec['dimensions_mm'][1]}"
            report["fabric_scenarios"].setdefault(key,{"group_sizes":{"train":0,"holdout":0},"stress":"stress" in rec["size_stratum"]})
            report["fabric_scenarios"][key]["group_sizes"][group]+=1
    for group in ("train","holdout"):
        for config in ("large25","large50"):
            if (RUNS/group/config/"results.csv").exists():
                report["comparisons"][f"{group}/{config}"]=compare(group,config)
    (RUNS/"multisize_summary.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
    lines=["# Benchmark sàng lọc đa khổ vải","",
        "Các JSON được tạo theo schema leader, giữ nguyên hình rập/quantity từ input chính thức; chỉ thay L/W. "
        "Đây là mở rộng tổng hợp khổ vải, không phải bộ hình rập chính thức mới.","",
        "Các input được kiểm tra kích thước từ chính JSON; sheet size không bị sửa bởi solver. 500 case train và "
        "500 case holdout thuộc split tổng hợp, mẫu benchmark phân tầng 100/100. Thời gian 12 giây/file, "
        "8 tiến trình × 2 luồng.","",
        "## Khổ vải trong mẫu benchmark","",
        "| Khổ (mm) | Train | Holdout | Loại |","|---|---:|---:|---|"]
    for size,rec in sorted(report["fabric_scenarios"].items()):
        lines.append(f"| {size} | {rec['group_sizes']['train']} | {rec['group_sizes']['holdout']} | {'Stress/no-fit' if rec['stress'] else 'Khổ có thể đặt từng mảnh'} |")
    lines += ["","## Kết quả","",
        "WA và số bộ được so sánh chỉ trong cùng một split. Các stress case có thể hợp lệ n=0 nếu vải quá hẹp/ngắn. "
        "Không suy rộng điểm qua khổ vải khác nhau.","",
        "| Nhóm / cấu hình | Case | WA tiết kiệm so với contact | Chênh bộ | Thắng / thua / hòa |","|---|---:|---:|---:|---:|"]
    for key,c in report["comparisons"].items():
        lines.append(f"| {key} | {c['files']} | {c['WA_saved']:,.2f} mm² ({c['WA_saved_pct']:+.2f}%) | "
                     f"{c['total_n_candidate']-c['total_n_contact']:+d} | {c['wins']} / {c['losses']} / {c['same']} |")
        lines += ["",f"### Chi tiết theo khổ: {key}","","| Khổ (mm) | n | Δ WA | Δ bộ | Thắng/thua/hòa |","|---|---:|---:|---:|---:|"]
        for size,b in c["by_size"].items():
            lines.append(f"| {size} | {b['count']} | {b['WA_saved']:+,.2f} mm² | {b['delta_n']:+d} | {b['wins']}/{b['losses']}/{b['same']} |")
    lines += ["","Lượt này chỉ sàng lọc 100 case phân tầng, không chứng minh hỗ trợ mọi kích thước. Các khổ rất lớn có thể cần "
        "giới hạn bộ nhớ/số copies; khổ nhỏ có thể hợp lệ không xếp được. Checker vẫn xác nhận từng bố cục theo đúng "
        "L/W của input.",""]
    (ROOT/"docs/MULTISIZE_BENCHMARK_20261213.md").write_text("\n".join(lines),encoding="utf-8")
    print(json.dumps({"comparisons":{k:{"WA_saved_pct":v["WA_saved_pct"],"delta_n":v["total_n_candidate"]-v["total_n_contact"],"wins":v["wins"],"losses":v["losses"]} for k,v in report["comparisons"].items()},"markdown":str(ROOT/"docs/MULTISIZE_BENCHMARK_20261213.md")},indent=2))


if __name__=="__main__":
    main()
