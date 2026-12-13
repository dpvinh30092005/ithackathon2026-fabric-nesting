# Mở gì khi thuyết trình?

## Mở trước: cải tiến có số liệu về tốc độ

Nhấp đúp **`orbit.html`** trong thư mục này. Nói: “Vinh lưu vùng cấm cho từng cặp góc. Tôi gom các cặp cùng xoay 90° khi hai hình khớp trên lưới, rồi xoay ngược miền đã tính. Trong 40 file thử, tổng thời gian dựng ban đầu giảm 18,56%, số bộ giữ nguyên ở từng file.” Mở hai sơ đồ file 157, nhấn Checker và Log. Mở bảng 40 file để chỉ cả ba ca chậm. Không nói toàn solver nhanh hơn 18,56% hay điểm thi tăng tương ứng. Xem đối chứng về số bộ bên dưới hình. Trang `index.html` ghi thử nghiệm GLS trước đó.

## Mở nhanh — không cần chạy lại benchmark

Từ gốc repo `ithackathon2026-fabric-nesting`, mở **`docs/presentation/index.html`** bằng trình duyệt. Có thể nhấp đúp trong File Explorer; không cần Python/server/mạng để xem trang và bốn hình đã lưu.

Nếu dùng VS Code/Orca, mở file rồi chọn mở bằng trình duyệt. Nếu trình duyệt tải CSV thay vì hiển thị, mở file đó trong Excel hoặc VS Code.

**Lưu ý chia sẻ:** giữ nguyên cây repo khi gửi trang này cho đồng đội, vì link chứng cứ trỏ tương đối sang `research/contact_evidence/`, `solver/` và `docs/`. Nếu chỉ copy mỗi `index.html`, các link/hình sẽ hỏng. Không gửi `build/pydeps`, dataset đầy đủ hoặc thông tin cá nhân trong hồ sơ. Trang có sẵn hai input minh hoạ để demo không cần dataset đầy đủ.

## Kịch bản 5 phút

### 0:00–0:40 — Bài toán và nền kế thừa

“Tối đa số bộ rập hoàn chỉnh trên tấm 6000 × 1500 mm, không lật, khe cắt ít nhất 1 mm, tối đa 120 giây mỗi test. Chúng tôi kế thừa bộ giải NFP–BLF và GLS của repo nền; không nhận đó là thuật toán mới của nhánh này.”

Mở mục **Khác gì?**. Không nói “tôi viết lại toàn bộ” hoặc “tôi phát minh GLS”.

### 0:40–1:40 — Thay đổi thuật toán thật

“Bản nền tạo nước đi từ lấy mẫu ngẫu nhiên và dò theo trục. Tôi bổ sung các hướng dịch chuyển được tính trực tiếp từ các mảnh đang va chạm. Hướng thứ nhất dùng pháp tuyến cạnh; hướng thứ hai lấy gradient proxy chồng lấn của các hình tròn nội tiếp. Vị trí đề xuất vẫn phải qua hàm đánh giá đầy đủ và validator cũ.”

Nếu hỏi code: mở `solver/src/opt/state.cpp`, tìm `forceCandidates`; mở `solver/src/opt/gls.cpp`, tìm `contactMoves == 2`. Đó là cơ chế sinh nước đi mới, không phải chỉ tăng `--time`.

### 1:40–3:00 — Bảng kết quả và phương pháp

Mở **Số liệu tổng**. “Tổng cộng 352 lần chạy. Chúng tôi cố định danh sách file/seed, dùng cùng binary trong mỗi A/B, hai tiến trình × hai luồng, tắt compression để tách hiệu ứng. Mỗi output được kiểm tra bằng checker Python độc lập.”

“Pháp tuyến thua nên không chọn. Gradient hơn nhẹ ở 20 giây trên 40 file giữ riêng: +1 bộ, WA giảm 0,53%, nhưng seed trái dấu và khoảng bất định chứa 0. Khi đo 100 giây trên 12 file chọn bằng hash, nó mất 1 bộ và WA tăng 0,45%. Vì vậy chưa chứng minh tốt hơn ổn định và giữ tắt mặc định.”

Không cộng các số bộ trong từng cấu hình thành một kết quả trên một tấm. Không gọi 80 file-seed là 80 file độc lập: chỉ có 40 file, mỗi file hai seed.

### 3:00–4:00 — Cho xem layout và chứng cứ

Mở **Layout thắng và thua**: một ca có thêm bộ ở 20 s (`set_000750`, seed 29) và một ca mất bộ ở 100 s (`set_000376`, seed 29). Cả hai bên mỗi ca đều hợp lệ. Những ví dụ này được chọn để giải thích, không đại diện cho mẫu.

Nhấp **Checker JSON** để thấy `valid`, `n`, `WA`; **Log** để thấy phase 1/2; **Output JSON** để thấy toạ độ thật. Sau đó quay bảng, nhấp CSV của holdout để chứng minh có toàn bộ file, không chỉ hình đẹp.

### 4:00–5:00 — Kết luận và demo

“Đã thử một thay đổi thuật toán có cơ sở hình học và thực nghiệm kiểm soát. Nhưng kết quả chưa vượt nền ổn định. Đóng góp hiện xác nhận được là triển khai, kiểm thử và đánh giá; không phải tăng điểm đã chứng minh. Hướng tiếp theo cần cơ chế mới và phép xác nhận mới, không chọn riêng các file thắng.”

