# Mẫu S1 – Thuyết minh đề tài tham gia Vòng loại IT Hackathon 2026

<!-- Bản thuyết minh chính thức, thay cho docs/proposal/S1.md (bản nháp 10/12/2026).
     Quy ước: mọi số liệu có chú thích ẩn "src:" ghi tệp nguồn. Các chỗ [...] do nhóm tự điền.
     Khi chuyển sang Word: giữ nguyên thứ tự mục; các chú thích ẩn không hiển thị. -->

## A. Thông tin chung

### A1. Tên nhóm

`[...]`

### A2. Tên đề tài

- **Tiếng Việt:** Giác sơ đồ cắt vải có bảo đảm khe cắt: tối đa số bộ hoàn chỉnh trên khổ vải cố
  định bằng xếp dựng NFP và tìm kiếm cục bộ có hướng dẫn
- **Tiếng Anh:** Gap-guaranteed garment marker making: maximising complete sets on a fixed fabric
  sheet with no-fit-polygon construction and guided local search

### A3. Nhóm trưởng

Họ và tên: `[...]` · Trường/Đơn vị: `[...]` · Email: `[...]` · Điện thoại: `[...]`

### A5. Thành viên

| STT | Họ và tên | Trường/Đơn vị | Vai trò trong nhóm |
|---|---|---|---|
| 1 | `[...]` | `[...]` | `[...]` |
| 2 | `[...]` | `[...]` | `[...]` |
| 3 | `[...]` | `[...]` | `[...]` |

---

## B. Mô tả đề tài

### B1. Tổng quan tình hình nghiên cứu trong, ngoài nước

**Bài toán.** Giác sơ đồ là công đoạn bố trí các mảnh rập trên tấm vải trước khi cắt. Đề vòng loại [1]
cho tấm L × W = 6000 × 1500 mm; một *bộ* gồm nhiều loại mảnh dạng đa giác (có thể lõm) hoặc hình tròn.
Mảnh được xoay góc bất kỳ, không được lật, và hai mảnh bất kỳ phải cách nhau ít nhất 1 mm (*khe cắt*).
Gọi n là số bộ hoàn chỉnh và A_bộ là diện tích một bộ; điểm mỗi file là diện tích vải thừa
WA = L·W − n·A_bộ, nên mục tiêu là tối đa n. Một cặp mảnh vi phạm khe cắt làm lời giải bị tính 0 bộ.

Đây là bài toán xếp hình bất quy tắc (*nesting*), thuộc lớp NP-khó [2]. Trên 1000 file huấn luyện, mỗi
bộ có 9–40 mảnh, mỗi mảnh 4–96 đỉnh và mỗi tấm 180–1428 mảnh
<!-- src: docs/ALGO.md §1 -->; ở quy mô này chỉ có thể giải gần đúng (Hình 1).

![Hình 1. Bài toán trên một file huấn luyện. (a) Tám loại mảnh của một bộ, vẽ đúng tỉ lệ; nét đứt là bao lồi, cho thấy 6/8 loại là mảnh lõm. (b) Mảnh được xoay tự do, không lật; mỗi biến thể của bộ giải dùng một tập góc hữu hạn. (c) Lời giải của bộ giải trên tấm 6000 × 1500 mm: 19 bộ hoàn chỉnh (361 mảnh), tỉ lệ tận dụng vải 79,3 %.](img/vi/fig01_problem.png)
<!-- src: docs/proposal/figures.md (fig01): set_000892, 8 loại, 19 mảnh/bộ, 6/8 loại lõm, n = 19, tận dụng 79,28 % -->

**Tình hình nghiên cứu ngoài nước.** Nghiên cứu về nesting đi theo bốn hướng (Bảng 1). Hướng hình học va
chạm dựa trên *đa giác cấm* (*no-fit polygon*, NFP), tập các vị trí tương đối tại đó hai mảnh chồng
nhau; cách dựng NFP bền vững cho đa giác lõm đã được giải quyết [2], [3]. Hướng xếp dựng, tiêu biểu là
*bottom-left-fill* (BLF), đặt lần lượt từng mảnh vào chỗ trống thấp và trái nhất [4]; phương pháp này
nhanh nhưng tham lam, mảnh đã đặt không được xem lại. Hướng tìm kiếm cục bộ cho phép chồng lấn tạm thời
rồi giảm dần tổng chồng lấn [5], [6], thường bằng *tìm kiếm cục bộ có hướng dẫn* (*guided local search*,
GLS) [7], tức tăng dần trọng số phạt của các cặp mảnh chồng lấn kéo dài để thoát cực tiểu địa phương;
các kết quả tốt nhất hiện nay thuộc hướng này, gồm bộ giải mã nguồn mở sparrow và thư viện va chạm
jagua-rs [8], [9]. Hướng học máy và học tăng cường đã có tiến bộ nhưng chưa thay thế được tìm kiếm
[10], [11] (mục B2.3).

*Bảng 1. So sánh công trình liên quan (—: công bố không nêu hoặc nhóm chưa kiểm chứng).*

| Hướng tiếp cận | Khe cắt: xử lý? bảo đảm? | Mục tiêu | Quy mô / thời gian công bố | Nguồn |
|---|---|---|---|---|
| sparrow + jagua-rs (GLS, mã mở) | Có tham số khoảng cách (từ 2025): phình bằng cung bo tròn xấp xỉ, bước 0,1 rad, toạ độ số thực 32 bit; không công bố bảo đảm; thí nghiệm trong bài báo không dùng khe | Tối thiểu chiều dài dải | 12–161 mảnh; 20 phút × 3 luồng | [8], [9], [12] |
| SVGnest / Deepnest (NFP + di truyền, mã mở) | Có: phình bo tròn, sai lệch cung mặc định 0,3 đơn vị; không công bố bảo đảm | Xếp mảnh vào tấm | — | [13], [14] |
| GFPack++ (học sâu, ICCV 2025) | Không xét khe; còn chồng lấn (96,3 % lời giải khả thi trên một bộ) | Tỉ lệ tận dụng | ≤ 200 đa giác | [10] |
| Học tăng cường (2026) | — | So với sparrow; tôn tấm | 4–8 đa giác [11]; tôn tấm [15] | [11], [15] |
| CAD thương mại (Lectra, Gerber, Optitex) | — (phần mềm đóng mã) | Ở Việt Nam: cố định tỉ lệ cỡ, tối thiểu chiều dài sơ đồ | — | [16]–[18] |
| **Đề tài này** | **Có: hình va chạm được chứng minh chứa offset chính xác, kèm validator độc lập trên hình gốc** | **Tối đa số bộ hoàn chỉnh trên tấm cố định** | **180–1428 mảnh; ≤ 100 s** | B2, B3 |

<!-- src: docs/proposal/research_notes.md L1 (20 phút, 3 luồng, không dùng khe), L2 (12–99; GARDEYN 47–161), L4 (Round(0.1), f32), L5, L6 (jtRound, 0,3), L7 (96,3 %, ≤ 200), L8 (4–8), L9, F8, F12, F13; docs/ALGO.md §1 -->

**Tình hình nghiên cứu trong nước.** Doanh nghiệp may thường dùng Gerber AccuMark, Lectra Diamino và
Optitex, còn khâu lập kế hoạch cắt phần lớn vẫn làm thủ công [16]. Công ty CP May Sông Hồng dùng dịch vụ
giác sơ đồ tự động của Lectra, xử lý 360 sơ đồ mỗi ngày [17]. Một khảo sát giác sơ đồ áo sơ mi bằng
Lectra cho hiệu suất 85,15 % với vải trơn nhưng chỉ 70,13–79,04 % với vải kẻ và caro [18]. Các nghiên
cứu trong nước liên quan gồm máy cắt vải dùng Deepnest [14], phần mềm ghép sơ đồ [16] và xếp hình khi
dập kim loại [19]; trong phạm vi khảo sát, chưa có công trình nào dùng NFP hoặc tìm kiếm cục bộ cho sơ
đồ may.

**Vấn đề còn tồn tại.** Đối chiếu tổng quan với đề thi cho thấy năm vấn đề:

- *V1. Khe cắt chưa được bảo đảm chặt chẽ.* Công cụ mã nguồn mở dùng phép phình xấp xỉ [9], [13], thí
  nghiệm công bố của sparrow không dùng khe [8], trong khi đề chấm với dung sai 10⁻⁶ mm và một vi phạm
  là 0 điểm [1].
- *V2. Mục tiêu khác.* Đề tối đa *số bộ hoàn chỉnh*, còn các bộ chuẩn và ngành may tối thiểu chiều dài
  [8], [18]; nhóm chưa thấy công trình nesting bất quy tắc nào tối đa số bộ hoàn chỉnh.
- *V3. Quy mô và thời gian.* Bộ chuẩn có 12–161 mảnh, chạy 20 phút [8], [12]; đề có tới 1428 mảnh và
  2 phút cho mỗi bộ test [1].
