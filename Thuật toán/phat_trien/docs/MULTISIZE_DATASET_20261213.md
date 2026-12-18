# Bộ JSON mở rộng cho nhiều khổ vải

Đã tạo `data/generated_multisize/` với **1.000 JSON** theo đúng schema input của leader: `{L, W, pieces}`. Tất cả vertices, IDs, quantity và radius được chép nguyên trạng về giá trị từ dữ liệu chính thức. Chỉ `L`, `W` là số nguyên khác đi. Bộ train chính thức tại `data/raw/train/` không đổi.

| Khổ vải (mm) | Số case | Nhóm |
|---|---:|---|
| 6000 × 1500 | 80 | Kích thước chính thức |
| 3000/4500/9000/12000 × 1500 | 320 | Khổ ngang ngắn đến dài |
| 3000 × 3000 | 80 | Gần vuông |
| 6000/12000 × 750 | 160 | Khổ ngang hẹp |
| 1500 × 6000; 750 × 12000; 600 × 9000; 1500 × 3000 | 320 | Khổ dọc |
| 450 × 1500 | 20 | Stress: chiều dài ngắn, có thể không xếp vừa |
| 6000 × 500 | 20 | Stress: chiều rộng hẹp, có thể không xếp vừa |

Mỗi stratum được chia đôi: 500 input train và 500 input holdout. [Manifest](../research/generated_multisize_manifest.json) lưu file nguồn, khổ vải, stratum và SHA-256; [split](../research/generated_multisize_split.json) khóa danh sách train/holdout. Sinh lại không ghi đè thư mục đã tồn tại.

Đây là **mở rộng tổng hợp khổ vải**, không phải 1.000 hình rập mới hay bộ test chính thức. Hình học rập không bị co giãn. Vì dữ liệu lặp lại các hình dạng cũ ở khổ mới, kết quả chỉ là bước kiểm tra tính thích nghi theo L/W; không chứng minh tối ưu cho mọi kích thước hoặc mẫu rập mới.

## Benchmark sàng lọc

Tập nhanh gồm 100 train và 100 holdout, lấy theo tầng kích thước: 8 từ mỗi trong 12 khổ mà cả hai chiều từ 600 mm trở lên và 2 từ mỗi khổ stress. So sánh contact với large-first ở 25%/50% trên cùng file và cùng ngân sách:

```powershell
./scripts/python.ps1 tools/make_multisize_benchmark_split.py
./scripts/train-multisize.ps1 -Group train -Time 12 -Jobs 8 -Threads 2 -Configs contact,large25,large50
```

Trong mẫu thăm dò 100 train, contact có tổng WA thấp hơn large50 **6,21%** và large25 **8,02%**. Trên 100 holdout, large50 có WA cao hơn contact **7,03%**. Tất cả output đều hợp lệ. Vì vậy large-first chưa phải lựa chọn tốt hơn contact ở thử nghiệm đa khổ này. Kết quả chi tiết theo từng kích thước nằm trong [báo cáo benchmark](MULTISIZE_BENCHMARK_20261213.md).

Đây là một **mẫu sàng lọc phân tầng**, không phải 1.000-case benchmark toàn diện; mọi kích thước được chia train/holdout trong dataset tổng hợp, nhưng mỗi split chỉ chạy 100 case. Không khẳng định tổng quát cho mọi L/W.

`--time` là ngân sách **mỗi input**. Tám job × hai luồng tương ứng 16 luồng máy. Các khổ cực đoan vượt ngoài tập này vẫn cần guard tài nguyên và kiểm tra runtime.
