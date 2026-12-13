# Căn cứ hồ sơ và kế hoạch nộp proposal

Đối chiếu ngày 13/12/2026 với hai tệp BTC do nhóm cung cấp trong Downloads. Không sửa tệp gốc.

## 1. Mốc thời gian có thể dẫn chứng

Nguồn: **03 - Thể lệ IT Hackathon.docx**, Điều 7.2 và bảng tại Điều 8.

| Mốc | Nội dung trong nguồn | Kết luận |
|---|---|---|
| Đăng ký | “03/12/2026 – 20/12/2026 (23:59 giờ VN)” | Hạn đăng ký là 20/12/2026, 23:59 giờ VN |
| Thành phần đăng ký | Điều 7.2 yêu cầu tên đội, trưởng nhóm và “đề cương nghiên cứu (proposal)” | Proposal là một phần hồ sơ đăng ký; không thấy hạn riêng muộn hơn trong nguồn này |
| Vòng loại | “21/12/2026”; BGK chấm ý tưởng sơ bộ, chọn tối đa 10 đội | Ngày chấm dự kiến là 21/12 |
| Công bố danh sách | “22/12/2026” | Nguồn ghi 22/12, không phải khoảng 22–23/12 |

Điều 8 đặt lịch dưới tiêu đề “Thời gian (dự kiến)” và cho phép BTC điều chỉnh, thông báo trước tối thiểu 01 ngày trừ bất khả kháng. Vì vậy cần kiểm tra thông báo mới nhất trên fanpage trước lúc nộp. Chưa kiểm tra cập nhật trực tuyến trong lần đối chiếu này. Điều 7.1 chỉ tiếp nhận qua kênh đăng ký trên fanpage, không phải gửi bất kỳ kênh nào.

Câu dùng để trao đổi trong nhóm:

> Theo Điều 7.2 và Điều 8 của Thể lệ, nhóm nộp hồ sơ đăng ký kèm proposal chậm nhất 23:59 ngày 20/12/2026 (giờ Việt Nam). Lịch dự kiến: chấm vòng loại 21/12 và công bố danh sách 22/12. Nếu nói 23/12 thì cần thông báo điều chỉnh riêng của BTC.

## 2. Proposal phải chứng minh điều gì?

Nguồn: **01 - Hồ sơ đăng ký IT Hackathon.doc**, mẫu “THUYẾT MINH ĐỀ TÀI THAM GIA VÒNG LOẠI IT HACKATHON 2026”. Phần văn bản được đọc từ tệp Word nhị phân để đối chiếu tiêu đề/yêu cầu, không phải bản chuyển đổi giữ nguyên bố cục.

| Mục mẫu | Cần trình bày | Bằng chứng của nhóm |
|---|---|---|
| A | Tên nhóm/đề tài, trưởng nhóm, thành viên | Nhóm tự điền; không đưa thông tin cá nhân lên repo công khai |
| B1 | Tổng quan, kết quả liên quan, vấn đề còn tồn tại | `S1.md` B1; `../REFERENCES.md` |
| B2 | Ý tưởng, tính cấp thiết, tính mới | Kết hợp NFP-BLF + GLS, khe cắt 1 mm, đủ bộ; không nhận là người phát minh các thuật toán nền |
| B3 | “Kết quả nghiên cứu sơ khởi (nếu có)” | Số liệu lịch sử 1000 file và giới hạn truy nguyên; A/B compression hiện có |
| B4 | Chỉ liệt kê tài liệu đã trích dẫn | `S1.md` B4; kiểm tra lại nguồn trước nộp |
| B5.1 | Mục tiêu đo được | WA, tính hợp lệ, thời gian < 120 s/test; không cam kết tối ưu toàn cục |
| B5.2 | Nội dung, mục tiêu từng nội dung, phương pháp và lý do chọn | Mô hình hình học, portfolio, GLS, validator và thí nghiệm đối chứng |
| B6 | Sản phẩm đăng ký | Bộ giải, checker/bench/viz, báo cáo và kho mã |

Mẫu cho phép ghi kết quả đã làm trước khi nộp, nhưng không có nghĩa chỉ cần ý tưởng hoặc không cần sản phẩm: phần đầu mẫu nói BGK chọn theo chất lượng sản phẩm vòng loại. Cần đối chiếu thêm đề thi vòng loại và hướng dẫn của biểu mẫu nộp thực tế để chốt toàn bộ thành phần nộp. README/slide/video tại Điều 12 thuộc hồ sơ chung kết, không tự động áp thành yêu cầu proposal.

## 3. Luận điểm kỹ thuật có thể bảo vệ

