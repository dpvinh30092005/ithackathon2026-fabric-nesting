# Bảng so sánh ghép cặp: solver leader và NFP contact

## Phạm vi

Đã tạo bảng mới gồm 800 JSON dùng schema leader: 400 train và 400 holdout, lấy từ 800 case đa khổ chưa dùng ở lượt sàng lọc 100/100. Mỗi cặp gọi hai executable cùng lúc trên **cùng một file JSON gốc byte-for-byte**; hai process nhận đúng cùng L/W, vertices, quantity và seed. Các input đều là synthetic dimension augmentation, không phải hình rập mới/official data.

Bản gốc chạy từ binary frozen `build/nest_baseline.exe`, đúng mã gốc leader đã lưu. Bản phát triển là `build/nest_contact.exe`. Ngân sách **20 giây/solver**, một luồng/process, seed 1, tối đa 16 solver process chạy cùng lúc. Mỗi output được chấm bằng `tools/checker.py` trên L/W trong JSON đó. Không có lệnh nào sửa kích thước vải hoặc hình học mảnh. Binary leader cũ không xử lý được path Windows có dấu; vì vậy hai bên chạy trên bản staging ASCII đã xác minh hash trùng byte với cùng một table. Các lượt khởi chạy trước bị lỗi đường dẫn hoặc bị xếp lần lượt đã được cách ly và loại khỏi report; chỉ `runs_paired` là kết quả cuối với hai solver đồng thời trên từng input.

## Kết quả toàn nhóm

| Split | Case hợp lệ L/C | Bộ L → C | Δ bộ | WA L (mm²) | WA C (mm²) | WA giảm | Thắng/thua/hòa | Thời gian L TB/max (s) | C TB/max (s) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| train | 400/400 · 400/400 | 6432 → 6457 | +25 | 757,353,703.25 | 747,189,190.36 | giảm 10,164,512.88 (1.34%) | 47/22/331 | 17.62/19.13 | 17.67/19.13 |
| holdout | 400/400 · 400/400 | 6576 → 6608 | +32 | 754,921,414.38 | 741,225,488.64 | giảm 13,695,925.75 (1.81%) | 47/16/337 | 17.60/18.77 | 17.65/18.75 |

Train và holdout gộp mô tả: WA contact giảm 23,860,438.63 mm² (+1.58%), chênh +57 bộ, 94/38/668 thắng/thua/hòa. Đánh giá độc lập chính vẫn là dòng holdout riêng.


## Kết quả theo khổ vải

Train:

| Khổ | n | Δ bộ | WA giảm/tăng | Thắng/thua/hòa |
|---|---:|---:|---:|---:|
| 12000x1500 | 32 | +4 | giảm 2,854,659.48 mm² (2.33%) | 6/2/24 |
| 12000x750 | 32 | +4 | giảm 1,978,681.33 mm² (2.83%) | 4/0/28 |
| 1500x3000 | 32 | -1 | tăng 324,292.57 mm² (0.96%) | 0/1/31 |
| 1500x6000 | 32 | +2 | giảm 557,812.09 mm² (0.88%) | 3/1/28 |
| 3000x1500 | 32 | +2 | giảm 1,216,500.68 mm² (3.51%) | 5/3/24 |
| 3000x3000 | 32 | -1 | tăng 615,951.98 mm² (0.98%) | 2/3/27 |
| 4500x1500 | 32 | +2 | giảm 592,673.68 mm² (1.21%) | 2/0/30 |
| 450x1500 | 8 | +1 | giảm 271,548.54 mm² (12.39%) | 1/0/7 |
| 6000x1500 | 32 | +0 | tăng 896,053.75 mm² (1.38%) | 3/3/26 |
| 6000x500 | 8 | +0 | giảm 0.00 mm² (0.00%) | 0/0/8 |
| 6000x750 | 32 | +4 | giảm 1,600,151.32 mm² (4.25%) | 5/1/26 |
| 600x9000 | 32 | +2 | giảm 813,498.51 mm² (1.77%) | 4/2/26 |
| 750x12000 | 32 | +3 | giảm 943,453.30 mm² (1.35%) | 8/5/19 |
| 9000x1500 | 32 | +3 | giảm 1,171,832.25 mm² (1.25%) | 4/1/27 |

