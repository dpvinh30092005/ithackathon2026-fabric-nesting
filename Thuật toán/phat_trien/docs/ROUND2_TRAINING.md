# Thử nghiệm tiếp: NFP contact và so sánh với leader

Lưu ý nguồn đối chứng: các lượt ghi tên leader trong báo cáo là kết quả Codex đã chạy lại code gốc trước đây, không phải bố cục do leader cung cấp. Từ yêu cầu ngày 13/12/2026, chỉ dùng các kết quả đã lưu cố định, không thực thi lại solver gốc. Bảng này ghi lại thí nghiệm cũ, không làm mới đối chứng.

## Kết luận theo dữ liệu đã hoàn tất

Chỉ so trực tiếp các lượt có cùng tập file, thời gian và số luồng. Các lượt 30 giây dùng để sàng lọc cấu hình; không dùng để tuyên bố thắng lượt 60 giây của leader.

| Lượt | File | Hợp lệ | Bộ/file | Tổng WA (mm²) | Thời gian TB / max (s) |
|---|---:|---:|---:|---:|---:|
| [Train: leader gốc, 60 s](../runs/20261212-204006_round2_leader60/results.csv) | 50 | 100% | 17.680 | 92,868,643.19 | 57.59 / 57.79 |
| [Train: 32 biến thể, 30 s](../runs/round2_screen30/expanded32/results.csv) | 50 | 100% | 17.640 | 95,416,011.21 | 27.66 / 28.80 |
| [Train: 48 biến thể + khối ngắn, 30 s](../runs/round2_screen30/mixed48/results.csv) | 50 | 100% | 17.560 | 97,145,633.07 | 27.71 / 28.44 |
| [Train: nhóm độc lập + restart, 30 s](../runs/round2_screen30/restart/results.csv) | 50 | 100% | 17.640 | 94,962,262.31 | 27.66 / 28.43 |
| [Train: nhóm độc lập + restart, 60 s](../runs/round2_confirm60/restart/results.csv) | 50 | 100% | 17.680 | 94,013,362.66 | 57.57 / 57.74 |
| [Train: NFP contact, 60 s](../runs/round2_contact60/contact/results.csv) | 50 | 100% | 17.780 | 91,677,125.59 | 57.58 / 57.68 |
| [Holdout: leader gốc, 60 s](../runs/20261212-230259_round2_holdout_leader60/results.csv) | 50 | 100% | 19.060 | 93,614,324.36 | 57.56 / 57.61 |
| [Holdout: NFP contact, 60 s](../runs/round2_holdout60/contact/results.csv) | 50 | 100% | 19.140 | 91,908,773.43 | 57.56 / 57.61 |

**Train: restart so với leader:** chênh tổng số bộ +0; 4 file tăng, 4 file giảm, 42 file bằng. WA giảm -1,144,719.47 mm² (-1.233%).

**Train: contact so với leader:** chênh tổng số bộ +5; 7 file tăng, 2 file giảm, 41 file bằng. WA giảm 1,191,517.59 mm² (1.283%).

**Holdout: contact so với leader:** chênh tổng số bộ +4; 8 file tăng, 4 file giảm, 38 file bằng. WA giảm 1,705,550.94 mm² (1.822%).

## Kiểm tra 16 luồng / giới hạn 120 giây

Hai file cố định lấy ở vị trí 0 và 25 trong danh sách holdout đã sắp xếp. Chạy lần lượt từng file, 16 luồng, cùng seed 1. Mẫu nhỏ này kiểm tra chế độ chạy và thời gian, không dùng để suy rộng ưu thế trên toàn bộ dữ liệu.

| Bản | File | Tổng số bộ | Hợp lệ | Thời gian max (s) |
|---|---:|---:|---:|---:|
| Leader gốc | 2 | 56 | 100% | 117.534 |
| NFP contact | 2 | 56 | 100% | 117.665 |

## Thiết kế thử nghiệm