- *V4. Tổng quát hoá.* Bộ test chấm khác dữ liệu mẫu (hình tròn, tới 256 đỉnh, 30 loại), và thể lệ cấm
  tinh chỉnh theo từng file [1].
- *V5. Thiếu công cụ mã nguồn mở kiểm chứng được tại Việt Nam* [14], [16], [17].

### B2. Ý tưởng khoa học, tính cấp thiết và tính mới

#### B2.1 Ý tưởng cốt lõi

Ý tưởng trung tâm của đề tài là tách điều kiện hợp lệ khỏi bài toán bố trí: mỗi mảnh được thay bằng một
*hình va chạm* sao cho khi các hình va chạm không giao nhau thì mọi khe cắt lớn hơn 1 mm (Mệnh đề 1), nên
thuật toán bố trí không cần xét khe cắt. Bộ giải gồm hai giai đoạn, xếp dựng song song rồi thêm từng bộ
bằng co dải về 6000 mm, và mọi lời giải được kiểm tra lại trên hình gốc trước khi ghi (Hình 2).

![Hình 2. Kiến trúc bộ giải. Tiền xử lý hình học bảo đảm khe cắt; giai đoạn 1 xếp dựng bằng 16 biến thể NFP-BLF chạy song song; giai đoạn 2 thêm từng bộ bằng co dải và GLS đa luồng. Mọi lời giải phải qua validator (khe ≥ 1,0001 mm trên hình gốc) trước khi được ghi.](img/vi/fig03_architecture.png)
<!-- src: docs/proposal/figures.md (fig03); solver/src/place/portfolio.hpp (16 biến thể); solver/src/validate/validate.hpp (kGapReq = 1.0001) -->

*Bảng 2. Vấn đề và cách giải quyết.*

| Vấn đề | Cách giải quyết (cơ chế ở B2.2) |
|---|---|
| V1 | Hình va chạm chứa offset chính xác + validator độc lập (1, 4) |
| V2 | Quy về dãy câu hỏi "N bộ có vừa không?", dùng lại kỹ thuật co dải (2) |
| V3 | Rút gọn hình có bảo đảm; chỉ đánh giá mảnh lân cận; danh mục chạy song song (1, 3) |
| V4 | Chỉ dùng luật chung; kiểm tra trên dữ liệu tổng hợp và bộ chuẩn quốc tế (3, B3) |
| V5 | Mã nguồn công khai, số liệu tái lập được (B6) |

#### B2.2 Các cơ chế chính và cơ sở lý thuyết

**Cơ chế 1. Bảo đảm khe cắt bằng hình va chạm.** Ký hiệu D(δ) là hình tròn bán kính δ tâm tại gốc toạ
độ và ⊕ là tổng Minkowski; *offset* A ⊕ D(δ) của mảnh A là tập các điểm cách A không quá δ. Bộ giải
thay mỗi mảnh A bằng một đa giác C(A), gọi là *hình va chạm*.

**Mệnh đề 1.** Nếu C(A) ⊇ A ⊕ D(0,501), C(B) ⊇ B ⊕ D(0,501) và C(A) ∩ C(B) = ∅ thì
dist(A, B) > 1,002 mm.

*Chứng minh.* Giả sử d = dist(A, B) ≤ 1,002 mm. Vì A, B đóng và bị chặn nên có a ∈ A, b ∈ B với
khoảng cách |a − b| = d. Trung điểm m của ab cách a và b một khoảng d/2 ≤ 0,501 mm, nên
m ∈ C(A) ∩ C(B), mâu thuẫn. ∎

**Mệnh đề 2.** Hình va chạm do bộ giải dựng thoả mãn C(A) ⊇ A ⊕ D(0,501).

*Chứng minh.* Đặt δ = 0,501 mm; C(A) được dựng bằng phép phình miter rồi rút gọn số đỉnh. Ở góc lồi,
biên offset chính xác là cung tròn bán kính δ quanh đỉnh; góc miter là giao của hai nửa mặt phẳng có bờ
tiếp xúc với cung nên chứa trọn hình tròn đó (xấp xỉ ngoại tiếp). Góc quá nhọn được cắt bằng một đường
cũng tiếp xúc với cung, nên vẫn chứa. Mỗi bước rút gọn thay đa giác S bằng S ∪ T, với T là tam giác nằm
ngoài S, nên S' ⊇ S; theo quy nạp, đa giác cuối vẫn chứa offset. ∎

Xấp xỉ cung bằng dây nội tiếp (đầu mút nằm trên cung) không có tính chất này: trung điểm dây chắn góc φ
chỉ cách đỉnh δ·cos(φ/2) < δ, nên khe có thể hụt tới δ(1 − cos(φ/2)). Phép rút gọn thêm tối đa 0,25 %
diện tích. Sai số làm tròn của thư viện hình học (lưới 0,0001 mm, ước tính cỡ 0,0003 mm) nhỏ hơn vài
lần phần đệm 0,001 mm của mỗi mảnh. Độc lập với hai mệnh đề, validator tính lại toạ độ đầu ra từ đỉnh
gốc (số thực 64 bit), đo khoảng cách chính xác và đòi ≥ 1,0001 mm, chặt hơn mức ≥ 1 − 10⁻⁶ mm của đề.

<!-- src: docs/ALGO.md §0, §2 (miter limit 2, Clipper2 scale 1e4, rounding ~0,3 µm, validator 1,0001); solver/src/validate/validate.hpp -->

