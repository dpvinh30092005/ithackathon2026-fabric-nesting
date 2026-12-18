"""Build the local experiment report directly from measured benchmark CSVs."""
import csv
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import bench

RUNS = [
    ("Tuning: gốc, 20 s", "runs/20261212-173939_baseline20"),
    ("Tuning: jitter 0.35, 20 s", "runs/20261212-175045_jitter035_20"),
    ("Tuning: jitter 0.70, 20 s", "runs/20261212-175613_jitter070_20"),
    ("Holdout: gốc, 20 s", "runs/holdout_20261212/baseline"),
    ("Holdout: jitter 0.35, 20 s", "runs/holdout_20261212/jitter035"),
    ("Toàn bộ: jitter 0.35, chỉ phase 1", "runs/20261212-183256_all1000_jitter035_p1"),
    ("Mẫu 120 s: gốc", "runs/selected120_20261212/baseline"),
    ("Mẫu 120 s: jitter 0.35", "runs/selected120_20261212/jitter035"),
]


def read_run(rel):
    path = ROOT / rel / "results.csv"
    if not path.exists():
        return []
    rows = list(csv.DictReader(path.open(encoding="utf-8")))
    for r in rows:
        for k in ("n", "WA", "time_s", "utilization", "n_over_ub_gap"):
            r[k] = float(r[k])
        r["valid"] = r["valid"].lower() == "true"
        r["timeout"] = r["timeout"].lower() == "true"
    return rows


