# Thử nghiệm large-first ngày 13/12/2026

Báo cáo tạo từ CSV tại 2026-12-12T21:39:12.961693+00:00. Đây là các lượt chạy mới trên 1.000 JSON gốc đã có, không phải 1.000 dữ liệu mới. 500 file tuning chọn ngưỡng và 500 file holdout đánh giá cấu hình trong thí nghiệm này; các file này có thể đã xuất hiện trong thí nghiệm cũ.

## Kết luận hiện có

Chọn **large50** trong hai cấu hình large-first theo tổng WA trên 500 file tuning (hòa tổng WA thì xét thời gian trung bình, sau đó tên cấu hình). So với contact, chênh WA tiết kiệm -52,185,843.59 mm² (-5.437%; số âm nghĩa là WA tăng); chênh tổng số bộ -120. Đây chỉ là cấu hình tốt hơn trong hai ngưỡng large-first, không đồng nghĩa tốt hơn contact.

Trên **500 file holdout**, large50 so với contact: WA tăng **44,690,655.50 mm²** (**4.673%**); 11 thắng / 121 thua / 368 hòa theo WA; chênh tổng số bộ **-111**.

**Không chọn large-first làm mặc định:** tổng vải thừa cao hơn contact, dù có một số case được lợi. Giữ riêng các lời giải tốt hơn từng file.

## Các lượt đã đo

Chỉ đưa tổng WA, số bộ và thời gian vào bảng khi CSV có đúng toàn bộ 500 tên file của nhóm, không trùng và đọc được. “Một phần” chỉ thể hiện tiến độ. Kết quả có metadata không khớp vẫn được ghi nhận nhưng không dùng để chọn/so sánh.

| Nhóm / cấu hình | Tiến độ | Giao thức | Hợp lệ | Tổng bộ | Bộ/file | Tổng WA (mm²) | TB / max (s) | Timeout |
|---|---:|---|---:|---:|---:|---:|---:|---:|
| [train/contact](../runs/largefirst_20261213/train/contact/results.csv) | Hoàn tất: 500/500 | Khớp | 500/500 | 9,043 | 18.086 | 959,867,123.56 | 17.61 / 17.87 | 0 |
| [train/large25](../runs/largefirst_20261213/train/large25/results.csv) | Hoàn tất: 500/500 | Khớp | 500/500 | 8,881 | 17.762 | 1,026,722,191.35 | 17.61 / 17.90 | 0 |
| [train/large50](../runs/largefirst_20261213/train/large50/results.csv) | Hoàn tất: 500/500 | Khớp | 500/500 | 8,923 | 17.846 | 1,012,052,967.15 | 17.61 / 17.88 | 0 |
| [holdout/contact](../runs/largefirst_20261213/holdout/contact/results.csv) | Hoàn tất: 500/500 | Khớp | 500/500 | 9,237 | 18.474 | 956,404,606.51 | 17.61 / 17.89 | 0 |
| [holdout/large50](../runs/largefirst_20261213/holdout/large50/results.csv) | Hoàn tất: 500/500 | Khớp | 500/500 | 9,126 | 18.252 | 1,001,095,262.02 | 17.61 / 17.94 | 0 |

## So sánh cùng tập file và ngân sách

Thắng/thua/hòa xét WA (hòa khi chênh < 0,01 mm²). WA = L × W − n × A_bộ; tổng số bộ được báo riêng vì diện tích một bộ khác nhau giữa các file. Tiết kiệm WA và chênh số bộ dương nghĩa là cấu hình mới tốt hơn đối chứng.

- **train/large25 so với contact:** WA tiết kiệm -66,855,067.79 mm² (-6.965%); 8 thắng / 162 thua / 330 hòa; chênh tổng số bộ -162 (8 file tăng / 162 giảm / 330 bằng).
- **train/large50 so với contact:** WA tiết kiệm -52,185,843.59 mm² (-5.437%); 10 thắng / 129 thua / 361 hòa; chênh tổng số bộ -120 (10 file tăng / 129 giảm / 361 bằng).
- **holdout/large50 so với contact:** WA tiết kiệm -44,690,655.50 mm² (-4.673%); 11 thắng / 121 thua / 368 hòa; chênh tổng số bộ -111 (11 file tăng / 121 giảm / 368 bằng).

### File tiết kiệm WA nhiều nhất: holdout/large50

| File | Bộ contact → mới | Chênh bộ | WA tiết kiệm (mm²) |
|---|---:|---:|---:|
| [set_000873.json](../runs/largefirst_20261213/holdout/large50/out/set_000873.json) | 7 → 8 | +1 | +874,600.88 |
| [set_000566.json](../runs/largefirst_20261213/holdout/large50/out/set_000566.json) | 15 → 16 | +1 | +456,668.91 |
| [set_000303.json](../runs/largefirst_20261213/holdout/large50/out/set_000303.json) | 16 → 17 | +1 | +421,219.73 |
| [set_000757.json](../runs/largefirst_20261213/holdout/large50/out/set_000757.json) | 16 → 17 | +1 | +414,561.10 |
| [set_000391.json](../runs/largefirst_20261213/holdout/large50/out/set_000391.json) | 17 → 18 | +1 | +410,470.32 |

### File giảm chất lượng nhiều nhất: holdout/large50

| File | Bộ contact → mới | Chênh bộ | WA tiết kiệm (mm²) |
|---|---:|---:|---:|
| [set_000854.json](../runs/largefirst_20261213/holdout/large50/out/set_000854.json) | 7 → 6 | -1 | -1,007,555.47 |
| [set_000243.json](../runs/largefirst_20261213/holdout/large50/out/set_000243.json) | 8 → 7 | -1 | -890,839.00 |
| [set_000225.json](../runs/largefirst_20261213/holdout/large50/out/set_000225.json) | 9 → 8 | -1 | -793,190.67 |