Holdout:

| Khổ | n | Δ bộ | WA giảm/tăng | Thắng/thua/hòa |
|---|---:|---:|---:|---:|
| 12000x1500 | 32 | +8 | giảm 3,002,023.34 mm² (2.44%) | 10/2/20 |
| 12000x750 | 32 | +5 | giảm 1,923,263.10 mm² (2.79%) | 5/0/27 |
| 1500x3000 | 32 | +1 | giảm 847,414.91 mm² (2.33%) | 2/1/29 |
| 1500x6000 | 32 | +2 | giảm 757,142.21 mm² (1.21%) | 4/2/26 |
| 3000x1500 | 32 | +3 | giảm 1,150,465.93 mm² (3.13%) | 3/0/29 |
| 3000x3000 | 32 | -1 | tăng 745,182.08 mm² (1.29%) | 0/1/31 |
| 4500x1500 | 32 | +4 | giảm 1,618,821.66 mm² (3.20%) | 4/0/28 |
| 450x1500 | 8 | +0 | giảm 0.00 mm² (0.00%) | 0/0/8 |
| 6000x1500 | 32 | +4 | giảm 1,759,064.84 mm² (2.80%) | 4/0/28 |
| 6000x500 | 8 | +0 | giảm 0.00 mm² (0.00%) | 0/0/8 |
| 6000x750 | 32 | +1 | giảm 437,482.68 mm² (1.21%) | 3/2/27 |
| 600x9000 | 32 | -3 | tăng 1,515,762.78 mm² (3.38%) | 2/5/25 |
| 750x12000 | 32 | +2 | giảm 1,419,560.75 mm² (2.06%) | 4/2/26 |
| 9000x1500 | 32 | +6 | giảm 3,041,631.19 mm² (3.16%) | 6/1/25 |

Mỗi file có WA riêng vì tổng diện tích mỗi bộ khác nhau; tổng WA tính bằng tổng các file của cùng split. Không so trực tiếp train với holdout. “Thắng” nghĩa tiết kiệm WA ≥0,01 mm², “hòa” khi chênh dưới 0,01 mm².

## Lặp lại

Bảng 800 input đã khóa tại `D:\Hackathon\leader_contact_20261214`; không chạy lại lệnh tạo bảng vì lệnh đó cố ý từ chối ghi đè.
Tại `phat_trien`, tiếp tục hoặc dựng lại lượt ghép cặp trên bảng đã staged:

```powershell
.\scripts\python.ps1 tools/compare_two_solvers.py --data-dir D:\Hackathon\leader_contact_20261214\data --split-file D:\Hackathon\leader_contact_20261214\split.json --output-dir D:\Hackathon\leader_contact_20261214\runs_paired
.\scripts\python.ps1 tools/report_paired_comparison.py --data-dir D:\Hackathon\leader_contact_20261214\data --split-file D:\Hackathon\leader_contact_20261214\split.json --manifest-file D:\Hackathon\leader_contact_20261214\manifest.json --run-dir D:\Hackathon\leader_contact_20261214\runs_paired
```

So sánh dùng lại bảng đã khóa và lưu hash; nếu đã tồn tại, lệnh tạo bảng mới từ chối ghi đè. Tiến độ/results CSV cho phép tiếp tục các lượt còn thiếu. Các case invalid/timeout được tính n=0 theo contest checker. Đây là đánh giá thực nghiệm trên tập synthetic đa khổ, không chứng minh tối ưu toàn cục hoặc bao phủ mọi L/W.
