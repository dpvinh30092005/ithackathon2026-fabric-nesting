# Benchmark sàng lọc đa khổ vải

Các JSON được tạo theo schema leader, giữ nguyên hình rập/quantity từ input chính thức; chỉ thay L/W. Đây là mở rộng tổng hợp khổ vải, không phải bộ hình rập chính thức mới.

Các input được kiểm tra kích thước từ chính JSON; sheet size không bị sửa bởi solver. 500 case train và 500 case holdout thuộc split tổng hợp, mẫu benchmark phân tầng 100/100. Thời gian 12 giây/file, 8 tiến trình × 2 luồng.

## Khổ vải trong mẫu benchmark

| Khổ (mm) | Train | Holdout | Loại |
|---|---:|---:|---|
| 12000x1500 | 8 | 8 | Khổ có thể đặt từng mảnh |
| 12000x750 | 8 | 8 | Khổ có thể đặt từng mảnh |
| 1500x3000 | 8 | 8 | Khổ có thể đặt từng mảnh |
| 1500x6000 | 8 | 8 | Khổ có thể đặt từng mảnh |
| 3000x1500 | 8 | 8 | Khổ có thể đặt từng mảnh |
| 3000x3000 | 8 | 8 | Khổ có thể đặt từng mảnh |
| 4500x1500 | 8 | 8 | Khổ có thể đặt từng mảnh |
| 450x1500 | 2 | 2 | Stress/no-fit |
| 6000x1500 | 8 | 8 | Khổ có thể đặt từng mảnh |
| 6000x500 | 2 | 2 | Stress/no-fit |
| 6000x750 | 8 | 8 | Khổ có thể đặt từng mảnh |
| 600x9000 | 8 | 8 | Khổ có thể đặt từng mảnh |
| 750x12000 | 8 | 8 | Khổ có thể đặt từng mảnh |
| 9000x1500 | 8 | 8 | Khổ có thể đặt từng mảnh |

## Kết quả

WA và số bộ được so sánh chỉ trong cùng một split. Các stress case có thể hợp lệ n=0 nếu vải quá hẹp/ngắn. Không suy rộng điểm qua khổ vải khác nhau.

| Nhóm / cấu hình | Case | WA tiết kiệm so với contact | Chênh bộ | Thắng / thua / hòa |
|---|---:|---:|---:|---:|
| train/large25 | 100 | -15,405,166.03 mm² (-8.02%) | -36 | 2 / 35 / 63 |

### Chi tiết theo khổ: train/large25

| Khổ (mm) | n | Δ WA | Δ bộ | Thắng/thua/hòa |
|---|---:|---:|---:|---:|
| 450x1500 | 2 | +0.00 mm² | +0 | 0/0/2 |
| 600x9000 | 8 | -1,040,920.71 mm² | -2 | 0/2/6 |
| 750x12000 | 8 | -348,457.78 mm² | +0 | 1/1/6 |
| 1500x3000 | 8 | -737,013.16 mm² | -2 | 0/2/6 |
| 1500x6000 | 8 | -1,857,903.72 mm² | -3 | 0/3/5 |
| 3000x1500 | 8 | -928,423.17 mm² | -2 | 0/2/6 |
| 3000x3000 | 8 | -462,727.86 mm² | -1 | 0/1/7 |
| 4500x1500 | 8 | -1,340,468.18 mm² | -3 | 0/3/5 |
| 6000x500 | 2 | -399,754.73 mm² | -1 | 0/1/1 |
| 6000x750 | 8 | -494,919.04 mm² | -1 | 0/1/7 |
| 6000x1500 | 8 | -1,666,354.77 mm² | -5 | 0/4/4 |
| 9000x1500 | 8 | -2,385,870.66 mm² | -7 | 0/6/2 |
| 12000x750 | 8 | -1,376,427.27 mm² | -4 | 0/4/4 |
| 12000x1500 | 8 | -2,365,925.00 mm² | -5 | 1/5/2 |
| train/large50 | 100 | -11,931,498.60 mm² (-6.21%) | -26 | 3 / 30 / 67 |

### Chi tiết theo khổ: train/large50

| Khổ (mm) | n | Δ WA | Δ bộ | Thắng/thua/hòa |
|---|---:|---:|---:|---:|
| 450x1500 | 2 | +0.00 mm² | +0 | 0/0/2 |
| 600x9000 | 8 | -1,040,920.71 mm² | -2 | 0/2/6 |
| 750x12000 | 8 | +543,712.46 mm² | +1 | 1/0/7 |
| 1500x3000 | 8 | -416,914.92 mm² | -1 | 0/1/7 |
| 1500x6000 | 8 | -2,211,333.23 mm² | -4 | 0/4/4 |
| 3000x1500 | 8 | -591,079.51 mm² | -1 | 0/1/7 |
| 3000x3000 | 8 | -462,727.86 mm² | -1 | 0/1/7 |
| 4500x1500 | 8 | -1,340,468.18 mm² | -3 | 0/3/5 |
| 6000x500 | 2 | -399,754.73 mm² | -1 | 0/1/1 |
| 6000x750 | 8 | -494,919.04 mm² | -1 | 0/1/7 |
| 6000x1500 | 8 | -1,367,801.78 mm² | -4 | 0/4/4 |
| 9000x1500 | 8 | -1,495,404.18 mm² | -4 | 0/4/4 |
| 12000x750 | 8 | -693,142.09 mm² | -2 | 1/3/4 |
| 12000x1500 | 8 | -1,960,744.83 mm² | -3 | 1/5/2 |
| holdout/large50 | 100 | -13,561,545.21 mm² (-7.03%) | -29 | 2 / 30 / 68 |

### Chi tiết theo khổ: holdout/large50

| Khổ (mm) | n | Δ WA | Δ bộ | Thắng/thua/hòa |
|---|---:|---:|---:|---:|
| 450x1500 | 2 | +0.00 mm² | +0 | 0/0/2 |
| 600x9000 | 8 | -321,363.93 mm² | -1 | 0/1/7 |
| 750x12000 | 8 | -2,584,390.97 mm² | -6 | 0/5/3 |
| 1500x3000 | 8 | -801,273.34 mm² | -2 | 0/2/6 |
| 1500x6000 | 8 | -2,174,214.50 mm² | -4 | 0/4/4 |
| 3000x1500 | 8 | +502,015.72 mm² | +2 | 2/0/6 |
| 3000x3000 | 8 | -1,145,480.69 mm² | -3 | 0/3/5 |
| 4500x1500 | 8 | +0.00 mm² | +0 | 0/0/8 |
| 6000x500 | 2 | +0.00 mm² | +0 | 0/0/2 |
| 6000x750 | 8 | -273,307.90 mm² | -1 | 0/1/7 |
| 6000x1500 | 8 | -1,284,008.48 mm² | -3 | 0/3/5 |
| 9000x1500 | 8 | -2,017,988.33 mm² | -4 | 0/4/4 |
| 12000x750 | 8 | -1,667,810.32 mm² | -3 | 0/3/5 |
| 12000x1500 | 8 | -1,793,722.48 mm² | -4 | 0/4/4 |

Lượt này chỉ sàng lọc 100 case phân tầng, không chứng minh hỗ trợ mọi kích thước. Các khổ rất lớn có thể cần giới hạn bộ nhớ/số copies; khổ nhỏ có thể hợp lệ không xếp được. Checker vẫn xác nhận từng bố cục theo đúng L/W của input.
