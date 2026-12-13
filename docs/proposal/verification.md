# Kiểm chứng proposal và đối chiếu với phiên bản nền

Ngày kiểm tra: 13/12/2026. Mốc nền: commit `434f6bc`, phiên bản main đã pull trước khi tạo nhánh `improve/phase2-compression`. “Bản Vinh” ở đây chỉ phiên bản mã nền này, không phải kết luận về quyền tác giả từng dòng hoặc toàn bộ công việc của một cá nhân.

## 1. Khác gì so với mốc nền?

| Hạng mục | Có ở mốc nền 434f6bc | Phần bổ sung trên nhánh | Kết luận được phép |
|---|---|---|---|
| NFP–BLF portfolio 16 biến thể | Có | Không đổi lõi trong đợt này | Kế thừa, không phải thuật toán mới riêng |
| Co strip + GLS, chia sẻ đa luồng | Có | Thêm hook compression | Không gọi toàn bộ phase 2 là đóng góp mới |
| Validator, offset/rút gọn an toàn, xuất hình gốc | Có | Bổ sung script kiểm chứng hợp đồng | Kiểm tra thực thi mới, không phải validator mới |
| Mặc định `--time 100` | Có | Không thay đổi | Không tính là cải tiến riêng |
| Compression giảm bước co, no-disrupt, lựa chọn xoay | Chưa có phần này | `solver/src/opt/explore.*`, `state.*`, test | Có thay đổi thuật toán thử nghiệm; chưa chứng minh tăng điểm |
| Đo lặp và truy nguyên A/B | Đã có bench và nghiên cứu dao động | Hai baseline + một candidate, tổng hợp CSV/meta có SHA-256 | Bổ sung bằng chứng, không nhận là người đầu tiên biết về nhiễu |
| Bộ kiểm chứng đầu ra gọi CLI | Đã có unit test C++ và Python validator tests | `scripts/proposal-contract.ps1`, ca cố định + solve nhỏ, lưu hash/revision/dirty | Bổ sung lệnh kiểm tra ít phụ thuộc, không thay thế checker độc lập |
| Proposal | Có bản nháp S1 | Viết hoàn chỉnh B1–B6, sửa mô tả/nguồn/số liệu và phân biệt phần kế thừa | Đóng góp tài liệu, không quy thành tăng chất lượng nesting |

**Kết luận:** cấu hình mặc định vẫn cùng họ thuật toán và hành vi tìm kiếm nền. Chưa có bằng chứng bản nhánh tốt hơn bản nền về WA/số bộ. Điểm bổ sung bảo vệ được là compression đã được kiểm nghiệm nhưng giữ tắt, cùng gói kiểm chứng và thuyết minh truy nguyên. Nếu cần một thuật toán thực sự khác và tăng điểm, phải làm thêm rồi đánh giá; không thể tạo khác biệt bằng cách đổi tên.

## 2. Kiểm tra mới đã chạy

- Build lại solver từ working tree hiện tại bằng `build/build_msvc.bat`: `BUILD_OK`.
- Build riêng test executable từ cùng nguồn MSVC: `BUILD_OK`.
- Chạy `build/nest_tests.exe` hai lần trong đợt này: **51.936 checks passed, 0 failed**. Log lưu `runs/proposal-cpp-tests-20261213.log`.
- Test có sẵn bao gồm lấy mẫu offset/rút gọn, hình học va chạm, validator, NFP, BLF và phase 2. Dòng `VALIDATOR BUG` trong bộ test là log của các ca cố tình vi phạm để kiểm tra repair; không phải test thất bại.
- Bộ CLI contract: **7/7 đạt**, dùng binary vừa build. Các ca được lưu dưới `runs/proposal-contract-final-20261213/`.

