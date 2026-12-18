# Đối chứng cố định

Các bố cục ở đây là **kết quả Codex đã chạy lại code leader trước đây**, không phải file bố cục do leader cung cấp. Từ yêu cầu mới của người dùng, không chạy lại solver gốc hoặc tạo lại các bố cục này.

- `dau_vao/`: 7 input gốc cho các case tương ứng.
- `bo_cuc/`: 7 lời giải đã lưu, giữ cố định theo từng case.
- `manifest.json`: nguồn kết quả, tham số lần chạy trước và SHA-256 của input/bố cục.
- `results.csv`: số đo cũ để đối chiếu, không chạy lại.

Mỗi lần so sánh phải dùng cùng input, cùng file bố cục tham chiếu và kiểm tra mã băm. Chỉ chạy bản phát triển. Những hình minh họa dùng các case khác nhau không được mô tả như cùng một bố cục leader thay đổi.

ZIP leader hiện có mã nguồn và hình minh họa, nhưng không có bộ JSON lời giải cuối cho 1.000 case. Nếu sau này có file bố cục do leader cung cấp, cần ghi nguồn riêng và dùng trực tiếp làm tham chiếu; không thay nhãn các file Codex tạo ở đây thành file của leader.