Số liệu đo phù hợp với hai mệnh đề. Trên một mảnh thật, khoảng cách nhỏ nhất từ biên mảnh tới biên hình
va chạm là 0,5013 mm và phần offset chính xác nằm ngoài hình va chạm có diện tích 0 mm² (Hình 3)
<!-- src: docs/proposal/figures.md (fig02): 0,501339 mm; 0 mm² -->. Trên 1000 lời giải (434 285
mảnh), khe nhỏ nhất đo lại độc lập là 1,0029 mm, phù hợp với cận 1,002 mm (Hình 7)
<!-- src: docs/proposal/figures.md (fig06): 1,002892 mm; 434285 mảnh -->. Trong 1200 lần chạy có ghi
nhật ký, validator không phát hiện vi phạm nào
<!-- src: grep "VALIDATOR BUG" runs/20261208-221345_full1000/out/*.log (1000) và runs/20261216-072303_p2c200x100_base_s1/out/*.log (200): 0 dòng -->.

![Hình 3. Bảo đảm khe cắt trên một mảnh thật. (a) Hình va chạm của bộ giải (cam) bao ngoài offset chính xác 0,5 mm (xanh, nét đứt). (b) Ở góc lồi, đường gấp khúc miter nằm ngoài cung tròn. (c) Phép rút gọn chỉ thêm diện tích. Khoảng cách nhỏ nhất từ mảnh gốc tới biên hình va chạm là 0,5013 mm.](img/vi/fig02_gap_guarantee.png)

Tính hợp lệ vì vậy được bảo đảm bởi cấu trúc, không bởi tinh chỉnh tham số, và thuật toán bố trí có thể
thay đổi mà không ảnh hưởng tới bảo đảm. Chi phí của cách làm này nhỏ: khe 1 mm (bắt buộc) chiếm trung
bình 1,61 % diện tích bộ, phần dư của hình va chạm chỉ thêm 0,169 %, trong khi rút gọn giảm số đỉnh từ
41,4 xuống 14,0, làm phép thử va chạm nhanh hơn 3,2 lần và dựng NFP nhanh hơn 17 lần
<!-- src: docs/ALGO.md §1 (1,61 %), §14.15 mục 4 (0,169 %), §0, §7 (41,4 → 14,0; 3,2×; 17×) -->.

**Cơ chế 2. Quy mục tiêu số bộ về dãy bài toán khả thi.** Thay vì tìm trực tiếp n lớn nhất, bộ giải lần
lượt hỏi "N bộ có vừa tấm không?" với N tăng dần từ kết quả giai đoạn 1. Gọi q_t là số mảnh loại t
trong một bộ.

**Mệnh đề 3.** Mọi sơ đồ chứa đúng N·q_t mảnh loại t, với mọi t, chia được thành N bộ hoàn chỉnh.

*Chứng minh.* Các bộ giống hệt nhau nên bộ chỉ là nhãn. Đánh số các bản của loại t là
k = 0, 1, …, N·q_t − 1 và gán bản k vào bộ ⌊k/q_t⌋ + 1; mỗi bộ nhận đúng q_t bản của mỗi loại. ∎

Ràng buộc "không có bộ dở dang" do đó chỉ còn là ràng buộc số lượng, và mảnh của các bộ khác nhau được
xếp chung, chèn vào khe hở của nhau.

**Mệnh đề 4.** Nếu N bộ vừa tấm thì N − 1 bộ cũng vừa; tập N khả thi có dạng {0, 1, …, n\*}, nên tăng
N từng bước không bỏ sót giá trị nào.

*Chứng minh.* Bỏ mảnh của một bộ khỏi sơ đồ hợp lệ không tạo vi phạm mới, và theo Mệnh đề 3 phần còn
lại gồm N − 1 bộ hoàn chỉnh. ∎

Câu hỏi "N bộ có vừa không?" tương đương với câu hỏi dải rộng 1500 mm ngắn nhất chứa các mảnh của N bộ
có dài ≤ 6000 mm hay không, tức bài toán tối thiểu chiều dài dải, dạng được nghiên cứu nhiều nhất của
nesting [5], [6], [8]. Bộ giải dùng lại kỹ thuật co dải [8] và dừng khi chiều dài ≤ 6000 mm, nên các
tiến bộ về bài toán này dùng được cho mục tiêu số bộ. Giới hạn của cách làm là tính heuristic: không co
được về 6000 mm không chứng minh N bất khả thi, và tối ưu chỉ được chứng minh khi n đạt cận ub_gap (Mệnh
đề 5). Ở nguyên mẫu, xếp riêng từng cụm bộ rồi lặp lại chưa lần nào tốt hơn xếp chung (bằng ở 4/12
file, kém ở 8/12) <!-- src: docs/ALGO.md §0, §7 -->; trên 1000 file, cơ chế này thêm 503 bộ so với chỉ
xếp dựng (mục B3).

**Cận trên ub_gap.** Gọi a_t là một cận dưới của diện tích offset 0,5 mm của mảnh loại t và đặt
ub_gap = min(⌊L·W / A_bộ⌋, ⌊(L + 1)(W + 1) / Σ_t q_t·a_t⌋).

**Mệnh đề 5.** Mọi lời giải hợp lệ có n ≤ ub_gap.

*Chứng minh.* Thành phần thứ nhất là cận diện tích. Với thành phần thứ hai, nếu một điểm p thuộc phần
trong offset 0,5 mm của hai mảnh A, B thì dist(A, B) ≤ dist(p, A) + dist(p, B) < 1 mm; vậy khi mọi
khe ≥ 1 mm, các offset có phần trong rời nhau. Chúng cùng nằm trong tấm nới rộng 0,5 mm mỗi phía, có
diện tích (L + 1)(W + 1), nên n·Σ_t q_t·a_t ≤ (L + 1)(W + 1); n nguyên nên lấy được phần nguyên. ∎

Bộ giải lấy a_t từ offset bo tròn có cung *nội tiếp*, nên a_t không vượt diện tích thật; ở đây xấp xỉ
nội tiếp là đúng chiều vì cần cận dưới, ngược với Mệnh đề 2 cần tập chứa
<!-- src: docs/ALGO.md §1 (Gap-aware upper bound, Orchestrator correction); solver/src/io/problem.cpp (ubGap) -->.
Tỉ số n/ub_gap là thước đo *bảo thủ* (đánh giá thấp chất lượng thật) nhưng so sánh được giữa các file;
khi n = ub_gap, lời giải là tối ưu và bộ giải dừng sớm. Vì ub_gap ứng với mật độ xếp 100 %, tỉ số 1,0
gần như không đạt được với rập may.

**Cơ chế 3. Danh mục xếp dựng và co dải bằng GLS.** Giai đoạn 1 chạy nhiều biến thể BLF chi phí thấp và
giữ kết quả tốt nhất thay vì tinh chỉnh một biến thể. Vì BLF tham lam, vị trí các mảnh đầu quyết định
chỗ trống cho mọi mảnh sau, nên kết quả rất nhạy với thứ tự và góc; trên cùng một file, mật độ các biến
thể chênh nhau ±2–3 điểm phần trăm theo cả hai chiều <!-- src: docs/ALGO.md §4 -->. Khi không biến thể
nào trội hẳn, giá trị lớn nhất trên nhiều biến thể vượt từng biến thể, và vì chạy song song nên thời gian
thực gần như không tăng. Trên nguyên mẫu (32 file), biến thể đơn tốt nhất đạt n/ub_gap 0,790, danh mục 6
biến thể đạt 0,800 <!-- src: docs/ALGO.md §0, §7 -->; trên 1000 file, biến thể mạnh nhất chạy riêng chỉ
đạt số bộ của danh mục ở 847 file và mất 166 bộ <!-- src: docs/ALGO.md §14.15 mục 2 -->.

Tăng số góc trong một lượt tham lam lại cho kết quả kém hơn (0,737 so với 0,788), vì tiêu chí tham lam
chọn các góc hơi nghiêng, làm mất sự ăn khớp của các mảnh may đặt theo canh sợi
<!-- src: docs/ALGO.md §0, §4 -->; mỗi biến thể vì vậy chỉ dùng ≤ 4 góc, còn sự đa dạng nằm ở danh mục.
Các biến thể ít góc hoặc đặt góc theo hình học hầu như không thắng trên dữ liệu mẫu (là biến thể thắng
duy nhất ở 2/1000 file) nhưng được giữ để phòng trường hợp đường viền bị xoay trong bộ test ẩn
<!-- src: docs/ALGO.md §14.15 mục 2 (in2/hull4/mbr4 unique winner on 2 files) -->.

Để thêm bộ, cần sửa được các quyết định cũ, điều BLF không làm được. Giai đoạn 2 cho phép mảnh chồng lấn
tạm thời, đo chồng lấn bằng một hàm phạt và di chuyển các mảnh đang chồng lấn tới chỗ ít chồng lấn hơn
[5]–[8], với trọng số phạt tăng dần cho các cặp chồng lấn kéo dài [7]. Mỗi lần đánh giá một vị trí chỉ
xét mảnh lân cận trên lưới đều, trung bình khoảng 3 phép thử va chạm, nên chi phí không tăng theo số
mảnh (vấn đề V3) <!-- src: docs/ALGO.md §13.2, §14.16 (2,7–3,4 phép thử/lần đánh giá) -->. Trên nguyên
mẫu Python, giai đoạn này tăng mật độ 2,1–19,4 điểm phần trăm so với BLF
<!-- src: docs/ALGO.md §0, §7 -->; trên 1000 file, n/ub_gap trung bình tăng từ 0,8015 lên 0,8261 (Hình
5, 6). Giai đoạn 1 cho lời giải hợp lệ sau vài giây, thời gian còn lại dành cho việc thêm bộ.

**Cơ chế 4. Kết quả không giảm và tệp kết quả luôn hợp lệ.**

**Mệnh đề 6.** Tại mọi thời điểm, tệp kết quả chứa một lời giải hợp lệ trọn vẹn và số bộ trong tệp
không giảm.

*Chứng minh.* Khi khởi động, bộ giải ghi ngay lời giải rỗng, vốn hợp lệ. Mọi lời giải phải qua validator
trước khi ghi: lời giải giai đoạn 1 nếu vi phạm bị bỏ dần bộ vi phạm nhiều nhất cho tới khi hợp lệ (quá
trình luôn dừng, vì bỏ hết thì còn lời giải rỗng); lời giải giai đoạn 2 phải hợp lệ nguyên trạng. Một lời
giải chỉ được ghi khi số bộ lớn hơn tệp hiện có, nên theo quy nạp số bộ không giảm. Việc ghi được thực
hiện vào tệp tạm rồi đổi tên đè lên, nên không có tệp ghi dở. ∎

Ngoài ra, một luồng canh giờ dừng chương trình trước hạn
<!-- src: solver/src/main.cpp (publish, publishStrict, Output::writeLocked: tmp + rename); docs/ALGO.md §3, §6 -->.
Thực nghiệm phù hợp với mệnh đề: mọi lời giải đều hợp lệ, giai đoạn 2 không làm file nào mất bộ và không
file nào quá giờ (mục B3). Quy định "một vi phạm là 0 điểm" vì vậy trở thành nguyên tắc thiết kế (chấp
nhận ít hơn một bộ thay vì nộp lời giải có rủi ro sai), và bộ giải an toàn cả khi bị dừng sớm.

#### B2.3 Lựa chọn phương pháp: tìm kiếm heuristic thay cho học máy

Bộ giải thuộc hướng trí tuệ nhân tạo dựa trên tìm kiếm, tất định theo seed (hạt giống ngẫu nhiên) và
kiểm chứng được. Khả năng dùng học máy được nhóm kiểm tra bằng dữ liệu, không giả định trước, qua ba
phân tích <!-- src: docs/ALGO.md §14.15 -->.

Thứ nhất, không có tín hiệu theo từng file để học. Trên mẫu 50 file, chọn cấu hình tốt nhất cho từng file
chỉ giảm 0,28·10⁶ mm² vải thừa so với cấu hình cố định tốt nhất, trong khi "chọn" giữa các lần chạy
*giống hệt nhau* cũng giảm 0,39 ± 0,20·10⁶ mm². Trên 1000 file, nếu biết trước nên lấy lần chạy nào
trong hai lần thì vải thừa giảm tối đa 23,95·10⁶ mm² (1,25 %), nhưng một seed mới cũng tái tạo được phần
đó. Chênh lệch vì vậy là nhiễu chứ không phải cấu trúc; phần một mô hình khai thác được ước tính ≈ 0.

Thứ hai, bộ chọn học được làm mất bộ. Khi dự đoán biến thể thắng từ 12 đặc trưng (kiểm định chéo 5
phần), hồi quy logistic đạt độ chính xác 0,408, thấp hơn việc luôn đoán lớp phổ biến nhất (0,417); dùng
biến thể do bộ chọn đề xuất làm giai đoạn 1 mất 171–174 bộ trên 1000 file để đổi lấy khoảng 2 s.

Thứ ba, phần điểm còn lại nằm ở mật độ xếp, vì khoảng trống xếp chiếm phần lớn vải thừa (Hình 4).
Khoảng cách trung vị tới bộ tiếp theo chỉ là 0,6 bộ, và mỗi 1 % chiều dài dải nén thêm ước tính cho thêm
một bộ ở 92/1000 file; đây là phần mà tìm kiếm tác động trực tiếp.

![Hình 4. Phân rã vải thừa trên 1000 file: 12,5 % là phần dư do số bộ phải nguyên, 7,7 % là diện tích bắt buộc của khe cắt 1 mm, 79,8 % là khoảng trống xếp, phần duy nhất thuật toán còn có thể giảm.](img/vi/fig07_waste_split.png)
<!-- src: docs/proposal/figures.md (fig07): 233,8 / 143,3 / 1494,3 ·10⁶ mm², tổng 1871,4·10⁶; docs/ALGO.md §14.15 mục 1–3 (0,28; 0,39 ± 0,20; 23,95 = 1,25 %; 0,408/0,417; 171/174; 0,6 bộ; 92 file / +1 % L) -->

Các công bố gần đây cho kết quả tương tự. GFPack++ còn chồng lấn nhỏ (96,3 % lời giải khả thi) và chỉ
so với SVGnest [10]; học tăng cường mới cạnh tranh với sparrow ở 4 đa giác [11]. Trong GeoNest [20],
phần lớn mức tăng đến từ vùng lân cận dựng theo luật cố định (+0,73 điểm phần trăm), bộ chọn học được
chỉ thêm 0,14 điểm, và trên các bài có mảnh lõm gần rập may nhất, mức tăng là +0,07 với khoảng tin cậy
chứa 0; cơ chế vùng lân cận này đã được thử ở giai đoạn 2 và không cho cải thiện (mục B3)
<!-- src: docs/proposal/research_notes.md L7, L8; docs/ALGO.md §14.13 (+0,73; GNN +0,87; Gardeyn +0,07 [−0,17; 0,30]) -->.
Với hàng nghìn mảnh và quy định "một vi phạm là 0 điểm", đặt một mô hình không có bảo đảm vào vòng quyết
định là không phù hợp, còn bộ chọn học được không đem lại cải thiện; bộ giải do đó dùng tìm kiếm tối ưu
(metaheuristic) có kiểm chứng và không chứa thành phần học máy.

**Sử dụng công cụ AI.** Nhóm dùng trợ lý lập trình Claude Code (Claude Opus 5.5) để lập kế hoạch, viết
mã, phân tích thí nghiệm và soạn tài liệu; mọi đầu ra được nhóm xem lại, kiểm thử, kiểm tra bằng checker
và đánh giá trên dữ liệu, còn quyết định thiết kế do nhóm đưa ra. Việc sử dụng được ghi theo ngày trong
nhật ký khai báo AI theo Điều 10 của thể lệ <!-- src: docs/AI_USAGE.md -->. Các hình trong hồ sơ được vẽ
bằng mã từ dữ liệu thật <!-- src: docs/proposal/figures.md -->.

**Hướng phát triển.** Học máy phù hợp ở các khâu *xung quanh* bộ giải, nơi không quyết định tính hợp lệ;
các hướng sau chưa được thực hiện trong đề tài: tra cứu sơ đồ cũ của mã hàng lặp lại làm điểm xuất phát
(vẫn qua validator); ước lượng nhanh định mức vải khi báo giá, như các nghiên cứu dự đoán hiệu suất sơ đồ
từ đặc trưng rập [21]; phát hiện lỗi vải bằng thị giác máy tính để tạo vùng cấm trên tấm.

#### B2.4 Tính mới

Mở mã nguồn và dùng GLS cho nesting không phải điểm mới của đề tài, vì đã có trong [6], [8], [9]. Tính
mới gồm ba điểm:

1. *Khe cắt được bảo đảm bằng lập luận hình học, kèm kiểm chứng độc lập* (Mệnh đề 1, 2, 5). Trong các
   tài liệu nhóm đã đọc, các bộ giải mở dùng phép phình xấp xỉ [9], [13] và chưa công trình nào công bố
   bảo đảm hình phình *chứa* phép phình chính xác. Theo ước tính riêng của nhóm (chưa kiểm tra mã các thư
   viện đó), dây nội tiếp với bước 0,1 rad và bán kính 0,5 mm có thể làm khe hụt khoảng 0,0006 mm, còn sai
   số số thực 32 bit ở toạ độ 6000 mm đã khoảng 0,0005 mm; mức này không đáng kể khi tối thiểu chiều dài
   nhưng đáng kể với dung sai 10⁻⁶ mm. Khác biệt cơ chế là xấp xỉ luôn đúng chiều (ngoại tiếp khi cần tập
   chứa, nội tiếp khi cần cận dưới), có biên chống sai số và có validator.
2. *Quy "tối đa số bộ hoàn chỉnh" về tối thiểu chiều dài dải* (Mệnh đề 3, 4). Công trình gần nhất nhóm
   tìm được tối đa *số chi tiết* khi dập kim loại [19]; quy đổi này cho phép dùng lại hướng nghiên cứu
   tối thiểu chiều dài dải, và cận ub_gap có tính khe cho chứng chỉ tối ưu khi n đạt cận.
3. *Thiết kế cho quy mô của đề* (V3): 180–1428 mảnh trong ≤ 100 s, so với 12–161 mảnh trong 20 phút × 3
   luồng ở công bố của sparrow [8], [12], nhờ rút gọn hình có bảo đảm, NFP lưu đệm dùng chung giữa các
   luồng và đánh giá chỉ trên mảnh lân cận.

#### B2.5 Tính cấp thiết và lợi ích

Vải thường chiếm hơn 50 % chi phí sản xuất hàng may [22]. Khoảng 15 % vải đem cắt bị bỏ đi do rập và sơ
đồ [23]; trên toàn cầu, 12 % vật liệu may mặc hao hụt ở khâu sản xuất, kể cả vải vụn tại nhà máy [24].
Ở Việt Nam, hiệu suất sơ đồ áo sơ mi đo được là 70,13–85,15 % tuỳ loại vải [18]. Ví dụ, nâng hiệu suất
từ 80 % lên 81 % giảm khoảng 1,2 % lượng vải cho cùng sản lượng (1 − 80/81), tức hơn 0,6 % tổng chi phí
khi vải chiếm hơn nửa chi phí. Xuất khẩu dệt may Việt Nam năm 2025 ước đạt 46 tỷ USD, tăng 5,6 % [25];
năm 2026 ước 48 tỷ USD, riêng 10 tháng đã đạt 39,84 tỷ USD [26]. Trong khi đó, doanh nghiệp vẫn phụ
thuộc phần mềm nhập khẩu đóng mã [16], [17].
<!-- src: docs/proposal/research_notes.md F1, F3, F4, F8, F9, F10, F12, F13 -->

**Lợi ích.** Với ngành may, đề tài cung cấp một bộ giải mã nguồn mở chạy trên máy tính thường, kiểm
chứng được từng sơ đồ, để doanh nghiệp nhỏ và cơ sở đào tạo dùng và mở rộng mà không phụ thuộc phần mềm
đóng. Với đơn vị đào tạo, đây là nền tảng nghiên cứu về tối ưu và hình học tính toán có thí nghiệm tái
lập được, làm cơ sở cho bài báo khoa học sinh viên. Với xã hội, giảm vải thừa là giảm rác thải dệt may
[24].

### B3. Kết quả nghiên cứu sơ khởi

**Điều kiện thực nghiệm.** Máy AMD Ryzen 7 4800H (8 nhân, 16 luồng), Windows 11; mỗi file dùng 4 luồng,
3–4 file chạy song song; mọi đầu ra được kiểm tra bằng checker độc lập viết lại theo luật chấm
<!-- src: docs/results.md (Setup); runs/*/meta.json -->. Dữ liệu gồm 1000 file huấn luyện của Ban Tổ
chức, 60 file tổng hợp do nhóm sinh từ mô tả đề và 24 bài chuẩn quốc tế ESICUP chuyển sang định dạng
của đề.

