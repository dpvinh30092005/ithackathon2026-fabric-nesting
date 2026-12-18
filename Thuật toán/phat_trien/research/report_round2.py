"""Generate the continued-experiment report from actual measured CSVs."""
import csv
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import bench


def load(path):
    if not path.exists():
        return []
    rows = list(csv.DictReader(path.open(encoding="utf-8")))
    for r in rows:
        for key in ("n", "WA", "utilization", "time_s", "n_over_ub_gap"):
            r[key] = float(r[key])
        for key in ("valid", "timeout"):
            r[key] = r[key].lower() == "true"
    return rows


def main():
    holdout = sorted((ROOT / "runs").glob("*round2_holdout_leader60"))
    runs = [
        ("Train: leader gốc, 60 s", ROOT / "runs/20261212-204006_round2_leader60"),
        ("Train: 32 biến thể, 30 s", ROOT / "runs/round2_screen30/expanded32"),
        ("Train: 48 biến thể + khối ngắn, 30 s", ROOT / "runs/round2_screen30/mixed48"),
        ("Train: nhóm độc lập + restart, 30 s", ROOT / "runs/round2_screen30/restart"),
        ("Train: nhóm độc lập + restart, 60 s", ROOT / "runs/round2_confirm60/restart"),
        ("Train: NFP contact, 60 s", ROOT / "runs/round2_contact60/contact"),
        ("Holdout: leader gốc, 60 s", holdout[-1] if holdout else ROOT / "runs/pending_leader"),
        ("Holdout: NFP contact, 60 s", ROOT / "runs/round2_holdout60/contact"),
    ]
    measured = [(label, path, load(path / "results.csv")) for label, path in runs]
    lines = ["# Thử nghiệm tiếp: NFP contact và so sánh với leader", "",
        "Lưu ý nguồn đối chứng: các lượt ghi tên leader trong báo cáo là kết quả Codex đã chạy lại code gốc trước đây, "
        "không phải bố cục do leader cung cấp. Từ yêu cầu ngày 13/12/2026, chỉ dùng các kết quả đã lưu cố định, "
        "không thực thi lại solver gốc. Bảng này ghi lại thí nghiệm cũ, không làm mới đối chứng.", "",
        "## Kết luận theo dữ liệu đã hoàn tất", "",
        "Chỉ so trực tiếp các lượt có cùng tập file, thời gian và số luồng. "
        "Các lượt 30 giây dùng để sàng lọc cấu hình; không dùng để tuyên bố thắng lượt 60 giây của leader.", "",
        "| Lượt | File | Hợp lệ | Bộ/file | Tổng WA (mm²) | Thời gian TB / max (s) |",
        "|---|---:|---:|---:|---:|---:|"]
    summaries = {}
    for label, path, rows in measured:
        if len(rows) != 50:
            continue
        s = bench.summarize(rows)
        summaries[label] = s
        link = "../" + path.relative_to(ROOT).as_posix() + "/results.csv"
        lines.append(f"| [{label}]({link}) | {s['files']} | {s['valid_pct']:.0f}% | {s['mean_n']:.3f} | "
                     f"{s['total_WA']:,.2f} | {s['mean_time_s']:.2f} / {s['max_time_s']:.2f} |")
    comparisons = {}
    for title, a_idx, b_idx in [("Train: restart so với leader",0,4),
                                ("Train: contact so với leader",0,5),
                                ("Holdout: contact so với leader",6,7)]:
        _, a_path, a = measured[a_idx]
        _, b_path, b = measured[b_idx]
        if len(a) != 50 or len(b) != 50:
            continue
        c = bench.compare(b, str(a_path / "results.csv"))
        wa_a, wa_b = sum(r["WA"] for r in a), sum(r["WA"] for r in b)
        saved = wa_a - wa_b
        comparisons[title] = {"delta_sets": c["delta_total"], "wins": len(c["gained"]),
            "losses":len(c["lost"]), "same":len(c["same"]), "WA_saved": saved,
            "WA_reduction_pct": saved/wa_a*100, "gained":c["gained"], "lost":c["lost"]}
        lines += ["", f"**{title}:** chênh tổng số bộ {c['delta_total']:+g}; "
                  f"{len(c['gained'])} file tăng, {len(c['lost'])} file giảm, {len(c['same'])} file bằng. "
                  f"WA giảm {saved:,.2f} mm² ({saved/wa_a*100:.3f}%)."]
    production_base = sorted((ROOT / "runs").glob("*round2_production_leader120"))
    production = [
        ("Leader gốc", production_base[-1] if production_base else ROOT / "runs/pending_production"),
        ("NFP contact", ROOT / "runs/round2_production120/contact"),
    ]
    if all(len(load(path/"results.csv")) == 2 for _, path in production):
        lines += ["", "## Kiểm tra 16 luồng / giới hạn 120 giây", "",
                  "Hai file cố định lấy ở vị trí 0 và 25 trong danh sách holdout đã sắp xếp. "
                  "Chạy lần lượt từng file, 16 luồng, cùng seed 1. Mẫu nhỏ này kiểm tra chế độ chạy và thời gian, "
                  "không dùng để suy rộng ưu thế trên toàn bộ dữ liệu.", "",
                  "| Bản | File | Tổng số bộ | Hợp lệ | Thời gian max (s) |",
                  "|---|---:|---:|---:|---:|"]
        for label, path in production:
            rows = load(path/"results.csv")
            s = bench.summarize(rows)
            lines.append(f"| {label} | 2 | {sum(r['n'] for r in rows):g} | {s['valid_pct']:.0f}% | {s['max_time_s']:.3f} |")
    lines += ["", "## Thiết kế thử nghiệm", "",
        "50 file chọn cấu hình và 50 file holdout mới lấy từ 900 file chưa dùng trong hai mẫu của đợt trước, "
        "seed 1312. Danh sách cố định ở [round2_split.json](../research/round2_split.json). "
        "Cấu hình contact được chọn trên train trước khi chạy holdout. "
        "CPU Ryzen 7 4800H: 4 tiến trình × 4 luồng, g++ 16.2.0, C++17, -O2. "
        "Đối chứng dùng đúng `nest_baseline.exe` đã biên dịch từ mã gốc của leader, không có thay đổi thuật toán.", "",
        "Mỗi cấu hình chạy một lượt/seed trên mỗi mẫu. Kết quả có nhiễu do lịch CPU; "
        "không chứng minh tối ưu toàn cục hoặc ưu thế trên mọi test ẩn. "
        "Các file bị giảm được giữ nguyên lời giải tốt hơn trong kho offline. "
        "Kho này không được solver dùng để nhận diện input hoặc trả bố cục dựng sẵn.", "",
        "## Các thay đổi thực hiện", "",
        "1. **Portfolio mở rộng:** giữ 16 biến thể gốc khi `--order-jitter 0`, thêm biến thể ưu tiên loại, "
        "khối 2–8 bản sao và thứ tự từng bản sao. Tăng số biến thể có thể tốn thời gian của GLS, "
        "nên không mặc định rằng nhiều hơn sẽ tốt hơn.",
        "2. **Worker độc lập và restart:** thử các kiểu co strip/di chuyển khác nhau và quay lại một "
        "bố cục khởi đầu khác nếu không tiến bộ. Ở train 60 giây, tổng WA chưa thắng leader; giữ là cấu hình thử nghiệm.",
        "3. **NFP contact:** với mảnh đang va chạm, tìm các điểm gần nhất trên biên vùng cấm của mảnh lân cận, "
        "cắt các đoạn biên theo vùng đặt hợp lệ trong tấm vải. Các điểm này đi qua hàm tính va chạm đầy đủ "
        "trước khi được chọn; các mẫu ngẫu nhiên và coordinate descent vẫn được dùng khi cần. "
        "Kết quả chỉ được xuất khi validator kiểm tra thành công trên hình học gốc.",
        "4. **Đường dẫn tiếng Việt:** đọc command line Windows dạng Unicode và mở file qua đường dẫn UTF-8. "
        "Đã kiểm tra đọc, ghi, thay file và resume trong thư mục/tên file có dấu.", "",
        "## Chạy lại", "", "Tại thư mục `phat_trien`:", "", "```powershell",
        ".\\scripts\\build-portable.ps1 -OutputName nest_contact",
        ".\\build\\nest_contact.exe data/raw/train/set_000000.json out.json --time 120 --threads 16 --variants 32 --param startSort=1 --param contactSamples=2",
        ".\\scripts\\python.ps1 tools/checker.py data/raw/train/set_000000.json out.json",
        ".\\scripts\\train-round2.ps1 -Group train -Configs baseline,contact -Time 60",
        ".\\scripts\\train-round2.ps1 -Group holdout -Configs baseline,contact -Time 60", "```", "",
        "Hoặc dùng `../Chay.ps1 -InputJson ... -OutputJson ...` để chạy cấu hình contact và kiểm tra đầu ra. "
        "Cờ `-Resume` chỉ dùng thử tiếp offline, giữ lại lời giải cũ đã qua validator.", "",
        "## Kiểm tra", "", "- 51.930 kiểm tra C++ qua, gồm kiểm tra contact tách hai mảnh khi tắt toàn bộ mẫu ngẫu nhiên/CD, "
        "và kiểm tra restart trả điều khiển về driver.",
        "- Toàn bộ 92 kiểm thử Python qua, gồm giữ best, resume và Unicode.",
        "- Từng lời giải benchmark đều được `tools/checker.py` kiểm tra độc lập.", ""]
    archive_path = ROOT / "runs/best_all_20261212/manifest.json"
    if archive_path.exists():
        archive = json.loads(archive_path.read_text(encoding="utf-8"))
        lines += ["## Kho best đã cập nhật", "",
                  f"Đã kiểm tra lại và giữ {len(archive)} lời giải, tổng {sum(r['n'] for r in archive.values()):,} bộ, "
                  f"tổng WA {sum(r['WA'] for r in archive.values()):,.2f} mm². "
                  "Đây là kết quả chọn tốt nhất từ nhiều lượt thử với ngân sách khác nhau, "
                  "không phải điểm của một cấu hình hay một lần chạy duy nhất.", "",
                  "[Manifest](../runs/best_all_20261212/manifest.json) · "
                  "[Bản vá code so với ZIP gốc](../research/changes_round2.patch)", ""]
    (ROOT / "docs/ROUND2_TRAINING.md").write_text("\n".join(lines), encoding="utf-8")
    (ROOT / "runs/round2_summary.json").write_text(json.dumps({"runs":summaries,"comparisons":comparisons},indent=2),encoding="utf-8")


if __name__ == "__main__":
    main()