Có thể mở app Vinh để demo pipeline, nhưng nói rõ đây là một lần chạy minh hoạ mới, không thay cho số liệu benchmark.

## Chứng cứ nào, ở đâu?

| Cần chứng minh | Mở file/mục |
|---|---|
| Mã khác bản nền ở đâu | `solver/src/opt/state.cpp`: `contactCandidates`, `forceCandidates`; `solver/src/opt/gls.cpp`: `searchPosition` |
| Công thức/lý do chọn | `docs/contact-results.md` |
| Mẫu được cố định thế nào | `research/contact_plan.json`, `contact_plan_100.json`; `contact_protocol.md` |
| Kết quả từng lượt | `research/contact_evidence/<experiment>/results.csv` |
| Compiler/binary/threads/seed/ngân sách | `meta.json` cùng thư mục; compiler MSVC ghi trong báo cáo |
| Chênh theo seed và khoảng bootstrap | `summary.json` cùng thư mục |
| Mã lúc đo | `source.patch` cùng thư mục; một số run có cả hash từng file trong meta |
| Layout và log đầy đủ | `runs/contact_force_holdout/seed17_contact0/`...; `runs/contact_force_100/`... (gitignored, chỉ có ở máy hiện tại) |
| Hai ví dụ di chuyển được sang máy khác | `docs/presentation/assets/`: input, hai output/case, checker JSON, log, SVG |
| Hash gói dẫn chứng | `docs/presentation/manifest.json` |
| Kết quả kiểm thử | `docs/proposal/verification.md`; log C++ `runs/contact_final_cpp_tests.log` |
| Nội dung proposal | `docs/proposal/S1.md` B3.4; thời hạn và căn cứ: `submission-basis.md` |

`source.patch` là diff so với HEAD nền có cả các thay đổi khác trong working tree; không phải chỉ diff tính năng gradient. Hash nhận diện byte, không tự chứng minh đúng hoặc tái lập tuyệt đối. V1 có chứng cứ provenance hạn chế hơn; xem báo cáo.

## App Vinh trong ảnh — mở như thế nào?

### Môi trường Python đã cài dependency

Từ **gốc repo con**, không phải thư mục cha `it-hackathon`:

```powershell
python tools/ui/server.py --open
```

Sau đó vào **http://127.0.0.1:8765** (tương đương `http://localhost:8765`). Giữ terminal chạy; `Ctrl+C` để dừng. Không bind `0.0.0.0` nếu không cần chia sẻ LAN vì app không có đăng nhập.

### Riêng máy Alex hiện tại (Python chưa có trên PATH)

```powershell
$env:PYTHONPATH = (Join-Path $PWD 'build/pydeps')
& "$env:APPDATA\uv\python\cpython-3.11.18-windows-x86_64-none\python.exe" tools/ui/server.py --solver build/nest.exe
```

Tự mở http://127.0.0.1:8765. Nếu cổng đã dùng, chọn `--port 8766` rồi mở đúng cổng đó. Không chạy hai benchmark song song với demo nếu cần so thời gian.

### Thao tác demo

1. Upload một input trong `docs/presentation/assets/*-input.json` hoặc `data/raw/train/`.
2. Chọn 15–20 giây, jobs 1, threads 2 để xem nhanh; Start.
3. Theo dõi phase 1/2, số bộ và checker; bấm một dòng để xem layout/input/output.
4. Lịch sử UI lưu ở `runs/ui/`; A/B nghiên cứu lưu dưới `runs/contact_*`, **không tự hiện trong Previous Runs**.

**Quan trọng:** app hiện chỉ truyền `--time` và `--threads`, chưa có tuỳ chọn `--param contactMoves=2`. Chạy app mặc định là demo solver nền. Không giới thiệu nó là gradient đang bật. Dùng layout lịch sử ở trang chứng cứ để trình bày bản gradient; muốn chạy mới trực tiếp bằng CLI:

```powershell
build/nest.exe data/raw/train/set_000750.json out-gradient.json --time 20 --threads 2 --seed 29 --param compress=0 --param contactMoves=2
build/nest.exe --validate data/raw/train/set_000750.json out-gradient.json
python tools/checker.py data/raw/train/set_000750.json out-gradient.json
```

Run đa luồng giới hạn thời gian có thể khác layout/số bộ lịch sử; đây không phải lỗi nếu vẫn hợp lệ. Không hứa demo sẽ tái hiện đúng một file thắng.

## Tạo lại trang chứng cứ

```powershell
python tools/presentation.py
```

Máy này cần đặt `PYTHONPATH=build/pydeps` và dùng đường dẫn Python như trên. Lệnh kiểm tra hash các CSV, sao chép bốn layout lịch sử, gọi checker lại, tạo SVG và `manifest.json`; **không chạy solver**, không tạo benchmark mới. Cần giữ các `runs/contact_*` gốc và hai input nguồn để tái tạo. Không sửa số liệu HTML bằng tay.
## Kiểm tra gói trình bày

Đã kiểm tra lại 4/4 layout bằng checker Python khi tạo trang; 3 test về link cục bộ, SHA-256 manifest, SVG và báo cáo checker đều đạt. Chưa xác nhận bố cục bằng ảnh chụp trình duyệt: công cụ điều khiển trình duyệt báo host không khả dụng trong phiên này. Nên mở `index.html` trên màn hình dùng thuyết trình để kiểm tra kích thước chữ/hình trước buổi nói.
