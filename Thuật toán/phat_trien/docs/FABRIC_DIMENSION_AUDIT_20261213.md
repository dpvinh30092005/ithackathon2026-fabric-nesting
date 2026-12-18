# Kiểm tra kích thước vải ngày 13/12/2026

**Kết luận: dữ liệu train và kết quả so sánh vẫn dùng đúng vải 6.000 × 1.500 mm của đề và leader, diện tích 9.000.000 mm². Không phát hiện thay đổi kích thước, nên không cần train lại vì lý do này.**

## Đã đối chiếu

- Đủ 1.000 JSON trong ZIP dataset chính thức được lưu tại `D:\Hackathon\setup\dataset.zip`: tất cả có `L=6000`, `W=1500`.
- 1.000 JSON tại thư mục dữ liệu dùng cho đối chứng leader và 1.000 JSON tại `phat_trien/data/raw/train` khớp ZIP từng byte qua SHA-256. Như vậy cả kích thước vải, đỉnh mảnh và quantity đều được giữ nguyên.
- 422 mã băm input ghi trong 11 file metadata của các lượt chạy khớp dữ liệu gốc. Một số lượt cũ chưa ghi mã băm; metadata riêng của các lượt đó không chứng minh được nội dung quá khứ. Kiểm tra lại đầu ra dưới đây dùng dữ liệu gốc, không dựa vào việc tin metadata.
- Checker được lấy từ `leader_goc/ithackathon2026-fabric-nesting-main/tools/checker.py` và đối chiếu từng byte với ZIP code gốc của leader.

## Kiểm tra lại kết quả bằng dữ liệu và checker gốc

| Nhóm lời giải | Số lần kiểm tra | Hợp lệ | Số bộ khớp kết quả đã lưu |
|---|---:|---:|---:|
| Kho best | 1.000 | 1.000 | 1.000 |
| Leader và NFP contact: 50 file train, mỗi bản 50 file | 100 | 100 | 100 |
| Leader và NFP contact: 50 file holdout, mỗi bản 50 file | 100 | 100 | 100 |
| Leader và NFP contact: 2 file ở 120 giây, mỗi bản 2 file | 4 | 4 | 4 |
| **Tổng** | **1.204** | **1.204** | **1.204** |

Mỗi lần kiểm tra dùng input gốc 6.000 × 1.500 mm. Checker kiểm tra hình dạng sau xoay/dời, biên vải gốc, khe cắt và đủ bộ; không nới kích thước vải. Vì số bộ và tính hợp lệ được giữ nguyên, kết quả so sánh 60 giây của đợt trước vẫn có hiệu lực trên kích thước gốc.

Chi tiết từng file: [fabric_dimension_audit_20261213.json](../runs/fabric_dimension_audit_20261213.json).

## Vì sao trong code có 3 × L?

Cả mã nguồn leader và bản phát triển đều đã có vùng tìm kiếm tạm `3L × W`, tức 18.000 × 1.500 mm với dữ liệu này. Nó dùng để dựng một phương án chưa vừa rồi nén lại. Giá trị này không gán lại `pr.L` hay `pr.W` của bài toán.

- [Parser của leader](../../leader_goc/ithackathon2026-fabric-nesting-main/solver/src/io/problem.cpp) và [parser phát triển](../solver/src/io/problem.cpp) đọc `L`, `W` trực tiếp từ JSON.
- [Vùng tạm trong mã gốc](../../leader_goc/ithackathon2026-fabric-nesting-main/solver/src/place/blf.hpp) và [vùng tạm trong bản phát triển](../solver/src/place/blf.hpp) đều có hệ số 3 từ trước.
- [Phase 1](../solver/src/place/portfolio.cpp) chỉ nhận bố cục khi chiều dài sử dụng `<= pr.L`.
- [Phase 2](../solver/src/opt/explore.cpp) chỉ trả bố cục thành công khi đã nén xuống `<= L` gốc.
- [Validator](../solver/src/validate/validate.cpp) và [bước xuất kết quả](../solver/src/main.cpp) kiểm tra theo `pr` gốc. Các file validator không thay đổi so với leader.

Các kích thước nhỏ trong unit test là dữ liệu kiểm thử logic, không phải dataset train hay điểm benchmark. Phần vải trong hình minh họa cũng được vẽ theo `L`, `W` lấy từ JSON gốc; thu/phóng ảnh không đổi đơn vị mm của bố cục.

## Chốt bảo vệ cho các lần chạy tiếp

- `scripts/train.ps1` và `scripts/train-round2.ps1` luôn truyền `--sheet-size 6000 1500`.
- `tools/experiment.py` kiểm tra tất cả input trước khi chạy solver. Nếu khác kích thước, chương trình dừng; không sửa input và không tự thay kích thước.
- `Chay.ps1` cũng từ chối input có kích thước khác 6.000 × 1.500 mm.
- Metadata của lượt chạy mới ghi rõ kích thước vải theo từng input. Hai kiểm thử về chặn sai kích thước đều qua.
- Solver lõi tiếp tục đọc kích thước từ input để giữ tính tổng quát và phục vụ unit test; thuật toán chỉ tìm cách xoay và di chuyển mảnh, không co giãn vải hay mảnh.

Chạy lại cuộc kiểm tra:

```powershell
.\scripts\python.ps1 tools/audit_dimensions.py
```