- **Bài toán:** tối đa số bộ hoàn chỉnh, tương đương giảm WA = L×W − n×A_bộ trên mỗi test. Không tối ưu riêng từng mảnh rồi để thiếu bộ.
- **Cách làm đã có:** chuẩn hoá hình; offset với biên an toàn; portfolio 16 biến thể NFP-BLF; thử N+1 từ strip lưu sẵn hoặc nối bộ khi thiếu strip; co dải và GLS; chỉ công bố ứng viên vượt validator trên hình gốc.
- **Lập luận hình học:** nếu hình tìm kiếm chứa phép offset chính xác bán kính d và hai hình tìm kiếm không chồng nội thất, khoảng cách giữa hai hình gốc ít nhất 2d. Với d = 0,501 mm, mô hình có biên lý tưởng 1,002 mm. Đây là lập luận có điều kiện: phải kiểm chứng tính bao ngoài, xử lý số học, offset/rút gọn và validator; không phải chứng minh không thể có lỗi triển khai.
- **Hiệu quả đã báo cáo:** trên 1000 file, phase 2 thêm tổng 503 bộ, 468 file tăng và không file giảm; nguồn là `../results.md`, ngân sách cũ 60 s. Chưa truy nguyên được commit build cũ, không gán cho bản 100 s hiện tại.
- **Điểm khác biệt:** tích hợp cho luật khe cắt/đủ bộ/thời gian; tách lớp tìm kiếm nhanh và kiểm tra chặt. Đây là đóng góp triển khai theo bài thi, không phải tuyên bố mới trên thế giới.
- **Thí nghiệm âm:** compression đã có code nhưng chưa chứng minh tăng điểm; giữ tắt. Phân biệt “đã triển khai” với “đã chứng minh hiệu quả”.

## 4. Làm proposal đồng thời hoàn thiện code

1. Bất kỳ mô tả “đã làm” nào phải có đường dẫn code hoặc log/test tương ứng. Ý tưởng chưa thử ghi là dự kiến.
2. Trước 18/12 (mốc nội bộ đề xuất): sửa độ chính xác của tài liệu, kiểm thử hình học/validator, lưu cấu hình và dấu vết benchmark. Không mở thí nghiệm dài nếu không còn thời gian review.
3. Cải tiến tìm kiếm chỉ bật mặc định sau khi có đối chứng cùng build/ngân sách, baseline chạy lặp và tập đánh giá không dùng để chọn tham số. Không hứa cải thiện chỉ vì có thêm tham số.
4. Ngày 19/12: chốt số liệu, kiểm tra build và demo, điền phần A/phân công, chuyển nội dung sang mẫu Word BTC, xoá chỉ dẫn màu đỏ/tô vàng, kiểm tra chữ ký và cách nộp.
5. Ngày 20/12: nộp trước hạn, lưu xác nhận. Các thay đổi sau thời điểm chốt không được trình bày như bằng chứng của bản đã nộp.

Đã thêm `scripts/proposal-evidence.ps1`: đọc `results.csv` + `meta.json`, từ chối tập file khác nhau/ID trùng/số không hữu hạn, tổng hợp WA, số bộ, hợp lệ/timeout, so sánh theo WA và lưu SHA-256 của đầu vào. Không chạy lại solver/checker và không suy ra ý nghĩa thống kê. Đầu ra hiện tại: `evidence.md`.

## 5. Tuân thủ và phần còn thiếu

- Điều 9.1–9.2: chung kết kế thừa vòng loại và phát triển thêm, khởi tạo repo mới sau công bố đề; mã tự viết từ trước chỉ dùng khi công khai trước khai mạc và khai báo, không tính điểm sáng tạo/kỹ thuật cho phần có sẵn. Không mô tả mã viết bây giờ là mã viết trong 24+ giờ chung kết.
- Điều 10: khai báo AI và tài nguyên bên thứ ba trung thực; đội phải hiểu, kiểm tra và giải thích được nội dung/mã do AI hỗ trợ.
- Chưa hoàn tất: phần A/phân công; kiểm tra thông báo BTC mới; xác nhận toàn bộ yêu cầu nộp theo đề vòng loại; chạy lại build/test trên môi trường nộp; truy nguyên hoặc thay mới số liệu 1000 file; kiểm tra nguồn học thuật và các khẳng định hình học trước khi gọi là chứng minh chính thức.
### Tái tạo bảng dẫn chứng

Chạy từ gốc repo trong PowerShell (môi trường cho phép chạy script):

```powershell
& ./scripts/proposal-evidence.ps1 -RunDirs @('runs/20261213-151723_c0a','runs/20261213-152958_c0b','runs/20261213-154234_c1') -OutputPath docs/proposal/evidence.md
```
