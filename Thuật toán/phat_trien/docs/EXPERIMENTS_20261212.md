# Thử nghiệm xếp rập ngày 12/12/2026

Đã tải và kiểm tra 1.000 JSON từ [dataset chính thức](https://github.com/miqua2308/ITHackathon). Dữ liệu thực tế có 6–16 loại, 9–40 mảnh/bộ, 4–96 đỉnh/đa giác; không có hình tròn trong tập train này.

Máy: AMD Ryzen 7 4800H, 16 luồng. Build g++ 16.2.0, C++17, `-O2`. Các lượt so sánh 20/120 giây dùng 4 tiến trình × 4 luồng; lượt phủ toàn bộ dùng 8 × 2. Mỗi JSON đầu ra đều được `tools/checker.py` kiểm tra trên hình học gốc.

## Kết quả đo

| Lượt chạy | File | Hợp lệ | Bộ/file | Sử dụng vải | Tổng WA (mm²) | TB / max thời gian (s) |
|---|---:|---:|---:|---:|---:|---:|
| [Tuning: gốc, 20 s](../runs/20261212-173939_baseline20/results.csv) | 50 | 100% | 19.720 | 78.336% | 97,486,150.59 | 17.62 / 17.84 |
| [Tuning: jitter 0.35, 20 s](../runs/20261212-175045_jitter035_20/results.csv) | 50 | 100% | 19.840 | 78.849% | 95,177,876.18 | 17.66 / 18.21 |
| [Tuning: jitter 0.70, 20 s](../runs/20261212-175613_jitter070_20/results.csv) | 50 | 100% | 19.800 | 78.725% | 95,738,581.59 | 17.72 / 18.59 |
| [Holdout: gốc, 20 s](../runs/holdout_20261212/baseline/results.csv) | 50 | 100% | 19.100 | 79.844% | 90,703,698.40 | 17.69 / 18.67 |
| [Holdout: jitter 0.35, 20 s](../runs/holdout_20261212/jitter035/results.csv) | 50 | 100% | 19.140 | 80.025% | 89,889,749.48 | 17.75 / 18.84 |
| [Toàn bộ: jitter 0.35, chỉ phase 1](../runs/20261212-183256_all1000_jitter035_p1/results.csv) | 1000 | 100% | 17.943 | 77.166% | 2,055,047,376.44 | 7.86 / 13.74 |
| [Mẫu 120 s: gốc](../runs/selected120_20261212/baseline/results.csv) | 10 | 100% | 16.700 | 80.317% | 17,714,462.97 | 117.64 / 117.76 |
| [Mẫu 120 s: jitter 0.35](../runs/selected120_20261212/jitter035/results.csv) | 10 | 100% | 16.700 | 80.317% | 17,714,462.97 | 117.59 / 117.76 |

## Cách đọc kết quả

50 file tuning được lấy ngẫu nhiên với seed 1212. Cấu hình 0.35 được chọn trên mẫu này, sau đó so sánh trên 50 file holdout không trùng, lấy từ phần còn lại với seed 1213. Danh sách được lưu ở [split.json](../runs/holdout_20261212/split.json). 10 file thử ngân sách 120 giây lấy mỗi vị trí thứ năm trong danh sách holdout đã sắp xếp; không chọn theo kết quả thắng/thua.

- **Tuning 20 giây:** jitter 0.35 tăng 7 file, giảm 1 file, giữ nguyên 42 file; chênh tổng số bộ +6; tổng WA giảm 2.368%.
- **Holdout 20 giây:** jitter 0.35 tăng 3 file, giảm 1 file, giữ nguyên 46 file; chênh tổng số bộ +2; tổng WA giảm 0.897%.
- **Mẫu 120 giây:** jitter 0.35 tăng 0 file, giảm 0 file, giữ nguyên 10 file; chênh tổng số bộ +0; tổng WA giảm 0.000%.

Các thử nghiệm nhiều luồng bị ảnh hưởng bởi lịch CPU và thời điểm đạt giới hạn. Mỗi cấu hình mới chạy một lượt trên mỗi mẫu; chênh lệch nhỏ chưa chứng minh ưu thế thống kê. Lượt 1.000 file chỉ đo bước xây dựng ban đầu, không tương đương chạy tìm kiếm 120 giây trên 1.000 file. Không so trực tiếp điểm của hai mẫu khác nhau. Chưa có bằng chứng đạt tối ưu toàn cục.

## Thay đổi thuật toán

Giữ NFP bottom-left-fill: tạo vùng cấm bằng Minkowski, dùng hình bao an toàn cho khe dao cắt, thử các chính sách góc vào/bao lồi/hình chữ nhật bao. Sau đó strip-shrink + guided local search di chuyển các mảnh để loại va chạm và thêm từng bộ hoàn chỉnh.

Thay đổi mới: các biến thể có seed dùng ưu tiên loại mảnh `key *= exp(J*(2*u-1))`. Với J=0.35, hệ số khoảng 0.705–1.419. Cách này thay đổi thứ tự các khối loại mảnh, thay vì chỉ đổi chỗ vài bản sao ở ranh giới khối. Bảy biến thể đầu vẫn giữ cách xếp cũ. `--order-jitter 0` giữ thuật toán tìm kiếm gốc, cũng là mặc định để tương thích. Đây là thử nghiệm heuristic, không huấn luyện mạng nơ-ron và không cần GPU.

`tools/experiment.py` còn cung cấp `sorted` (khởi đầu GLS từ strip ngắn) và `free_rot` (xoay liên tục trong tìm kiếm). Hai cấu hình này có thể chạy bằng `scripts/train.ps1`; không được tính là đã benchmark trong bảng trên.

## Kết quả và cách chạy

Các lời giải tốt nhất quan sát được nằm ở [best_all_20261212](../runs/best_all_20261212/manifest.json). Mọi file lưu trong đó được kiểm tra lại, và không thay bằng lời giải có ít bộ hơn. Đây là kho kết quả offline; solver bình thường không đọc kho này. Không dùng kho để nhận diện input và trả bố cục dựng sẵn khi nộp bài.

```powershell
./scripts/build-portable.ps1
build/nest.exe data/raw/train/set_000000.json out.json --time 120 --threads 16 --order-jitter 0.35
./scripts/python.ps1 tools/checker.py data/raw/train/set_000000.json out.json
# Tiếp tục thử offline với seed khác, giữ incumbent sau khi kiểm tra:
build/nest.exe data/raw/train/set_000000.json out.json --time 120 --threads 16 --order-jitter 0.35 --seed 2 --resume
# Thử các heuristic và xếp hạng bằng tổng WA:
./scripts/train.ps1
./scripts/train.ps1 -Group holdout -Configs baseline,jitter035
```

`-Output` trỏ lại đúng thư mục sẽ tiếp tục các file còn thiếu khi executable, input và tham số không đổi. Không chạy 16 tiến trình mà mỗi tiến trình lại dùng 16 luồng. Tổng `Jobs × Threads` nên không vượt 16 trên máy này.

## Kiểm tra và giới hạn

- 51.925 kiểm tra C++ qua; 86 kiểm thử Python gốc và 5 kiểm thử mới về resume/lưu best qua.
- Ghi tọa độ từ đỉnh gốc sau xoay + dời, giữ thứ tự đỉnh, 12 số lẻ; không lật hay co giãn.
- Validator nội bộ yêu cầu khe ít nhất 1.0001 mm trên hình gốc; checker dùng điều kiện của đề.
- Thay file kết quả trên Windows bằng thao tác replace; không xóa/truncate incumbent giữa lúc ghi.
- `--resume` là tùy chọn offline: đầu ra cũ phải khớp input và qua validator mới được giữ. Một lần chạy mới không có cờ này bắt đầu từ đầu; số bộ chỉ tăng khi có lời giải hợp lệ tốt hơn.
- Mặc định `--time` vẫn 60 giây; có thể đặt 120 cho giới hạn của đề. Thêm thời gian tăng cơ hội tìm lời giải tốt, không đảm bảo tăng số bộ ở mọi lần chạy độc lập.
- Bộ train không có hình tròn, nên kết quả 1.000 file không đo hiệu quả xếp hình tròn hoặc mọi dạng test ẩn.

## Ví dụ bố cục

File set_000750: baseline 8 bộ; lời giải mới 9 bộ, cùng ngân sách 20 giây.

![Bố cục 8 bộ và 9 bộ](../research/comparison_set_000750.png)

[Baseline SVG](../research/baseline_set_000750.svg) · [Best SVG](../research/best_set_000750.svg)

## Kho best sau các lượt thử

Đã kiểm tra lại 1000 file, tổng cộng 17,989 bộ; tổng WA 2,036,808,487.28 mm². Các file được chọn từ nhiều lượt có ngân sách khác nhau, nên đây không phải điểm benchmark của một lần chạy hay một cấu hình duy nhất.