*Bảng 3. Kết quả chính (tận dụng = n·A_bộ/(L·W); thời gian đo từ bên ngoài tiến trình).*

| Lần đo | Dữ liệu | Hợp lệ | n TB | n/ub_gap TB | Tận dụng TB | Thời gian TB / tối đa |
|---|---|---|---|---|---|---|
| Chỉ giai đoạn 1, phiên bản 08/12/2026 | 1000 file | 1000/1000 | 17,87 | 0,8015 | 76,8 % | 5,1 / 12,5 s |
| Giai đoạn 1 + 2, phiên bản 08/12/2026, giới hạn 60 s | 1000 file | 1000/1000 | 18,37 | 0,8261 | 79,2 % | 57,6 / 57,7 s |
| Phiên bản hiện tại 16/12/2026, mặc định 100 s | 200 file | 200/200 | 18,48 | 0,8299 | 79,6 % | 97,6 / 100,2 s |

<!-- src: docs/results.md (Headline: 17.871, 0.8015, 0.7684, 5.11/12.50 s; 18.374, 0.8261, 0.7921, 57.56/57.73 s; phiên bản 08/12 = commit 022afa6); runs/20261216-072303_p2c200x100_base_s1/results.csv (set_000200–399; 200 hợp lệ, 3696 bộ, n TB 18.480, n/ub_gap 0.8299, util 0.7956, time_s 97.58/100.18, 0 timeout; phiên bản 16/12 = commit 02dbe1f) -->