## Thiết kế và thay đổi thứ tự xếp

Danh sách cố định: [largefirst_split_20261213.json](../research/largefirst_split_20261213.json), seed 1313, hai nhóm không giao nhau. Chọn ngưỡng chỉ dùng tuning; holdout không tham gia chọn. Cả ba cấu hình dùng cùng `nest_largefirst.exe`, seed solver 1, `--time 20`, 8 tiến trình × 2 luồng. Thời gian trong bảng là wall time đo thực tế, bao gồm khởi động/ghi kết quả; giới hạn cứng của công cụ benchmark được lưu riêng trong meta.json, không phải ngân sách tìm kiếm 20 giây.

| Cấu hình | Tham số ngoài `--time 20 --threads 2 --seed 1` |
|---|---|
| contact | `--variants 32 --param startSort=1 --param contactSamples=2` |
| large25 | như contact, thêm `--large-first 0.25` |
| large50 | như contact, thêm `--large-first 0.50` |

Với diện tích gốc từng loại mảnh, lấy `maxArea` là diện tích lớn nhất; loại có `area >= maxArea × ngưỡng` thuộc nhóm lớn. Duyệt nhóm lớn theo ưu tiên giảm dần hiện có, mỗi vòng lấy một bản sao của từng loại còn hoạt động, đến khi đủ `quantity × N` của mọi loại lớn. Sau đó xếp toàn bộ nhóm nhỏ thành khối theo ưu tiên giảm dần. `N` là số bộ đang thử; “một bản sao mỗi lượt” không giả định các loại có cùng quantity.

Hai pha dùng cùng BLF instance và cùng danh sách vật cản; nhóm nhỏ tiếp tục tìm từ `x0 = 0`, nên có thể lấp khe cũ trên cả tấm vải. “Nhỏ sau cùng” chỉ là **thứ tự đặt**, không phải yêu cầu đặt nhóm nhỏ ở bên phải. Mỗi loại vẫn có đủ `quantity × N` bản sao. Tấm vải gốc vẫn là **6000 × 1500 mm**; không đổi đường viền, kích thước, số lượng mảnh hoặc khe 1 mm. Đây là heuristic thay thứ tự khởi tạo, sau đó vẫn dùng tìm kiếm contact/GLS hiện có.

## Cách hiểu và giới hạn

Mỗi cấu hình được đo một lượt/seed; lịch CPU và thời điểm dừng có thể làm kết quả dao động. Chưa có bằng chứng đạt tối ưu toàn cục hoặc thắng trên mọi test ẩn. Tập holdout chỉ độc lập với bước chọn ngưỡng của thí nghiệm này, không phải dữ liệu chưa từng xem trong toàn bộ quá trình phát triển. Không cộng kết quả tuning với holdout rồi gọi đó là 1.000 đánh giá độc lập.

Cột hợp lệ dựa trên kết quả `tools/checker.py` do benchmark ghi vào CSV. Báo cáo chỉ đọc các số đo và metadata đã lưu; không tự chạy lại solver hoặc validator. Lời giải lỗi/timeout được công cụ benchmark chấm `n = 0`, `WA = L × W`.

## Case thành công riêng lẻ

Qua các cấu hình/ngưỡng đã thử có 25 file khác nhau mà large-first vượt contact ở cùng 20 giây. Đây là phép hợp kết quả nhiều cấu hình, không phải thành tích của một cấu hình duy nhất.

Trong đó 20 file có số bộ vượt cả kho cũ lẫn đối chứng contact của lượt này. Các kỷ lục cũ này đến từ lượt phase-1-only 15 giây, nên không gọi đây là thắng một bản chạy 60/120 giây. [Danh sách và nguồn đối chứng](../runs/largefirst_20261213/largefirst_new_records.json).

Ví dụ holdout `set_000873`: contact 7 bộ → large50 8 bộ, WA giảm 874.600,88 mm². Cả hai cùng ngân sách 20 giây và đã qua checker. [Hình so sánh](../research/visuals/largefirst_holdout_large50_set_000873_comparison.png).

Hướng xem xét tiếp: giữ các biến thể cũ và chỉ thêm thử nghiệm xen kẽ một cặp mảnh lớn có hình dạng/số lượng gần nhau. Đây là giả thuyết, chưa được đo trong lượt này.

## Thay đổi kho best offline — ngân sách hỗn hợp

So [best_before.json](../runs/largefirst_20261213/best_before.json) với [manifest hiện tại](../runs/best_all_20261212/manifest.json) trên các tên file chung. Kho chọn lời giải tốt nhất từ nhiều lượt/ngân sách; số liệu này không phải benchmark cùng 20 giây và không quy toàn bộ cải thiện cho large-first.

1,000 file chung: tổng WA 2,009,114,396.62 → 1,888,073,083.32 mm²; tiết kiệm 121,041,313.30 mm² (+6.025%); chênh tổng số bộ +293; 277 tốt hơn / 0 kém hơn / 723 bằng. Thêm 0 file, mất 0 file; các file thêm/mất không nằm trong tổng chênh trên.

## Tạo lại báo cáo

Tại thư mục `phat_trien`:

```powershell
.\scripts\python.ps1 research/report_largefirst.py --check
.\scripts\python.ps1 research/report_largefirst.py
```

`--check` chỉ in trạng thái, không ghi file. Lệnh thường ghi báo cáo này và [report_summary.json](../runs/largefirst_20261213/report_summary.json). Có thể chạy lại trong lúc benchmark đang chạy: CSV còn thiếu chỉ được báo là một phần.