| Ca | Mong đợi | Kết quả |
|---|---|---|
| Hai hình chữ nhật khe 1,001 mm | Hợp lệ, một bộ | Đạt |
| Khe 0,999 mm | Không hợp lệ | Đạt |
| Hai mảnh chồng lấn | Không hợp lệ | Đạt |
| Bộ thiếu một mảnh | Không hợp lệ | Đạt |
| Biến dạng không phải xoay–dời | Không hợp lệ | Đạt |
| Mảnh vượt biên tấm | Không hợp lệ | Đạt |
| Solve thật: `--time 2 --threads 1 --seed 7` | Ít nhất một bộ, validator nhận đầu ra | Đạt |

Đây là kiểm thử hữu hạn bằng validator C++, **không phải** chứng minh hình thức, so sánh độc lập với checker Python, test tập ẩn hay đo 1000 file mới. Không chạy lại pytest trong lượt này vì chưa có runtime Python dùng được trên PATH; không dùng shim để tuyên bố test Python xanh. MSVC build không xác nhận gói MinGW nộp bài.

## 3. Bản chạy và hash
- Solver SHA-256: `1d612023f44e53a4e63b114ffa8d419d39940e6c8dd5ac4109c9715c3a8490a3`
- Script SHA-256: `c5f7645fab382b63654a3b2580915d405ff39617bd4f767d9810d319344369a6`
- Input SHA-256: `e04a5b86a9b3daec2a39b44c431bd80b011715e8d657c8b9f32dc5eecfd591c8`
- Source revision: `434f6bc5833145448ac225f3c35411438c35858e`; working tree dirty: `True`.
- Thời điểm UTC ghi nhận: 2026-12-13T09:38:23.3841684Z.

`summary.json` được giữ kèm trong `docs/proposal/contract-results.json`; dữ liệu fixture và log chi tiết còn tại `runs/`. Hash chỉ xác định byte của bản đã chạy, không tự chứng minh bản build từ source nào. Working tree chưa commit, do đó revision HEAD không đủ để tái lập mọi thay đổi; cần lưu/commit diff trước khi công bố kết quả tái lập đầy đủ.

## 4. Lệnh kiểm chứng

Từ gốc repo, sau khi build solver và trong môi trường cho phép chạy script PowerShell:

```powershell
& ./scripts/proposal-contract.ps1 -Solver ./build/nest.exe -OutputDir ./runs/proposal-contract-new
```

Thư mục đầu ra phải chưa tồn tại để không ghi đè bằng chứng cũ. Nếu kiểm tra sai, script trả lỗi và giữ báo cáo. Script xác nhận mã thoát lẫn kết quả JSON, không coi chương trình “có chạy” là kiểm tra đạt.

## 5. Chốt hồ sơ

`S1.md` là nội dung kỹ thuật hoàn chỉnh theo B1–B6, chưa phải tệp Word đã điền/ký. Tên nhóm, thông tin cá nhân và phân công có tên người cần nhóm cung cấp. Không đặt câu hỏi còn thiếu giữa phần thuyết minh khoa học để thay cho việc tự nghiên cứu, nhưng không giả mạo danh tính, chữ ký hoặc kết quả thử nghiệm chưa chạy.

## Research extension after the proposal draft

Geometry-guided move neighborhoods are being developed after the checks above. The earlier binary hash identifies the earlier build only, not these later algorithms. Development/holdout protocol and fresh outcomes belong to `research/contact_protocol.md` and `docs/contact-results.md` when completed. Do not attach the earlier 7-case binary hash to the new build.

### Completed algorithm study

The new force-proposal neighborhood is implemented and benchmarked: 352 timed executions including both projection revisions, 40-file held-out force validation, and 100-second confirmation. All outputs passed independent Python checker. Final tests: **51,996 C++ checks**, **110 Python tests**, zero failures. The force method gained marginally at 20 s but lost one set at 100 s, so superiority is **not established**; default stays off. These newer test counts supersede the earlier draft's checks, not its earlier binary hash. Full evidence: `docs/contact-results.md`.