Mọi lần đo đều cho 100 % lời giải hợp lệ (Hình 7). Giai đoạn 2 thêm 503 bộ trên 1000 file và không làm
file nào mất bộ (Hình 5, 6). Trên cùng 200 file, phiên bản hiện tại ở 100 s đạt 3696 bộ so với 3682 bộ
của phiên bản 08/12 ở 60 s, hơn ở 14 file và không kém ở file nào. Thời gian tối đa 100,2 s nằm dưới
giới hạn 120 s; giai đoạn 1 cho lời giải khác rỗng sau thời gian trung vị 2,87 s.

<!-- src: docs/results.md (+503, 468 gained, 0 lost); runs/20261208-221345_full1000/results.csv so với runs/20261216-072303_p2c200x100_base_s1/results.csv trên set_000200–399 (3682 vs 3696; 14 hơn, 0 kém); docs/ALGO.md §14.15 mục 2 (2,87 s, 4 luồng) -->

![Hình 5. Lời giải của cùng một file khi chỉ chạy giai đoạn 1 (18 bộ, tận dụng 75,6 %) và khi chạy đầy đủ (19 bộ, 79,8 %). Giai đoạn 2 nén các mảnh sát hơn, tạo chỗ cho thêm một bộ mà vẫn giữ khe ≥ 1 mm.](img/vi/fig04_phase2_gain.png)
<!-- src: docs/proposal/figures.md (fig04): set_000554, 18 → 19 bộ, 75,64 % → 79,85 %, ub_gap 23 -->

![Hình 6. Kết quả trên 1000 file huấn luyện. (a) Giai đoạn 2 dịch toàn bộ phân bố n/ub_gap sang phải (trung bình 0,801 → 0,826). (b) Giai đoạn 2 thêm ít nhất một bộ ở 468 file và không làm file nào mất bộ.](img/vi/fig05_results_1000.png)
<!-- src: docs/proposal/figures.md (fig05): 532 / 437 / 27 / 4; tổng 17871 → 18374 -->

![Hình 7. Kiểm chứng tính hợp lệ: khe nhỏ nhất của từng lời giải trong 1000 file, tính lại độc lập từ toạ độ đầu ra. Giá trị nhỏ nhất là 1,0029 mm; không file nào dưới 1 mm.](img/vi/fig06_min_gap.png)
<!-- src: docs/proposal/figures.md (fig06); docs/proposal/img/fig06_min_gap.csv -->

**Khả năng tổng quát hoá (V4).** Bộ dữ liệu tổng hợp từ đề (60 file, 9 họ: hình tròn, hỗn hợp, mảnh lõm,
tới 256 đỉnh, tới 30 loại, mảnh rất lớn, dải hẹp, khổ tấm khác, mảnh không vừa tấm) làm lộ một điểm yếu:
13/54 file xếp được lại cho 0 bộ. Sau khi bổ sung các luật chung (giới hạn số đỉnh cho NFP, góc dự phòng,
chứng minh "không vừa ở góc nào"), tổng số bộ tăng từ 162 lên 206, 60/60 lời giải hợp lệ, 6 file được
chứng minh không vừa và trả 0 bộ trong 0,02–0,3 s; chỉ còn một file 0 bộ, nhiều khả năng bất khả thi.
Trên bộ chuẩn ESICUP (24 bài, không dùng để tinh chỉnh), 24/24 lời giải hợp lệ và 14/24 bài đạt đúng
ub_gap, tức tối ưu có chứng chỉ.
<!-- src: docs/ALGO.md §14.14 (13/54; 162 → 206; 0,02–0,3 s; set_023 most likely infeasible); runs/20261214-132403_synth_fix/results.csv (60/60, 206 bộ, 20 s, 4 luồng, 14/12/2026); docs/ALGO.md §14.17 và runs/20261215-235751_p2cesi_base_s1/results.csv (24/24, 14 file n = ub_gap, 20 s, 4 luồng, 15/12/2026) -->

**Các thí nghiệm định hướng thiết kế.** Một thay đổi chỉ được giữ khi thắng A/B với chênh lệch vượt mức
nhiễu, đo bằng các lần chạy lặp cùng cấu hình.

*Bảng 4. Câu hỏi, kết quả đo và quyết định.*

| Câu hỏi | Kết quả đo | Quyết định |
|---|---|---|
| Thêm thời gian (60 → 100 s)? | Ước tính +12–40 bộ/1000 file; tối đa 97,6 s qua 60 lần chạy | Dùng 100 s, chừa 20 s |
| Ghép mảnh thành cặp/khối trước khi xếp? | Độ dài thừa của dải tăng 4,66 % → 5,59–8,61 % | Không dùng |
| Thêm khởi điểm, khởi động lại, chèn vào lỗ trống? | Trong mức nhiễu (32 biến thể: +4 bộ/1000 file, 60 file hơn, 56 kém) | Không đổi |
| Sửa theo vùng trống kiểu GeoNest [20]? | Bản đầy đủ mất 7 bộ/50 file (tốn 36 % thời gian giai đoạn 2); bản nhẹ trong nhiễu | Không dùng |
| Co dải với bước nhỏ hơn? | Dải ngắn thêm (độ dài thừa 3,66 % → 3,25 %) nhưng không thêm bộ (200 file, 100 s: 6 hơn, 6 kém) | Không đổi |
| Tăng tốc không đổi kết quả? | Nhanh hơn 1,47–1,74 lần ở cùng khối lượng tính, đầu ra giống hệt từng byte | Đã áp dụng |

<!-- src: docs/ALGO.md §14.6 (12–40/1000; 97,63 s / 60 lần chạy), §14.3 (4,66/5,59/8,61 %), §14.4, §14.5, §14.12 (+4, 60/56), §14.13 (fa9: −7 bộ, 36 %), §14.17 (3,66 → 3,25 %, 6/6), §14.16 (1,47–1,74×) -->

Các kết quả phù hợp với lập luận ở mục B2: lời giải hợp lệ 100 % trên ba loại dữ liệu, giai đoạn 2 chỉ
thêm bộ, thời gian trong giới hạn. Hướng còn lại để nâng điểm là mật độ xếp (mục B2.3).

### B4. Tài liệu tham khảo

1. Ban Tổ chức IT Hackathon 2026. *Đề thi vòng loại* và *Thể lệ cuộc thi IT Hackathon 2026*, 2026
   (tài liệu cuộc thi).
2. J. A. Bennell, J. F. Oliveira. The geometry of nesting problems: a tutorial. *European Journal of
   Operational Research* 184(2):397–415, 2008. https://doi.org/10.1016/j.ejor.2006.11.038
3. E. K. Burke, R. S. R. Hellier, G. Kendall, G. Whitwell. Complete and robust no-fit polygon
   generation for the irregular stock cutting problem. *European Journal of Operational Research*
   179(1):27–49, 2007. https://doi.org/10.1016/j.ejor.2006.03.011
4. E. K. Burke, R. S. R. Hellier, G. Kendall, G. Whitwell. A new bottom-left-fill heuristic algorithm
   for the two-dimensional irregular packing problem. *Operations Research* 54(3):587–601, 2006.
   https://doi.org/10.1287/opre.1060.0293
5. J. Egeblad, B. K. Nielsen, A. Odgaard. Fast neighborhood search for two- and three-dimensional
   nesting problems. *European Journal of Operational Research* 183(3):1249–1266, 2007.
   https://doi.org/10.1016/j.ejor.2005.11.063
6. S. Umetani, M. Yagiura, S. Imahori, T. Imamichi, K. Nonobe, T. Ibaraki. Solving the irregular
   strip packing problem via guided local search for overlap minimization. *International
   Transactions in Operational Research* 16(6):661–683, 2009. https://doi.org/10.1111/j.1475-3995.2009.00707.x
7. C. Voudouris, E. Tsang. Guided local search and its application to the traveling salesman
   problem. *European Journal of Operational Research* 113(2):469–499, 1999.
   https://doi.org/10.1016/S0377-2217(98)00099-X
8. J. Gardeyn, G. Vanden Berghe, T. Wauters. An open-source heuristic to reboot 2D nesting research
   (sparrow). arXiv:2509.13329, bản v4, 06/10/2026. Mã nguồn: https://github.com/JeroenGar/sparrow