def main():
    data = {rel: read_run(rel) for _, rel in RUNS}
    lines = ["# Thử nghiệm xếp rập ngày 12/12/2026", "",
        "Đã tải và kiểm tra 1.000 JSON từ [dataset chính thức](https://github.com/miqua2308/ITHackathon). "
        "Dữ liệu thực tế có 6–16 loại, 9–40 mảnh/bộ, 4–96 đỉnh/đa giác; không có hình tròn trong tập train này.", "",
        "Máy: AMD Ryzen 7 4800H, 16 luồng. Build g++ 16.2.0, C++17, `-O2`. "
        "Các lượt so sánh 20/120 giây dùng 4 tiến trình × 4 luồng; lượt phủ toàn bộ dùng 8 × 2. "
        "Mỗi JSON đầu ra đều được `tools/checker.py` kiểm tra trên hình học gốc.", "",
        "## Kết quả đo", "",
        "| Lượt chạy | File | Hợp lệ | Bộ/file | Sử dụng vải | Tổng WA (mm²) | TB / max thời gian (s) |",
        "|---|---:|---:|---:|---:|---:|---:|"]
    for label, rel in RUNS:
        rows = data[rel]
        if not rows:
            continue
        s = bench.summarize(rows)
        lines.append(f"| [{label}](../{rel}/results.csv) | {s['files']} | {s['valid_pct']:.0f}% | "
                     f"{s['mean_n']:.3f} | {100*s['mean_utilization']:.3f}% | {s['total_WA']:,.2f} | "
                     f"{s['mean_time_s']:.2f} / {s['max_time_s']:.2f} |")
    lines += ["", "## Cách đọc kết quả", "",
        "50 file tuning được lấy ngẫu nhiên với seed 1212. Cấu hình 0.35 được chọn trên mẫu này, "
        "sau đó so sánh trên 50 file holdout không trùng, lấy từ phần còn lại với seed 1213. "
        "Danh sách được lưu ở [split.json](../runs/holdout_20261212/split.json). "
        "10 file thử ngân sách 120 giây lấy mỗi vị trí thứ năm trong danh sách holdout đã sắp xếp; "
        "không chọn theo kết quả thắng/thua.", ""]
    for title, old, new in [
        ("Tuning 20 giây", RUNS[0][1], RUNS[1][1]),
        ("Holdout 20 giây", RUNS[3][1], RUNS[4][1]),
        ("Mẫu 120 giây", RUNS[6][1], RUNS[7][1]),
    ]:
        a, b = data[old], data[new]
        if not a or len(a) != len(b):
            continue
        c = bench.compare(b, str(ROOT / old / "results.csv"))
        wa_a, wa_b = sum(r["WA"] for r in a), sum(r["WA"] for r in b)
        lines.append(f"- **{title}:** jitter 0.35 tăng {len(c['gained'])} file, giảm {len(c['lost'])} file, "
                     f"giữ nguyên {len(c['same'])} file; chênh tổng số bộ {c['delta_total']:+g}; "
                     f"tổng WA giảm {(wa_a-wa_b)/wa_a*100:.3f}%.")
    lines += ["", "Các thử nghiệm nhiều luồng bị ảnh hưởng bởi lịch CPU và thời điểm đạt giới hạn. "
        "Mỗi cấu hình mới chạy một lượt trên mỗi mẫu; chênh lệch nhỏ chưa chứng minh ưu thế thống kê. "
        "Lượt 1.000 file chỉ đo bước xây dựng ban đầu, không tương đương chạy tìm kiếm 120 giây trên 1.000 file. "
        "Không so trực tiếp điểm của hai mẫu khác nhau. Chưa có bằng chứng đạt tối ưu toàn cục.", "",
        "## Thay đổi thuật toán", "",
        "Giữ NFP bottom-left-fill: tạo vùng cấm bằng Minkowski, dùng hình bao an toàn cho khe dao cắt, "
        "thử các chính sách góc vào/bao lồi/hình chữ nhật bao. Sau đó strip-shrink + guided local search "
        "di chuyển các mảnh để loại va chạm và thêm từng bộ hoàn chỉnh.", "",
        "Thay đổi mới: các biến thể có seed dùng ưu tiên loại mảnh `key *= exp(J*(2*u-1))`. "
        "Với J=0.35, hệ số khoảng 0.705–1.419. Cách này thay đổi thứ tự các khối loại mảnh, "
        "thay vì chỉ đổi chỗ vài bản sao ở ranh giới khối. Bảy biến thể đầu vẫn giữ cách xếp cũ. "
        "`--order-jitter 0` giữ thuật toán tìm kiếm gốc, cũng là mặc định để tương thích. "
        "Đây là thử nghiệm heuristic, không huấn luyện mạng nơ-ron và không cần GPU.", "",
        "`tools/experiment.py` còn cung cấp `sorted` (khởi đầu GLS từ strip ngắn) và `free_rot` "
        "(xoay liên tục trong tìm kiếm). Hai cấu hình này có thể chạy bằng `scripts/train.ps1`; "
        "không được tính là đã benchmark trong bảng trên.", "",
        "## Kết quả và cách chạy", "",
        "Các lời giải tốt nhất quan sát được nằm ở [best_all_20261212](../runs/best_all_20261212/manifest.json). "
        "Mọi file lưu trong đó được kiểm tra lại, và không thay bằng lời giải có ít bộ hơn. "
        "Đây là kho kết quả offline; solver bình thường không đọc kho này. "
        "Không dùng kho để nhận diện input và trả bố cục dựng sẵn khi nộp bài.", "",
        "```powershell", "./scripts/build-portable.ps1",
        "build/nest.exe data/raw/train/set_000000.json out.json --time 120 --threads 16 --order-jitter 0.35",
        "./scripts/python.ps1 tools/checker.py data/raw/train/set_000000.json out.json",
        "# Tiếp tục thử offline với seed khác, giữ incumbent sau khi kiểm tra:",
        "build/nest.exe data/raw/train/set_000000.json out.json --time 120 --threads 16 --order-jitter 0.35 --seed 2 --resume",
        "# Thử các heuristic và xếp hạng bằng tổng WA:", "./scripts/train.ps1",
        "./scripts/train.ps1 -Group holdout -Configs baseline,jitter035", "```", "",
        "`-Output` trỏ lại đúng thư mục sẽ tiếp tục các file còn thiếu khi executable, input và tham số không đổi. "
        "Không chạy 16 tiến trình mà mỗi tiến trình lại dùng 16 luồng. "
        "Tổng `Jobs × Threads` nên không vượt 16 trên máy này.", "",
        "## Kiểm tra và giới hạn", "",
        "- 51.925 kiểm tra C++ qua; 86 kiểm thử Python gốc và 5 kiểm thử mới về resume/lưu best qua.",
        "- Ghi tọa độ từ đỉnh gốc sau xoay + dời, giữ thứ tự đỉnh, 12 số lẻ; không lật hay co giãn.",
        "- Validator nội bộ yêu cầu khe ít nhất 1.0001 mm trên hình gốc; checker dùng điều kiện của đề.",
        "- Thay file kết quả trên Windows bằng thao tác replace; không xóa/truncate incumbent giữa lúc ghi.",
        "- `--resume` là tùy chọn offline: đầu ra cũ phải khớp input và qua validator mới được giữ. "
        "Một lần chạy mới không có cờ này bắt đầu từ đầu; số bộ chỉ tăng khi có lời giải hợp lệ tốt hơn.",
        "- Mặc định `--time` vẫn 60 giây; có thể đặt 120 cho giới hạn của đề. "
        "Thêm thời gian tăng cơ hội tìm lời giải tốt, không đảm bảo tăng số bộ ở mọi lần chạy độc lập.",
        "- Bộ train không có hình tròn, nên kết quả 1.000 file không đo hiệu quả xếp hình tròn hoặc mọi dạng test ẩn.",
        "", "## Ví dụ bố cục", "", "File set_000750: baseline 8 bộ; lời giải mới 9 bộ, cùng ngân sách 20 giây.",
        "", "![Bố cục 8 bộ và 9 bộ](../research/comparison_set_000750.png)", "",
        "[Baseline SVG](../research/baseline_set_000750.svg) · [Best SVG](../research/best_set_000750.svg)", ""]
    manifest_path = ROOT / "runs/best_all_20261212/manifest.json"
    if manifest_path.exists():
        best = json.loads(manifest_path.read_text())
        lines += ["## Kho best sau các lượt thử", "",
                  f"Đã kiểm tra lại {len(best)} file, tổng cộng {sum(x['n'] for x in best.values()):,} bộ; "
                  f"tổng WA {sum(x['WA'] for x in best.values()):,.2f} mm². "
                  "Các file được chọn từ nhiều lượt có ngân sách khác nhau, nên đây không phải điểm benchmark "
                  "của một lần chạy hay một cấu hình duy nhất.", ""]
    (ROOT / "docs/EXPERIMENTS_20261212.md").write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    main()
