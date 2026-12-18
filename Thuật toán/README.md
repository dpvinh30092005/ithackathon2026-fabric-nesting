# Thuật toán xếp rập

**Yêu cầu từ 13/12/2026:** chỉ chạy và phát triển bản trong `phat_trien`. Không chạy lại solver gốc của leader hoặc tạo lại đối chứng leader. `leader_goc` giữ tài liệu/mã gốc; kết quả do Codex từng chạy lại được ghi riêng là “đối chứng đã lưu”, không gọi là bố cục do leader cung cấp. Đối chiếu cùng một case với một bố cục tham chiếu cố định.

Đã [kiểm tra lại kích thước vải](phat_trien/docs/FABRIC_DIMENSION_AUDIT_20261213.md): toàn bộ 1.000 input giữ nguyên 6.000 × 1.500 mm; 1.204 lời giải được checker gốc chấp nhận trên kích thước này. Các lệnh train và `Chay.ps1` sẽ dừng nếu input khác kích thước gốc, không tự sửa dữ liệu.

Thư mục làm việc mới theo yêu cầu. Các file gốc ở `D:\Hackathon\ithackathon2026-fabric-nesting-main.git` được giữ nguyên.

- `leader_goc/ithackathon2026-fabric-nesting-main/`: mã nguồn nguyên bản lấy từ ZIP của leader, dùng đối chứng.
- `tai_lieu_goc/ma_nguon_leader.zip`: bản ZIP gốc.
- `tai_lieu_goc/de_thi_chinh_thuc.txt`, `anh_quy_tac/`: đề và 7 ảnh quy tắc bạn cung cấp.
- `tai_lieu_goc/README_dataset.md`: mô tả bộ dữ liệu chính thức.
- `phat_trien/solver/`, `tools/`, `scripts/`: mã nguồn và công cụ đang phát triển.
- `phat_trien/data/raw/train/`: đủ 1.000 file JSON mẫu.
- `phat_trien/build/nest.exe`: solver phát triển đã biên dịch.
- `phat_trien/build/nest_baseline.exe`: bản chạy gốc của leader được giữ riêng.
- `phat_trien/runs/best_all_20261212/`: 1.000 lời giải tốt nhất sau khi gộp cả hai đợt, kèm manifest.
- `phat_trien/research/round2_split.json`: 50 file chọn cấu hình và 50 file kiểm tra độc lập của đợt tiếp theo, không trùng 100 file đã dùng trước đó.

## Chạy

Mở PowerShell tại `phat_trien`:

```powershell
.\build\nest_contact.exe data/raw/train/set_000000.json out.json --time 120 --threads 16 --variants 32 --param startSort=1 --param contactSamples=2
.\scripts\python.ps1 tools/checker.py data/raw/train/set_000000.json out.json
```

Tổng số luồng của các tiến trình chạy đồng thời nên không vượt 16 trên máy này. Ví dụ: 4 tiến trình × 4 luồng.

`scripts/build-portable.ps1` và `scripts/python.ps1` tự tìm môi trường đang có tại `D:\Hackathon\setup`. Không cần chuyển hoặc xóa thư mục môi trường này. Mã nguồn, dữ liệu, đề và kết quả quan trọng đều đã được sao chép vào thư mục mới.
Khi biên dịch lại bằng `build-portable.ps1`, dùng PowerShell 7. Các bản `.exe` đã được biên dịch sẵn.

## Thử nghiệm tiếp

[Đợt xen kẽ mảnh lớn, mảnh nhỏ sau cùng trên 1.000 case](phat_trien/docs/LARGE_FIRST_20261213.md):
500 case chọn ngưỡng + 500 case kiểm tra, cùng 20 giây/case. Ngưỡng tốt hơn trong hai cách vẫn tăng WA 4,673% trên tập kiểm tra so với contact, nên giữ contact làm cấu hình chạy khuyến nghị. Có những case riêng lẻ được lợi và lời giải tốt hơn đã được gộp vào kho best; đây không phải cải thiện cho toàn bộ tập.

Đối chứng ghép cặp leader/contact trên 800 JSON đa khổ đã hoàn tất, chạy đồng thời từng cặp: [báo cáo](phat_trien/docs/LEADER_VS_CONTACT_20261214.md), dữ liệu và kết quả trong `D:\Hackathon\leader_contact_20261214`.

Đợt trước: [báo cáo](phat_trien/docs/EXPERIMENTS_20261212.md). Đợt NFP contact 60 giây: [ROUND2_TRAINING.md](phat_trien/docs/ROUND2_TRAINING.md), kết quả riêng trong `phat_trien/runs/round2_*`.

Trong lượt 60 giây/file, bản contact giảm tổng WA 1,283% trên 50 file chọn cấu hình và 1,822% trên 50 file kiểm tra độc lập so với leader, tất cả hợp lệ. Đây là kết quả trên mẫu đã đo, chưa chứng minh tối ưu toàn cục. `Chay.ps1 -InputJson ... -OutputJson ...` chạy cấu hình này và kiểm tra đầu ra; phần checker là công cụ kiểm tra offline ngoài thời gian solver.

Các hướng mới: giữ 16 biến thể của leader và thêm thứ tự xếp theo khối/ngẫu nhiên từng bản sao; chia worker thành các nhóm tìm kiếm khác nhau; khởi động lại khi mắc kẹt. Chỉ kết luận tốt hơn khi có kết quả đối chứng được checker chấp nhận. Không dùng các bố cục lưu sẵn để nhận diện test khi nộp bài.