50 file chọn cấu hình và 50 file holdout mới lấy từ 900 file chưa dùng trong hai mẫu của đợt trước, seed 1312. Danh sách cố định ở [round2_split.json](../research/round2_split.json). Cấu hình contact được chọn trên train trước khi chạy holdout. CPU Ryzen 7 4800H: 4 tiến trình × 4 luồng, g++ 16.2.0, C++17, -O2. Đối chứng dùng đúng `nest_baseline.exe` đã biên dịch từ mã gốc của leader, không có thay đổi thuật toán.

Mỗi cấu hình chạy một lượt/seed trên mỗi mẫu. Kết quả có nhiễu do lịch CPU; không chứng minh tối ưu toàn cục hoặc ưu thế trên mọi test ẩn. Các file bị giảm được giữ nguyên lời giải tốt hơn trong kho offline. Kho này không được solver dùng để nhận diện input hoặc trả bố cục dựng sẵn.

## Các thay đổi thực hiện

1. **Portfolio mở rộng:** giữ 16 biến thể gốc khi `--order-jitter 0`, thêm biến thể ưu tiên loại, khối 2–8 bản sao và thứ tự từng bản sao. Tăng số biến thể có thể tốn thời gian của GLS, nên không mặc định rằng nhiều hơn sẽ tốt hơn.
2. **Worker độc lập và restart:** thử các kiểu co strip/di chuyển khác nhau và quay lại một bố cục khởi đầu khác nếu không tiến bộ. Ở train 60 giây, tổng WA chưa thắng leader; giữ là cấu hình thử nghiệm.
3. **NFP contact:** với mảnh đang va chạm, tìm các điểm gần nhất trên biên vùng cấm của mảnh lân cận, cắt các đoạn biên theo vùng đặt hợp lệ trong tấm vải. Các điểm này đi qua hàm tính va chạm đầy đủ trước khi được chọn; các mẫu ngẫu nhiên và coordinate descent vẫn được dùng khi cần. Kết quả chỉ được xuất khi validator kiểm tra thành công trên hình học gốc.
4. **Đường dẫn tiếng Việt:** đọc command line Windows dạng Unicode và mở file qua đường dẫn UTF-8. Đã kiểm tra đọc, ghi, thay file và resume trong thư mục/tên file có dấu.

## Chạy lại

Tại thư mục `phat_trien`:

```powershell
.\scripts\build-portable.ps1 -OutputName nest_contact
.\build\nest_contact.exe data/raw/train/set_000000.json out.json --time 120 --threads 16 --variants 32 --param startSort=1 --param contactSamples=2
.\scripts\python.ps1 tools/checker.py data/raw/train/set_000000.json out.json
.\scripts\train-round2.ps1 -Group train -Configs baseline,contact -Time 60
.\scripts\train-round2.ps1 -Group holdout -Configs baseline,contact -Time 60
```

Hoặc dùng `../Chay.ps1 -InputJson ... -OutputJson ...` để chạy cấu hình contact và kiểm tra đầu ra. Cờ `-Resume` chỉ dùng thử tiếp offline, giữ lại lời giải cũ đã qua validator.

## Kiểm tra

- 51.930 kiểm tra C++ qua, gồm kiểm tra contact tách hai mảnh khi tắt toàn bộ mẫu ngẫu nhiên/CD, và kiểm tra restart trả điều khiển về driver.
- Toàn bộ 92 kiểm thử Python qua, gồm giữ best, resume và Unicode.
- Từng lời giải benchmark đều được `tools/checker.py` kiểm tra độc lập.

## Kho best đã cập nhật

Đã kiểm tra lại và giữ 1000 lời giải, tổng 18,348 bộ, tổng WA 1,888,073,083.32 mm². Đây là kết quả chọn tốt nhất từ nhiều lượt thử với ngân sách khác nhau, không phải điểm của một cấu hình hay một lần chạy duy nhất.

[Manifest](../runs/best_all_20261212/manifest.json) · [Bản vá code so với ZIP gốc](../research/changes_round2.patch)