9. J. Gardeyn, G. Vanden Berghe, T. Wauters. Decoupling geometry from optimization in 2D irregular
   cutting and packing problems: an open-source collision detection engine (jagua-rs). *INFORMS
   Journal on Computing*, 2026. https://doi.org/10.1287/ijoc.2024.1025; arXiv:2508.08341. Mã nguồn:
   https://github.com/JeroenGar/jagua-rs
10. T. Xue, L. Lu, Y. Liu, M. Wu, H. Dong, Y. Zhang, R. Han, B. Chen. GFPack++: Attention-driven
    gradient fields for optimizing 2D irregular packing. *Proc. ICCV 2025*, tr. 18014–18023.
    https://doi.org/10.1109/ICCV51701.2025.01674; arXiv:2406.07579
11. A. Lehuger, G. Henon-Just. Geometry-aware reinforcement learning for 2D irregular nesting.
    arXiv:2606.10611 (v3), 2026.
12. Bộ dữ liệu chuẩn nesting 2D bất quy tắc: ESICUP (EURO Special Interest Group on Cutting and
    Packing), https://github.com/ESICUP/datasets; OR-Datasets (O. Oliveira),
    https://github.com/Oscar-Oliveira/OR-Datasets; bộ GARDEYN0–9 trong kho sparrow [8]. Số mảnh do
    nhóm tự đếm từ các tệp dữ liệu.
13. Jack000. *SVGnest*: xếp hình bất quy tắc bằng NFP và thuật toán di truyền, mã nguồn mở (MIT), bản
    cuối 2019. https://github.com/Jack000/SVGnest
14. Ngô Quốc Vinh, Phạm Thành Tâm, Phạm Phương Tùng, Nguyễn Quốc Chí. Thiết kế và phát triển máy cắt
    vải tự động. *Tạp chí Khoa học Trường Đại học Cần Thơ* 59(4):50–56, 2023.
    https://doi.org/10.22144/ctujos.2023.159
15. K. Abdou, A. F. Ibrahim, K. Binder, M. F. Huber. Nest smarter, not harder: a hybrid vision-based
    deep reinforcement learning agent for packing 2D irregular geometries by rotational placement.
    *Journal of Intelligent Manufacturing* 37(4):1753–1767, 2026 (trực tuyến 2025).
    https://doi.org/10.1007/s10845-025-02620-6
16. Nguyễn Hữu Trí, Nguyễn Thị Tú Trinh. Thiết kế phần mềm ghép sơ đồ phục vụ việc giác sơ đồ, tính
    định mức nguyên phụ liệu và lập lệnh cắt trong công nghệ may. *Tạp chí Khoa học Trường Đại học
    Công Thương TP.HCM* 25(4):80–93, 2025. https://doi.org/10.62985/j.huit_ojs.vol25.no4.333
17. Lectra. *How Song Hong beat the odds with automated cloud nesting and marker making* (nghiên cứu
    tình huống của nhà cung cấp, cập nhật 04/10/2024).
    https://lectra.com/en/library/how-song-hong-beat-the-odds-with-automated-cloud-nesting-and-marker-making
18. Nguyễn Thị Thơm, Lê Thị Huệ, Vũ Thị Thư, Lê Thị Hải, Mạc Thị Phương, Phạm Thị Huyền. Nghiên cứu
    ảnh hưởng của bề mặt vải đến định mức vải may áo sơ mi nam. *Tập san Sinh viên NCKH, Trường Đại
    học Công nghiệp Hà Nội*, số 10.2020, tr. 200–201.
    https://khcn.haui.edu.vn/media/30/uffile-upload-no-title30801.pdf
19. Trần Trung Anh Dũng, Trần Đăng Bổng, Phạm Ngọc Tuấn. Optimal strip layout of irregular shapes by
    die stamping them from metal sheet. *Tạp chí Phát triển Khoa học & Công nghệ (ĐHQG-HCM)*
    11(3):79–87, 2008. https://std.vnuhcmjournal.com.vn/index.php/stdj/article/view/2623
20. Z. Du, H. Zhang, L. Yang, S. Xu, B. Zhang. GeoNest: Learning to select failure-aware
    neighborhoods for the irregular knapsack problem in a circular container. arXiv:2609.38863,
    2026.
21. A. Tzotzis et al. Neuro-fuzzy framework with CAD-based descriptors for predicting fabric
    utilization efficiency. *Eng* 6(12):368, 2025. https://doi.org/10.3390/eng6120368
22. W. K. Wong, S. Y. S. Leung. Genetic optimization of fabric utilization in apparel manufacturing.
    *International Journal of Production Economics* 114(1):376–387, 2008.
    https://doi.org/10.1016/j.ijpe.2008.02.012
23. M. Carrico et al. An inquiry into gradable zero-waste apparel design. *Sustainability*
    14(1):452, 2022. https://doi.org/10.3390/su14010452
24. Ellen MacArthur Foundation. *A New Textiles Economy: Redesigning Fashion's Future – Summary of
    Findings*, 2017, Hình 3, tr. 20.
    https://content.ellenmacarthurfoundation.org/m/7f818b40f06e1afd/original/Summary-of-findings-A-New-Textiles-Economy.pdf
25. Báo Nhân Dân. Xuất khẩu dệt may năm 2025 ước đạt 46 tỷ USD, 25/11/2025.
    https://nhandan.vn/ocop/xuat-khau-det-may-nam-2025-uoc-dat-46-ty-usd-post925678.html
26. Trung tâm WTO và Hội nhập (VCCI), đăng lại từ Báo Đầu tư Chứng khoán. Xuất khẩu dệt may năm 2026
    sẽ cán đích 48 tỷ USD, 02/12/2026.
    https://trungtamwto.vn/tin-tuc/34104-xuat-khau-det-may-nam-2026-se-can-dich-48-ty-usd
27. A. Johnson. *Clipper2*: polygon clipping and offsetting library, phiên bản 1.5.4, Boost Software
    License 1.0. https://github.com/AngusJohnson/Clipper2
28. V. Agafonkin. *polylabel*: a fast algorithm for finding the pole of inaccessibility of a polygon.
    Mapbox, 2016. https://github.com/mapbox/polylabel
29. I. Loshchilov, M. Schoenauer, M. Sebag. Adaptive coordinate descent. *Proc. GECCO 2011*,
    tr. 885–892. https://doi.org/10.1145/2001576.2001697
30. N. Lohmann. *JSON for Modern C++* (nlohmann/json), phiên bản 3.12.0, giấy phép MIT.
    https://github.com/nlohmann/json

<!-- src: docs/REFERENCES.md; docs/proposal/research_notes.md (F*, L*); THIRD_PARTY.md (phiên bản, giấy phép); tiêu đề [10], [15] và tác giả [8] kiểm tra lại qua arXiv/Crossref ngày 16/12/2026; [19]: DOI trên trang tạp chí không phân giải nên ghi URL -->

### B5. Kế hoạch và phương pháp nghiên cứu

#### B5.1 Mục tiêu

**Đối tượng và phạm vi.** Đối tượng nghiên cứu là bài toán giác sơ đồ hai chiều nêu ở mục B1 (mảnh đa
giác lõm và hình tròn, xoay tự do, không lật, khe cắt cứng 1 mm, tối đa số bộ hoàn chỉnh trên tấm cố
định), trên dữ liệu của Ban Tổ chức, dữ liệu tổng hợp và bộ ESICUP ở vòng loại, mở rộng theo đề được
công bố ở vòng chung kết. Tối ưu riêng cho từng file, dữ liệu cá nhân và điều khiển máy cắt nằm ngoài
phạm vi.

**Mục tiêu tổng quát.** Xây dựng một bộ giải giác sơ đồ mã nguồn mở luôn cho lời giải hợp lệ, có số bộ
gần cận trên, chạy trong giới hạn thời gian của đề trên máy tính thường và mở rộng nhanh được ở vòng
chung kết.

*Bảng 5. Mục tiêu cụ thể và cách biết đã đạt.*

| Mục tiêu | Chỉ số | Hiện đạt | Đích | Cách đo |
|---|---|---|---|---|
| M1. Hợp lệ | % lời giải qua checker; khe nhỏ nhất | 1000/1000; 200/200 ở 100 s; 1,0029 mm | 100 % trên mọi tập, kể cả phần mở rộng ở chung kết | Checker độc lập; đo lại khe từ toạ độ đầu ra |
| M2. Chất lượng | n/ub_gap TB; tổng vải thừa | 0,8261 (1000 file, 60 s); 0,8299 (200 file, 100 s) | ≥ 0,826 trên 1000 file ở cấu hình mặc định; mọi thay đổi phải giảm vải thừa vượt mức nhiễu | A/B trên mẫu cố định, lặp để đo nhiễu |
| M3. Thời gian | Thời gian mỗi file | Tối đa 100,2 s | ≤ 100 s mặc định, không file nào > 110 s (giới hạn 120 s) | Đo từ bên ngoài tiến trình |
| M4. Tổng quát hoá | % hợp lệ; số file xếp được mà ra 0 bộ | 60/60, 24/24; còn 1 file 0 bộ (nhiều khả năng bất khả thi) | 100 % hợp lệ; không file xếp được nào ra 0 bộ | Bộ tổng hợp 9 họ, bộ ESICUP |
| M5. Tái lập | Đầu ra khi chạy lại | Cùng seed, 1 luồng, cùng số vòng lặp: giống hệt từng byte | Mọi số liệu trong hồ sơ tái lập được | Chạy hai lần, so sánh từng byte |
| M6. Mở rộng ở chung kết | Bản kế thừa và phần mở rộng | — | Bản kế thừa chạy trong 2 giờ đầu; phần mở rộng đạt M1, M3 | Theo Nội dung 6 |

<!-- src: M1–M3: docs/results.md, runs/20261216-072303_p2c200x100_base_s1/results.csv, figures.md (fig06); M4: docs/ALGO.md §14.14, §14.17; M5: docs/ALGO.md §13.4, §14.16 -->

#### B5.2 Nội dung

Nội dung 1–5 đã thực hiện ở vòng loại và tiếp tục được kiểm chứng; Nội dung 6 là kế hoạch cho vòng chung
kết. Các nội dung theo thứ tự luồng xử lý của bộ giải (Hình 2); cơ sở lý thuyết nằm ở mục B2.2, các
phương án thay thế bị loại dựa trên số đo.

**Nội dung 1. Phân tích đề, dữ liệu và checker độc lập** (đã hoàn thành)

*Mục tiêu nội dung.* Xác định chính xác luật chấm để không nộp lời giải sai (M1) và nắm đặc điểm dữ liệu
làm cơ sở chọn thuật toán.

*Phương pháp.* Checker được viết lại theo mô tả đề bằng một thư viện hình học khác với bộ giải (khớp phép
xoay và dời, không lật, khoảng cách chính xác mọi cặp, nằm trong tấm, đủ bộ) và được kiểm thử bằng ví dụ
của đề cùng các ca lỗi tự dựng (mảnh lật, khe 0,999 mm, thiếu mảnh, mảnh lồng). Với quy định một lỗi là
0 điểm, checker có trước thuật toán và độc lập với bộ giải để lỗi của bộ giải không tự che chính nó.
Toàn bộ 1000 file được thống kê thay vì một mẫu; cách làm này đã phát hiện chỗ đề và dữ liệu không khớp
(đề ghi 52–75 đỉnh, dữ liệu có 4–96), nên bộ giải chấp nhận 3–256 đỉnh
<!-- src: docs/ALGO.md §1; docs/SPEC.md §1 -->.

**Nội dung 2. Lớp hình học an toàn và validator** (đã hoàn thành)

*Mục tiêu nội dung.* Bảo đảm khe ≥ 1 mm bằng cấu trúc mà vẫn đủ nhanh cho hàng nghìn mảnh (M1, M3).

*Phương pháp.* Hình va chạm của mỗi loại mảnh được tính một lần (phình miter 0,501 mm bằng Clipper2
[27], rút gọn chỉ thêm diện tích ≤ 0,25 %). Phép thử va chạm đi từ rẻ đến đắt: lưới đều, hộp bao, các
hình tròn nội tiếp ("cực" của đa giác [28]), cuối cùng là giao cạnh. Validator đo khoảng cách chính xác
trên hình gốc với ngưỡng 1,0001 mm. Các phương án thay thế bị loại vì không có bảo đảm (chỉ kiểm tra khe
ở bước cuối, khi sai số làm tròn có thể làm mất toàn bộ điểm; phình bằng dây cung nội tiếp) hoặc quá
chậm (bỏ bước rút gọn), như phân tích ở Cơ chế 1.

**Nội dung 3. Xếp dựng bằng danh mục NFP-BLF** (đã hoàn thành)

*Mục tiêu nội dung.* Có lời giải hợp lệ tốt sau vài giây làm nền cho giai đoạn 2 (M2, M3).

*Phương pháp.* NFP được dựng bằng tổng Minkowski, lưu đệm dùng chung giữa các luồng. Mảnh của N bộ được
đặt vào dải rộng 1500 mm theo luật trái-dưới, N tăng hoặc giảm từng bước. Mười sáu biến thể chạy song
song, khác nhau ở tập góc (theo hướng đầu vào hoặc theo hình học), thứ tự mảnh và tiêu chí chọn vị trí;
kết quả tốt nhất được giữ. Các phương án thay thế đã đo và loại được nêu ở Cơ chế 3 và Bảng 4. Kết quả
đạt n/ub_gap 0,8015 trên 1000 file, thời gian tối đa 12,5 s.

**Nội dung 4. Cải thiện bằng co dải và GLS** (đã hoàn thành; tiếp tục nghiên cứu mật độ)

*Mục tiêu nội dung.* Thêm bộ so với giai đoạn 1 trong thời gian còn lại (M2).

*Phương pháp.* Với N = n + 1, một bộ được nối vào cuối dải rồi dải được co về 6000 mm từng bước (1–2 %,
nhỏ dần tới 0,1 % khi thất bại). Sau mỗi lần co, GLS gỡ chồng lấn: mỗi bước lấy mẫu vị trí mới cho một
mảnh trên toàn dải và quanh vị trí cũ, rồi tinh chỉnh bằng hạ toạ độ thích nghi [29]; các luồng chia sẻ
lời giải tốt nhất. Khi co được về 6000 mm, lời giải qua validator và bộ giải chuyển sang N + 1 (Cơ chế 2,
3). Khởi động lại, chèn vào lỗ trống, sửa theo vùng trống và đổi lịch co đều không vượt nhiễu (Bảng 4).
Hướng tiếp theo là tăng mật độ xếp của dải N = n + 1 (mục B2.3); thí nghiệm cho thấy nén thêm vài phần
mười phần trăm chưa chuyển thành bộ, nên có thể cần bước tăng mật độ cỡ ≥ 3 %. Một thay đổi chỉ thành mặc định
khi thắng A/B trên 200 file ở 100 s <!-- src: docs/ALGO.md §14.15 mục 3, §14.17 -->.

**Nội dung 5. Kiểm chứng, tổng quát hoá và tuân thủ** (thực hiện liên tục)

*Mục tiêu nội dung.* Mọi kết luận dựa trên số liệu tái lập được (M5), bộ giải đúng trên dữ liệu chưa gặp
(M4) và hồ sơ đúng thể lệ.

*Phương pháp.* Đánh giá hàng loạt trên mẫu cố định, mọi đầu ra qua checker; mặc định chỉ thay đổi khi
tổng vải thừa giảm vượt mức nhiễu và không có file mất bộ một cách hệ thống. Giữa hai lần chạy giống hệt
nhau đã có khoảng 5 file trên 50 đổi kết quả do thứ tự luồng, nên nếu không đo nhiễu thì không phân biệt
được cải tiến thật với biến động ngẫu nhiên <!-- src: docs/ALGO.md §13.2, §14.15 -->. Tổng quát hoá được kiểm tra trên hai tập không dùng để tinh
chỉnh: bộ ESICUP và bộ tổng hợp sinh từ *mô tả đề*, không từ dữ liệu mẫu, vì bộ test chấm khác dữ liệu
mẫu.

*Tuân thủ thể lệ và sử dụng AI có trách nhiệm.*

- *Mã bên thứ ba:* Clipper2 1.5.4 (Boost Software License 1.0) cho phép phình, tổng Minkowski và phép
  toán đa giác [27]; nlohmann/json 3.12.0 (MIT) để đọc/ghi JSON [30]. Cả hai không phải bộ máy xếp hình;
  thuật toán xếp, tìm kiếm và kiểm tra do nhóm tự viết, ý tưởng từ sparrow và jagua-rs được cài đặt lại,
  không sao chép mã.
- *Dữ liệu:* 1000 file của Ban Tổ chức chỉ dùng để phát triển và đánh giá, không đưa lên kho mã công
  khai. Bộ ESICUP lấy qua kho sparrow (MIT cho kho; các bài là bộ chuẩn công khai), chỉ để kiểm tra tổng
  quát hoá. Bộ tổng hợp do nhóm tự sinh. Đề tài không thu thập, không xử lý dữ liệu cá nhân.
- *Minh bạch về AI:* công cụ AI được khai báo (mục B2.3); bộ giải không chứa thành phần học máy.
- *Luật thi:* không truy cập mạng khi chạy, không nhận diện file test, không tinh chỉnh theo từng file.
- *Mã có sẵn (Điều 9.2):* kho mã vòng loại được công khai trước 9:00 ngày 26/12/2026 và khai báo là mã có
  sẵn; theo cách hiểu của nhóm, phần này không được tính điểm sáng tạo và kỹ thuật ở chung kết.

<!-- src: THIRD_PARTY.md; docs/REFERENCES.md (no code copied); docs/AI_USAGE.md; docs/SPEC.md §9; README.md (training data not in repo) -->

**Nội dung 6. Kế hoạch vòng chung kết: kế thừa và mở rộng** (9:00 26/12 – 11:00 27/12/2026)

*Mục tiêu nội dung.* Tạo kho mã mới, kế thừa sản phẩm vòng loại có khai báo và phát triển thêm theo đề
được công bố, vẫn đạt M1 và M3 (M6).

*Phương pháp.* Vì phần mã có sẵn không được tính điểm, đóng góp của nhóm ở chung kết nằm ở phần *mới*.
Kiến trúc hiện có cho phép dành gần như toàn bộ thời gian cho phần này nhờ bốn đặc điểm:

1. *Ranh giới bằng tệp JSON và dòng lệnh:* bộ giải, checker, công cụ đánh giá và giao diện thử chỉ trao
   đổi qua tệp, nên thay một thành phần không ảnh hưởng thành phần khác.
2. *Lớp hợp lệ tách khỏi lớp tối ưu* (Cơ chế 1): luật hình học mới chỉ tác động tới lớp hình học và
   checker.
3. *Sửa checker trước, sửa bộ giải sau:* mọi bản thử được đánh giá theo luật mới ngay từ đầu.
4. *Công cụ đánh giá hàng loạt và giao diện thử có sẵn* phục vụ đo đạc và trình diễn.

Toàn bộ mã của phần mở rộng được viết trong thời gian chung kết; trước 26/12, nhóm chỉ phân tích kịch bản
và diễn tập quy trình.

*Bảng 6. Kịch bản mở rộng đã phân tích (giả định; đề thật có thể khác).*

| Kịch bản | Điểm cần sửa | Vì sao chi phí thấp |
|---|---|---|
| Đổi khổ tấm, khe cắt, số loại mảnh | Tham số đầu vào | Đã chạy trên khổ tấm khác (bộ tổng hợp, ESICUP) |
| Canh sợi (chỉ xoay 0°/180°) | Tập góc | Danh mục đã có chính sách "hướng đầu vào + {0°, 180°}" |
| Tối thiểu chiều dài sơ đồ cho tỉ lệ cỡ cho trước (cách làm phổ biến ở Việt Nam [18]) | Điều kiện dừng của giai đoạn 2 | Giai đoạn 2 vốn là bộ co dải (cơ chế 2) |
| Nhiều cỡ trong một sơ đồ (ví dụ 1S2M1L) | Gán nhãn bộ theo từng cỡ | "Bộ chỉ là nhãn" vẫn đúng cho từng cỡ; tìm theo nhiều chiều cần nghiên cứu thêm |
| Vùng lỗi vải, vùng cấm | Vật cản cố định trong lưới va chạm và vùng NFP; validator | Phép thử va chạm đã coi mảnh khác là vật cản |
| Công cụ cho người dùng nhà máy | Giao diện | Giao diện thử đã chạy bộ giải và hiển thị sơ đồ |

*Bảng 7. Rủi ro và biện pháp.*

| Rủi ro | Khả năng | Ảnh hưởng | Biện pháp |
|---|---|---|---|
| Đề mở rộng đổi luật hình học (lật mảnh, khe khác, vùng cấm) | TB | Cao | Sửa checker trước; lớp hình học tách riêng; validator chặn lời giải sai; giữ đường chạy cũ làm dự phòng |
| Không kịp hoàn thành phần mở rộng | TB | Cao | Mốc theo giờ, mỗi mốc có bản chạy được và hợp lệ; tính năng mới chỉ bật khi qua checker và đánh giá |
| Bộ test ẩn có đường viền khác | TB | TB–Cao | Bộ tổng hợp 9 họ, ESICUP; góc dự phòng, giới hạn đỉnh NFP, chứng minh "không vừa"; không tinh chỉnh theo file |
| Máy chấm chậm hơn hoặc đo thời gian khác | Thấp–TB | Cao | Luồng canh giờ; tham số thời gian và số luồng; lời giải hợp lệ luôn sẵn; chừa 20 s |
| Sai số số học, lỗi thư viện | Thấp | Cao | Biên 0,001 mm, validator 1,0001 mm, bỏ bộ vi phạm; checker độc lập |
| Kế thừa mã không đúng Điều 9.2 | Thấp | Cao | Công khai trước 26/12 và khai báo; kho mới tạo sau khi công bố đề, ghi rõ phần kế thừa |
| Sai sót trong mã do công cụ AI sinh | TB | TB | Mọi thay đổi qua kiểm thử, checker và A/B; nhóm hiểu và trình bày được từng thuật toán |

*Bảng 8. Phân công (nhóm điền).*

| Thành viên | Vai trò | Nội dung phụ trách |
|---|---|---|
| `[...]` (nhóm trưởng) | `[...]` | `[...]` |
| `[...]` | `[...]` | `[...]` |
| `[...]` | `[...]` | `[...]` |

*Bảng 9. Tiến độ.*

| Thời gian | Công việc | Kết quả cần đạt |
|---|---|---|
| 17–19/12/2026 | Chạy lại toàn bộ 1000 file bằng phiên bản hiện tại ở cấu hình mặc định 100 s; rà soát số liệu | 100 % hợp lệ; số liệu B3 cùng một phiên bản |
| 20/12/2026 (trước 23:59) | Hoàn thiện và nộp thuyết minh | Hồ sơ đủ mục A, B1–B6 |
| 21–25/12/2026 | Công khai kho mã, khai báo mã có sẵn; diễn tập khởi tạo kho mới (build, checker, đánh giá); phân tích kịch bản ở Bảng 6; chuẩn bị hình và slide | Kho mã công khai trước 26/12; khởi tạo kho mới và chạy được bộ giải trong ≤ 30 phút |
| 26/12, 9:00–11:00 | Một người tạo kho mới và kế thừa bộ giải có khai báo; cả nhóm đọc đề, cập nhật checker và dữ liệu thử theo luật mới, chốt phạm vi | Bản kế thừa chạy được, qua checker; checker mới |
| 26/12, 11:00 – 27/12, 1:00 | Phát triển phần mở rộng: lớp hình học và hợp lệ trước, lớp tối ưu sau | Cứ 3–4 giờ có một bản chạy được và hợp lệ |
| 27/12, 1:00–7:00 | Đánh giá hàng loạt, A/B, sửa lỗi | 100 % hợp lệ trên dữ liệu thử; số liệu cho trình diễn |
| 27/12, 7:00–11:00 | Trình diễn, slide, cập nhật khai báo AI và bên thứ ba; nộp | Sản phẩm và bài thuyết trình |

### B6. Sản phẩm của đề tài

*Bảng 10. Sản phẩm.*

| Sản phẩm | Mô tả | Chỉ tiêu đánh giá | Trạng thái |
|---|---|---|---|
| 01 bộ giải giác sơ đồ | C++17, chạy dòng lệnh trên máy tính thường, vào/ra JSON; chế độ một luồng để tái lập | M1–M5 (100 % hợp lệ; n/ub_gap ≥ 0,826; ≤ 100 s; tái lập từng byte) | Đã có |
| 01 checker độc lập | Tái hiện luật chấm: phép xoay + dời, khe cắt, nằm trong tấm, đủ bộ | Khớp ví dụ của đề và mọi ca lỗi tự dựng | Đã có |
| 01 bộ công cụ đánh giá | Chạy hàng loạt, A/B, sinh dữ liệu tổng hợp từ mô tả đề, chuyển đổi bộ ESICUP, vẽ sơ đồ | Sinh lại được mọi số liệu trong hồ sơ | Đã có |
| 01 giao diện thử | Web chạy cục bộ: tải đầu vào, chạy bộ giải, theo dõi tiến trình, xem sơ đồ và kết quả kiểm tra | Chạy trên dữ liệu thật; dùng để trình diễn | Đã có bản thử |
| 01 báo cáo kỹ thuật | Thiết kế thuật toán, kết quả 1000 file, các nghiên cứu ở Bảng 4, thuyết minh này | Mỗi số liệu ghi nguồn và điều kiện đo | Cập nhật trước 20/12 |
| 01 kho mã công khai | Mã nguồn, hướng dẫn build/chạy, khai báo bên thứ ba và AI: `[đường dẫn kho mã]` | Công khai trước 26/12/2026; người ngoài build và chạy được | Kế hoạch |
| 01 sản phẩm mở rộng ở chung kết | Kế thừa có khai báo, phát triển thêm theo đề công bố | Đạt M1, M3 trên luật mới; trình diễn được | Kế hoạch 26–27/12 |
| 01 bản thảo bài báo khoa học sinh viên | Cơ chế bảo đảm khe cắt và quy đổi "số bộ" sang "chiều dài dải", kèm số liệu | Gửi một hội nghị sinh viên cấp trường trở lên | Dự kiến sau cuộc thi |

<!-- Đường dẫn kho mã: bản nháp cũ (S1.md) ghi https://github.com/dpvinh30092005/ithackathon2026-fabric-nesting; chỉ điền khi kho đã công khai, để tránh liên kết chết. -->
