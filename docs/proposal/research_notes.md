# Ghi chú nghiên cứu cho thuyết minh S1

Tra cứu ngày 16/12/2026, dùng để viết lại `S1.md`. Không lặp lại các tài liệu đã có trong
`docs/REFERENCES.md`.

Ký hiệu độ tin cậy:

- **[V]**: đã mở trang, mã nguồn hoặc bản ghi API và thấy đúng nội dung.
- **[M]**: chỉ kiểm tra được metadata (DOI qua Crossref, mã arXiv qua arXiv API), chưa đọc nội dung.
- **[U]**: chưa kiểm chứng, chỉ thấy trong đoạn trích của kết quả tìm kiếm hoặc nguồn thứ cấp.
- **[Đ]**: nhận định riêng của nhóm, rút ra từ các nguồn bên cạnh. Không được trình bày như một sự
  thật đã được công bố.

Trích dẫn nguyên văn đều ngắn hơn 15 từ. Mọi DOI dưới đây đều phân giải được qua Crossref, trừ khi
có ghi chú khác.

---

## 0. Mười phát hiện hữu ích nhất

1. **Mẫu S1 chính là mẫu thuyết minh đề tài NCKH sinh viên của Trường ĐH Quốc tế (ĐHQG-HCM)**, mã
   đề tài dạng SV202x. Mỗi mục B1–B6 trong mẫu có sẵn câu hướng dẫn (trích ở §1.2). Bám đúng các câu
   này là cách chắc nhất để không bị trừ điểm vì "thiếu ý" [P1, V].
2. **jagua-rs và sparrow đã hỗ trợ khoảng cách tối thiểu giữa các mảnh** (`min_item_separation`).
   Tính năng này có trong jagua-rs từ năm 2025 và được đưa vào dữ liệu đầu vào ở bản 1.0.0
   (01/10/2026). Vì vậy câu trong S1 B1 "sparrow viết cho bài toán khác (không khe cắt…)" đã **lỗi
   thời** và cần sửa [L4, L5, V]. Điểm khác biệt còn đứng được nằm ở cách làm: jagua-rs phình mảnh
   bằng phép buffer bo tròn, mỗi đoạn xấp xỉ 0,1 rad, rồi lưu toạ độ dạng `f32`; mã nguồn không nêu
   bảo đảm tập bao ngoài [L4, V; Đ].
3. **Thí nghiệm của sparrow không dùng khe cắt**, chạy 20 phút với 3 luồng mỗi lần. Bài báo viết
   rằng khoảng cách tối thiểu là tính năng jagua-rs "hỗ trợ sẵn" nhưng không báo cáo kết quả nào có
   dùng nó [L1, V].
4. **Quy mô bộ dữ liệu chuẩn.** Các bộ dữ liệu học thuật có 12–99 mảnh, lớn nhất là SHIRTS với 99
   mảnh. Mười bộ thực tế mới của sparrow có 47–161 mảnh. Đề thi có 180–1428 mảnh và cho 2 phút [L2,
   V, nhóm tự đếm từ JSON].
5. **Học máy/RL cho nesting chưa thay được tìm kiếm.**
   - Lehuger & Henon-Just (2026) nhỉnh hơn sparrow ở bài 4 đa giác nhưng còn "khoảng cách rõ" ở bài
     8 đa giác [L8, V].
   - GFPack++ (ICCV 2025) không bảo đảm hết chồng lấn: chỉ 96,3 % lời giải khả thi trên một bộ dữ
     liệu, và chỉ so với SVGnest [L7, V].

   Đây là căn cứ để lập luận "mức độ ứng dụng AI phù hợp" cho tiêu chí Kỹ thuật & AI.
6. **Vải chiếm hơn 50 % chi phí sản xuất may.** Nguyên văn: "fabric usually occupies more than 50% of
   the total manufacturing cost" (Wong & Leung 2008, IJPE) [F1, V].
7. **Hao hụt vải ở khâu cắt.**
   - Khoảng 15 % vải cắt bị mất do rập và sơ đồ (Carrico et al. 2022, có trích nguồn gốc) [F4, V].
   - 12 % vật liệu may mặc toàn cầu hao ở khâu sản xuất, gồm vải vụn tại nhà máy (Ellen MacArthur
     Foundation 2017) [F3, V].
8. **Có số liệu thực đo ở Việt Nam.** Một nghiên cứu của ĐH Công nghiệp Hà Nội (2020) giác sơ đồ áo
   sơ mi 1S2M1L bằng Lectra, khổ 145 cm:
   - vải trơn đạt 85,15 % hữu ích;
   - vải kẻ và caro chỉ đạt 70,13–79,04 %, tức hao 20–30 %.

   Nghiên cứu cũng cho thấy thực tế ngành là cố định tỉ lệ cỡ rồi tìm sơ đồ ngắn nhất [F8, V].
9. **Dệt may Việt Nam.**
   - Xuất khẩu năm 2025 khoảng 46 tỷ USD, tăng 5,6 % [F9, V].
   - Năm 2026 ước khoảng 48 tỷ USD; 10 tháng đạt 39,84 tỷ USD (VITAS, 30/11/2026) [F10, V].
   - Doanh nghiệp may Việt Nam phổ biến dùng Gerber AccuMark, Lectra Diamino và Optitex; khâu ghép
     sơ đồ thường làm thủ công [F12, V].
   - Công ty Sông Hồng chạy 360 sơ đồ/ngày bằng Lectra Flex Offer [F13, V].
10. **Nghiên cứu Việt Nam về giác sơ đồ rất mỏng.** Chỉ tìm được:
    - máy cắt vải dùng Deepnest (ĐH Cần Thơ 2023);
    - phần mềm ghép sơ đồ Cut-Garment (ĐH Công Thương TP.HCM 2025);
    - xếp hình bất quy tắc cho dập kim loại (ĐHQG-HCM 2008).

    Không thấy công trình trong nước nào dùng NFP hoặc tìm kiếm cục bộ cho sơ đồ may [F12, F15, F16;
    "không thấy" là Đ].

---

## 1. Cấu trúc thuyết minh

### 1.1 Nguồn đã dùng

| ID | Nguồn | Dùng cho | |
|---|---|---|---|
| P1 | Trường ĐH Quốc tế – ĐHQG-HCM, *Mẫu S1 – Thuyết minh đề tài KH&CN* (đề tài SV, mã SV202x), bản Google Docs: https://docs.google.com/document/d/1B8FrH7IioW7ChTiSci42WPV084X0wbs0 | Câu hướng dẫn chính thức của từng mục; mục A7 gắn thành viên với nội dung; mục B7 kinh phí theo TT 03/2023/TT-BTC và TT 02/2023/TT-BKHCN | V |
| P2 | Đại học Huế, QĐ 157/QĐ-ĐHH ngày 16/02/2022, Phụ lục: Mẫu 2 (thuyết minh SV), Mẫu 3 (phản biện), Mẫu 4 (phiếu đánh giá có điểm): https://qldh.hueuni.edu.vn/data/kyso/2022/2/157_QD_DHH_Phuluc1.pdf | Thang điểm hội đồng NCKH SV ở Việt Nam; tách tổng quan "Trên thế giới / Ở Việt Nam"; mẫu bảng tiến độ | V |
| P3 | UIT (ĐHQG-HCM), mẫu LaTeX thuyết minh NCKH SV (MMLAB@UIT): https://www.overleaf.com/latex/templates/uit-hcm-svnckh/ppzmtqbqdvhz | Mỗi nội dung có "Phương pháp" và "Kết quả dự kiến" | V |
| P4 | NSF PAPPG 24-1, Ch. II.D.2.d (Project Description): https://www.nsf.gov/policies/pappg/24-1/ch-2-proposal-preparation | Mục tiêu, quan hệ với hiểu biết hiện có, "how they will know if they succeed" | V |
| P5 | NSF PAPPG 24-1, Ch. III.A.2 (5 yếu tố chấm): https://www.nsf.gov/policies/pappg/24-1/ch-3-proposal-processing-review | Chấm theo "creative, original…", kế hoạch "well-reasoned, well-organized", "mechanism to assess success" | V |
| P6 | RVO (đầu mối quốc gia Horizon Europe của Hà Lan), *Annotated Template RIA/IA Part B*, v5.0, 04/04/2025: https://www.rvo.nl/sites/default/files/2025-04/HE%20Annotated%20Template%20RIA-IA%20%20%28version%205.0%29%204-4-2025%20FINAL.pdf | Mục tiêu SMART; bảng "Aspect / State-of-the-art / Ambition"; Gantt, PERT; bảng WP, deliverable, milestone, rủi ro; các lỗi hay bị chê | V |
| P7 | DARPA, *Heilmeier Catechism*: https://www.darpa.mil/about/heilmeier-catechism | 8 câu hỏi khung cho B2/B5 | V |
| P8 | S. Finger (CMU, 4/2015), *Advice on Writing Proposals to NSF*: https://www.cs.cmu.edu/~sfinger/advice/advice.html | Phần tổng quan, lỗi hay gặp, kế hoạch có mốc | V |
| P9 | UNC Writing Center, *Grant Proposals (or Give Me the Money!)*: https://writingcenter.unc.edu/tips-and-tools/grant-proposals-or-give-me-the-money/ | Tổng quan phải chọn lọc và có phê bình; tiến độ; lỗi hay gặp | V |
| P10 | Devpost, *How to win a hackathon: advice from 5 seasoned judges* (không ghi ngày): https://info.devpost.com/blog/hackathon-judging-tips | Giám khảo hackathon thưởng gì, phạt gì | V |
| P11 | Devpost, *Understanding hackathon submission and judging criteria* (không ghi ngày): https://info.devpost.com/blog/understanding-hackathon-submission-and-judging-criteria | Tiêu chí điển hình: technological implementation, potential impact, quality of idea… | V |

**Thang điểm tham khảo của hội đồng Việt Nam** [P2, Mẫu 4, V]. Đây là thang điểm của Đại học Huế,
không phải của IU hay BTC. Dùng để biết hội đồng NCKH SV thường cân nặng nhẹ ra sao. Tổng 100 điểm:

| Tiêu chí | Điểm |
|---|---|
| Tổng quan | 10 |
| Tính cấp thiết | 15 |
| Mục tiêu | 10 |
| Đối tượng và phạm vi | 10 |
| Phương pháp | 10 |
| Nội dung và tiến độ | 15 |
| Sản phẩm | 15 |
| Hiệu quả | 10 |
| Kinh phí | 5 |

Thuyết minh được duyệt khi tổng điểm ≥ 50 **và không tiêu chí nào dưới 50 % điểm tối đa**. Hệ quả:
không được bỏ trống mục nào [P2, V].

Mẫu S1 không có mục riêng "Đối tượng và phạm vi". Nhóm nên viết 2–3 câu về đối tượng và phạm vi ở
đầu B5.1 [Đ, suy từ P2].

### 1.2 Khuyến nghị cho từng mục

Mỗi mục gồm bốn phần: câu hướng dẫn của mẫu, khung đề xuất, bảng/hình nên có, và lỗi hay bị trừ.

#### B1. Tổng quan tình hình nghiên cứu trong, ngoài nước

**Hướng dẫn của mẫu** [P1, V]. Đánh giá tình hình trong và ngoài nước. Phân tích các kết quả mới
nhất. Nêu khác biệt về trình độ giữa trong nước và thế giới, những vấn đề đã giải quyết, và
"cần nêu rõ những vấn đề còn tồn tại". Mẫu của Đại học Huế tách hai tiểu mục "Trên thế giới" và
"Ở Việt Nam" [P2, V].

**Khung đề xuất:**

1. Bài toán và vì sao quan trọng: một đoạn kèm 2–3 số liệu (F1, F4, F9).
2. Thế giới: chia theo dòng phương pháp, không theo từng bài báo [P9: "selective and critical"].
   Có bốn dòng: hình học NFP, xếp dựng BLF, tìm kiếm cục bộ/GLS (sparrow), và học máy/RL (L7–L12).
   Với mỗi dòng, nêu đã giải quyết được gì và còn hạn chế gì.
3. Trong nước:
   - phần mềm CAD thương mại (F12, F13);
   - nghiên cứu ở các trường (F8, F15, F16, F12).
4. **Bảng so sánh công trình liên quan.** Cột: khe cắt (có/không, có bảo đảm không), mục tiêu (chiều
   dài hay số bộ), số mảnh, thời gian chạy, mã mở, xoay tự do. P6 gợi ý bảng "Aspect /
   State-of-the-art / Ambition" để hội đồng "quickly discern" nhóm có nắm hiện trạng không [V].
5. Vấn đề còn tồn tại: đánh số, mỗi vấn đề gắn ít nhất một nguồn. Các vấn đề này dẫn thẳng sang B2.

**Lỗi hay bị trừ:**

- Viết như bài tổng quan khoa học, liệt kê dài. P6 nhắc đây "not a review article" và khuyên không
  liệt kê dài [V].
- Bỏ sót tài liệu quan trọng, khiến người đọc thấy nhóm "naive" [P8, V].
- Chê bai công trình khác [P8, V].
- Thiếu phần trong nước. Cả P1 và P2 đều yêu cầu phần này.

**Điều 15:** phần này dựng mốc cho *Tính sáng tạo* (20 điểm) và cho thấy hiểu biết kỹ thuật trong
*Kỹ thuật & AI* (25 điểm).

#### B2. Ý tưởng khoa học, tính cấp thiết và tính mới

**Hướng dẫn của mẫu** [P1, V]. Chỉ ra hạn chế cụ thể, nêu hướng giải quyết mới, luận giải mục tiêu và
tính cấp thiết, rồi nêu lợi ích "đối với ngành, đối với tổ chức chủ trì, đối với xã hội".

**Khung đề xuất:**

1. Ý tưởng trong 1–2 câu, không dùng thuật ngữ. Đây là câu hỏi 1 của Heilmeier [P7, V].
2. Bảng hai cột: hạn chế (lấy từ cuối B1) và cách đề tài giải quyết [P1].
3. Tính mới: mỗi điểm mới gồm *khẳng định + bằng chứng chưa ai làm + cơ chế khác biệt*. P6 viết:
   "Describing aspects as novel does not demonstrate novelty" [V]. Xem §3 cho từng điểm.
4. Tính cấp thiết: số liệu ngành (F1, F3/F4, F8, F9).
5. Lợi ích chia theo ba đối tượng như câu chữ của mẫu: ngành may; IU; xã hội (giảm rác thải dệt
   may).

**Hình nên có:** sơ đồ kiến trúc hai lớp (lớp an toàn hình học và lớp tối ưu). P6 khuyến khích dùng
hình và bảng, và nhắc hình phải đọc được khi in đen trắng [V].

**Lỗi hay bị trừ:**

- Tuyên bố "mới" mà không chứng minh [P6].
- Hứa quá sức trong thời gian hiện có [P6, P9].
- Ý tưởng trông như "làm chỉ để nộp bài" [P10, V].

**Điều 15:** *Tính sáng tạo* (20 điểm) và *Khả thi & giá trị ứng dụng* (20 điểm).

#### B3. Kết quả nghiên cứu sơ khởi

**Hướng dẫn của mẫu** [P1, V]: "nếu có thì trình bày kết quả và kỹ thuật sử dụng".

**Khung đề xuất:**

1. Những gì đã có: các sản phẩm chạy được.
2. Điều kiện thí nghiệm: dữ liệu, máy, thời gian, số luồng, seed. Viết rõ để người khác tái lập
   được.
3. Một bảng kết quả chính, gồm số bộ n, n/cận trên, tỉ lệ hợp lệ và thời gian, có so với một mốc
   (giai đoạn 1 so với giai đoạn 1+2).
4. Một biểu đồ, ví dụ phân bố n/ub_gap hoặc số bộ theo thời gian, và một hình sơ đồ minh hoạ.
5. Cách kiểm chứng: checker, validator, tái lập.
6. Quyết định rút ra từ kết quả: vì sao chọn thuật toán này. Phần này nối sang B5.

NSF chấm việc kế hoạch có "mechanism to assess success" [P5, V]. Giám khảo hackathon muốn thấy "real
code and functionality" [P10, V].

**Lỗi hay bị trừ:**

- Số liệu thiếu điều kiện đo. P6 xếp "vague (lack of appropriate measurements/parameters)" vào nhóm
  bị chê nhiều nhất [V].
- Chỉ nói "tốt" mà không có mốc so sánh.
- Hình không đọc được khi in đen trắng [P6].

**Điều 15:** *Sản phẩm & demo* (15), *Kỹ thuật & AI* (25), *Khả thi* (20).

#### B4. Tài liệu tham khảo

**Hướng dẫn của mẫu** [P1, V]: ghi tên công trình, tác giả, nơi và năm công bố; "chỉ nêu những danh
mục đã được trích dẫn trong thuyết minh này".

**Khuyến nghị:**

- Dùng một kiểu trích dẫn số thống nhất và ghi DOI hoặc mã arXiv.
- Thêm 1–3 nguồn trong nước (F8, F12, F15).
- Mọi số [k] trong B1–B5 phải có trong B4, và ngược lại.
- Chỉ trích nguồn then chốt (P6: "only cite crucial references"). Trích nguồn ngoài lề có thể làm hồ
  sơ bị chuyển nhầm người phản biện [P8, V].

**Lỗi hay bị trừ:** có tài liệu không được trích; trích nguồn chưa kiểm chứng; thiếu năm hoặc nơi
công bố.

#### B5. Kế hoạch và phương pháp nghiên cứu

**B5.1 Mục tiêu.**

*Hướng dẫn của mẫu* [P1, V]: "mục tiêu khoa học/công nghệ… và mức độ giải quyết".

*Khuyến nghị:*

- Một mục tiêu tổng và 3–5 mục tiêu cụ thể theo SMART. Không lẫn mục tiêu với hoạt động [P6, V].
- Nói rõ "làm sao biết đã thành công" [P4, V]. Đây cũng là câu 8 của Heilmeier: các "kỳ thi" giữa
  kỳ và cuối kỳ [P7, V].
- Bảng nên có: *Mục tiêu | Chỉ số đo | Hiện đạt | Đích | Cách đo*.

**B5.2 Nội dung 1..k.**

*Hướng dẫn của mẫu* [P1, V]. Mỗi nội dung có "Mục tiêu nội dung" bám theo mục tiêu chung, và
"Phương pháp" gồm: mô tả chi tiết; quy trình chọn mẫu và thu thập số liệu; **lý giải việc lựa chọn**.
Mẫu của UIT thêm "Kết quả dự kiến" cho từng nội dung [P3, V].

*Khuyến nghị:* mỗi nội dung kết thúc bằng ba phần:

- *Kết quả dự kiến*, gắn với một sản phẩm ở B6;
- *Vì sao chọn phương pháp này thay vì phương án khác*;
- *Cách đo*.

*Bảng và hình nên có:*

- Sơ đồ luồng hoặc PERT cho thấy các nội dung nối nhau [P6, V].
- Gantt hoặc bảng tiến độ. Mẫu Huế dùng cột *Nội dung | Sản phẩm | Thời gian | Người thực hiện*
  [P2, V].
- **Bảng rủi ro**: *rủi ro | khả năng | mức độ | biện pháp*. P6 định nghĩa rủi ro theo khả năng xảy
  ra và mức độ nghiêm trọng (thấp/trung bình/cao) và dặn không nêu chung chung [V]. Rủi ro của đề tài
  này đã rõ: bộ test ẩn có hình dạng khác, máy chấm chậm hơn, sai số làm tròn.
- Bảng phân công thành viên theo nội dung. Mẫu yêu cầu điều này ở mục A7 [P1, V].

**Lỗi hay bị trừ:**

- Không lý giải vì sao chọn phương pháp. Đây là ý mẫu ghi rõ là bắt buộc.
- Kế hoạch không có mốc. P8 khuyên chia mốc theo từng đợt; với đề tài này nên chia theo tuần.
- Rủi ro chung chung [P6].
- Không nêu tuân thủ thể lệ và việc dùng AI.

**Điều 15:**

- *Khả thi* (20): kế hoạch và rủi ro.
- *Kỹ thuật & AI* (25): lý giải lựa chọn phương pháp.
- *AI có trách nhiệm & tuân thủ* (10): khai báo AI, giấy phép, không tinh chỉnh theo từng file.
- *Thuyết trình* (10): hình kiến trúc dùng lại được làm slide.

#### B6. Sản phẩm của đề tài

**Hướng dẫn của mẫu** [P1, V]: ghi sản phẩm đã đăng ký. Ví dụ trong mẫu là "01 bài báo toàn văn tại
Hội nghị sinh viên cấp trường trở lên". Mẫu Huế tách "Loại sản phẩm" và "Địa chỉ ứng dụng" [P2, V].

**Khuyến nghị:** dùng bảng *Sản phẩm | Loại | Chỉ tiêu chất lượng đo được | Nơi công bố hoặc ứng dụng |
Thời điểm*. Bảng này tương ứng với danh sách deliverable 3.1c của P6 [V]. Nên có ít nhất một sản phẩm
khoa học, ví dụ bài báo hội nghị SV, vì ví dụ của mẫu IU nêu đúng loại này.

**Lỗi hay bị trừ:**

- Sản phẩm không có chỉ tiêu đo được.
- Sản phẩm không khớp với mục tiêu ở B5.1.
- Đường dẫn demo không truy cập được. Devpost ghi đây là lỗi phổ biến [P11, V].

**Điều 15:** *Sản phẩm & demo* (15) và *Giá trị ứng dụng* (20).

### 1.3 Đối chiếu tiêu chí Điều 15 với mục trong thuyết minh (Đ)

| Tiêu chí (điểm) | Mục mang bằng chứng chính | Bằng chứng nên có |
|---|---|---|
| Tính sáng tạo (20) | B1 (bảng so sánh), B2 (tính mới) | Mỗi điểm mới có nguồn chứng minh "chưa có" (§3) |
| Kỹ thuật & AI (25) | B2, B3, B5.2 | Lý do chọn phương pháp; lập luận "AI phù hợp" (L7, L8); kết quả có kiểm chứng |
| Khả thi & giá trị ứng dụng (20) | B2 (cấp thiết), B3, B5 (tiến độ, rủi ro) | Số liệu ngành F1–F13; bảng rủi ro; thời gian chạy dưới giới hạn |
| Sản phẩm & demo (15) | B3, B6 | Bảng sản phẩm có chỉ tiêu; hình sơ đồ; kho mã |
| Thuyết trình (10) | B2 (hình kiến trúc) | Hình và bảng dùng lại làm slide |
| AI có trách nhiệm & tuân thủ (10) | B5.2 Nội dung 5, B6 | Khai báo công cụ AI; THIRD_PARTY; không truy cập mạng khi chạy |

Giám khảo hackathon phạt bài **dồn sức vào một tiêu chí mà bỏ các tiêu chí còn lại** [P10, V].
Mỗi dòng trong bảng trên vì vậy cần ít nhất một bằng chứng.

### 1.4 Danh sách lỗi hay bị chê

- Không theo đúng mẫu, đổi thứ tự mục, bỏ ý được yêu cầu [P6, P9, P11].
- Mơ hồ, lặp ý, thiếu thông tin cụ thể. Đây là ba lời chê nhiều nhất trong Horizon Europe [P6].
- Lỗi cẩu thả do sửa phút chót [P6]; định dạng hỏng [P8].
- Tuyên bố mới mà không chứng minh; hứa quá sức [P6, P9].
- Tổng quan liệt kê mà không phê bình; bỏ sót tài liệu chính; chê bai người khác [P8, P9].
- Có một tiêu chí dưới 50 % điểm tối đa sẽ bị loại dù tổng điểm cao [P2].
- Mơ hồ, demo bóng bẩy nhưng ít thực chất; ý tưởng có vẻ chỉ để dự thi [P10].

---

## 2. Số liệu cho lập luận

### 2.1 Chi phí vải, hiệu suất sơ đồ và hao hụt khi cắt

| ID | Số liệu | Nguồn | |
|---|---|---|---|
| F1 | Vải chiếm **hơn 50 %** tổng chi phí sản xuất. Nguyên văn: "fabric usually occupies more than 50% of the total manufacturing cost" | W. K. Wong, S. Y. S. Leung, *Genetic optimization of fabric utilization in apparel manufacturing*, Int. J. Production Economics 114(1):376–387, 2008, doi:10.1016/j.ijpe.2008.02.012 (tóm tắt trên RePEc: https://ideas.repec.org/a/eee/proeco/v114y2008i1p376-387.html) | V |
| F2 | Chi phí vải là thành phần chính, nên mục tiêu được quy về tối thiểu tổng chiều dài vải | R. M'Hallah, A. Bouziri, *Heuristics for the combined cut order planning two-dimensional layout problem in the apparel industry*, ITOR 23(1-2):321–353, doi:10.1111/itor.12104 | metadata M; nội dung U |
| F3 | Dòng vật liệu may mặc toàn cầu năm 2015 là 53 triệu tấn. **12 % hao ở khâu sản xuất**; chú thích 3 ghi khoản này gồm "factory offcuts and overstock liquidation" | Ellen MacArthur Foundation, *A New Textiles Economy: Redesigning Fashion's Future – Summary of Findings*, 2017, Hình 3, tr. 20: https://content.ellenmacarthurfoundation.org/m/7f818b40f06e1afd/original/Summary-of-findings-A-New-Textiles-Economy.pdf | V |
| F4 | Nguyên văn: "15 percent of cut fabric is lost due to patterns and markers". Bài này trích Gwilt & Rissanen 2011 và Townsend & Mills 2013 (doi:10.1080/17543266.2013.793746, M) | M. Carrico et al., *An Inquiry into Gradable Zero-Waste Apparel Design*, Sustainability 14(1):452, 2022, doi:10.3390/su14010452 | V |
| F5 | Hiệu suất sơ đồ thường trong khoảng ~50–90 %, phần lớn ca thực tế ở 60–85 % (bài không dẫn nguồn cho con số này). Vải hao "10–20% of total production costs" (dẫn Vilumsone-Nemes 2023, doi:10.2478/ftee-2023-0029, M) | A. Tzotzis et al., *Neuro-Fuzzy Framework with CAD-Based Descriptors for Predicting Fabric Utilization Efficiency*, Eng 6(12):368, 2025, doi:10.3390/eng6120368 | V |
| F6 | Hao hụt khi cắt 15–25 % theo nhiều báo cáo | I. Vilumsone-Nemes, V. Kaplan, D. Belakova, *Potentialities of Reducing Textile Waste in the Manufacturing of Garments from Striped Fabrics*, FTEE 28(6):58–63, 2020, doi:10.5604/01.3001.0014.3799 | metadata M; con số U (máy chủ từ chối kết nối) |
| F7 | Ca váy mùa hè: hiệu suất sơ đồ ban đầu khoảng 68,6 % | E. Enes, Ş. Kipöz, J. Cleaner Production 248:119221, 2020, doi:10.1016/j.jclepro.2019.119221, trích lại qua F5 | M; con số là thứ cấp |
| F8 | **Số liệu Việt Nam.** Sơ đồ áo sơ mi nam 1S2M1L, giác bằng Lectra MarkerMaking V6R2, 55 sơ đồ. Khổ 145 cm: vải trơn 85,15 % hữu ích (hao 14,85 %); vải kẻ và caro 70,13–79,04 % (hao tới 29,87 %). Sơ đồ ở đây cố định tỉ lệ cỡ và tối thiểu chiều dài | Nguyễn Thị Thơm, Lê Thị Huệ, Vũ Thị Thư, Lê Thị Hải, Mạc Thị Phương, Phạm Thị Huyền, *Nghiên cứu ảnh hưởng của bề mặt vải đến định mức vải may áo sơ mi nam*, Tập san SV NCKH (ĐH Công nghiệp Hà Nội) số 10.2020, tr. 200–201: https://khcn.haui.edu.vn/media/30/uffile-upload-no-title30801.pdf | V (tập san SV, chưa bình duyệt độc lập) |

Gợi ý câu cho B2 [Đ]: "Vải chiếm hơn một nửa chi phí sản xuất [F1] và khoảng 15 % vải bị bỏ đi ngay
khâu cắt [F4]. Ở Việt Nam, một khảo sát sơ đồ áo sơ mi cho hiệu suất 70–85 % tuỳ loại vải [F8]. Vì
vậy mỗi điểm phần trăm hiệu suất sơ đồ tăng thêm là tiết kiệm trực tiếp."

### 2.2 Ngành dệt may Việt Nam

| ID | Số liệu | Nguồn | |
|---|---|---|---|
| F9 | Xuất khẩu dệt may năm 2025 ước **46 tỷ USD, tăng 5,6 %** so với 2024 (họp báo VITAS 25/11/2025) | Báo Nhân Dân, 25/11/2025: https://nhandan.vn/ocop/xuat-khau-det-may-nam-2025-uoc-dat-46-ty-usd-post925678.html | V |
| F9b | Năm 2025 điều chỉnh lên khoảng 46,2 tỷ USD (VITAS, 3/2026) | Đoạn trích kết quả tìm kiếm | U |
| F10 | Năm 2026 ước **48 tỷ USD, tăng khoảng 3,9 %**; 10 tháng đạt 39,84 tỷ USD (tổng kết VITAS 30/11/2026) | Báo Đầu tư Chứng khoán, đăng lại trên Trung tâm WTO-VCCI ngày 02/12/2026: https://trungtamwto.vn/tin-tuc/34104-xuat-khau-det-may-nam-2026-se-can-dich-48-ty-usd | V |
| F11 | Khoảng 3.000 doanh nghiệp FDI trong ngành, chiếm 56,8 % lao động (Tổng thư ký VITAS Trương Văn Cẩm) | Báo Đầu tư, 27/08/2025, đăng lại trên VCCI: https://vcci.com.vn/en/news/da-den-luc-lam-moi-nganh-cong-nghiep-det-may | V |
| F11b | Tổng lao động toàn ngành khoảng 3 (hoặc 3,3) triệu người | Chỉ có đoạn trích báo, chưa mở được nguồn gốc | U |

### 2.3 Phần mềm CAD giác sơ đồ ở Việt Nam

| ID | Nội dung | Nguồn | |
|---|---|---|---|
| F12 | Doanh nghiệp may "thường sử dụng" Gerber AccuMark, Lectra Diamino, Optitex. Khâu ghép sơ đồ (lập kế hoạch) thường làm thủ công. Garment SD (Lê Công Nghiệp, 1998) được nhắc là phần mềm hạch toán bàn cắt duy nhất của Việt Nam. Bài báo trình bày phần mềm Cut-Garment viết bằng VB6 | Nguyễn Hữu Trí, Nguyễn Thị Tú Trinh, *Thiết kế phần mềm ghép sơ đồ phục vụ việc giác sơ đồ, tính định mức nguyên phụ liệu và lập lệnh cắt trong công nghệ may*, Tạp chí KH ĐH Công Thương 25(4):80–93, 2025, doi:10.62985/j.huit_ojs.vol25.no4.333 | V |
| F13 | Công ty CP May Sông Hồng dùng **Lectra Flex Offer** (giác sơ đồ tự động trên đám mây) và máy cắt Vector; xử lý 360 sơ đồ/ngày. Không có số liệu tiết kiệm định lượng (case study của hãng, sửa ngày 04/10/2024) | https://lectra.com/en/library/how-song-hong-beat-the-odds-with-automated-cloud-nesting-and-marker-making | V (nguồn của nhà cung cấp) |
| F14 | Việt Tiến tự nhận là doanh nghiệp trong nước đầu tiên dùng AccuMark, có 32 giấy phép. Lectra mở công ty con tại Việt Nam tháng 7/2016 | Case study của Gerber và FashionNetwork, chỉ thấy đoạn trích | U |

### 2.4 Nghiên cứu ở Việt Nam về giác sơ đồ và xếp hình

| ID | Công trình | |
|---|---|---|
| F15 | Ngô Quốc Vinh, Phạm Thành Tâm, Phạm Phương Tùng, Nguyễn Quốc Chí, *Thiết kế và phát triển máy cắt vải tự động*, Tạp chí KH ĐH Cần Thơ 59(4):50–56, 2023, doi:10.22144/ctujos.2023.159. Máy cắt dao rung; sơ đồ dựng bằng Deepnest (NFP và GA, mã nguồn mở); không có số liệu hiệu suất sơ đồ | V |
| F16 | Trần Trung Anh Dũng, Trần Đăng Bổng, Phạm Ngọc Tuấn, *Optimal strip layout of irregular shapes by die stamping them from metal sheet*, Tạp chí Phát triển KH&CN (ĐHQG-HCM) 11(3):79–87, 2008: https://std.vnuhcmjournal.com.vn/index.php/stdj/article/view/2623. Mục tiêu nêu rõ "maximizing the number of shapes" từ tấm kim loại. Trang tạp chí ghi DOI 10.32508/stdj.v11i3.2623 nhưng DOI này **không phân giải** (doi.org trả 404 ngày 16/12/2026) | V (tóm tắt) |
| — | F12 dẫn thêm một đề tài của Nguyễn Trọng Quyền dùng giải thuật di truyền cho kế hoạch cắt | U (thứ cấp) |
| — | Không tìm thấy luận văn hay bài báo bình duyệt nào ở Việt Nam dùng NFP, BLF hay GLS để giác sơ đồ may, cũng không thấy khảo sát tỉ lệ doanh nghiệp dùng CAD. Kết luận này chỉ dựa trên các lượt tìm kiếm đã làm | not found (Đ) |

### 2.5 Tài liệu nesting mới (2023–2026) không có trong REFERENCES.md

| ID | Công trình | Điểm dùng để định vị đề tài | |
|---|---|---|---|
| L1 | sparrow, arXiv:2509.13329 **v4 (06/10/2026)** | Mỗi lần chạy **20 phút, 3 luồng** (Ryzen 9 7950X), lấy 100 lần chạy. Dùng 13 bộ học thuật và 10 bộ thực tế mới GARDEYN0–9; GARDEYN0–3 là sơ đồ ngành thời trang lấy qua Lectra (Lallier et al. 2022). Bài báo nhận xét SWIM, SHIRTS, TROUSERS chỉ đại diện ngành may. **Không dùng khoảng cách tối thiểu** trong thí nghiệm; bài báo ghi khoảng cách tối thiểu là tính năng jagua-rs hỗ trợ sẵn | V |
| L2 | Số mảnh trong các bộ chuẩn, nhóm tự đếm tổng `demand` trong JSON của OR-Datasets và của kho sparrow | Albano 24, Blaz1 28, Dagli 30, Fu 12, Jakobs1/2 25, Mao 20, Marques 24, Shapes0/1 43, **Shirts 99**, Swim 48, Trousers 64. GARDEYN0–9: 50, 50, 50, 100, 80, 80, **161**, 160, 112, 47 | V (đếm từ https://github.com/Oscar-Oliveira/OR-Datasets/tree/master/Cutting-and-Packing/2D-Irregular và https://github.com/JeroenGar/sparrow/tree/main/data/input) |
| L3 | ESICUP là "EURO Special Interest Group on Cutting and Packing". Bộ dữ liệu đã chuyển sang https://github.com/ESICUP/datasets | Tên đúng để gọi bộ chuẩn trong B1 | V (https://www.euro-online.org/websites/esicup/data-sets/) |
| L4 | **Mã jagua-rs** (commit 15/12/2026) | `min_item_separation`: mảnh được phình và vật chứa được co một nửa khoảng cách (`jagua-rs/src/io/import.rs`). Phép phình dùng `geo` Buffer với `LineJoin::Round(0.1)` và đưa toạ độ về **`f32`** (`jagua-rs/src/geometry/shape_modification.rs`). Lịch sử: PR #10 "separation_distance_refactor" (14/02/2025); dùng geo buffer từ 09/06/2025; bản 1.0.0 (01/10/2026) chuyển tham số vào dữ liệu đầu vào | V (đọc mã) |
| L5 | README của sparrow 0.3.0 (dùng jagua-rs 1.0.0) | "Set `min_item_separation` on the input instance". Thời gian mặc định 600 s, chia 80 % khám phá và 20 % nén | V |
| L6 | Mã SVGnest (`svgnest.js`, commit cuối 11/04/2019) | Khoảng cách giữa mảnh làm bằng Clipper offset `jtRound` với độ lệch cung `curveTolerance` = 0,3 mặc định, mỗi mảnh phình 0,5 × spacing. Mặc định 4 góc xoay | V (đọc mã) |
| L7 | T. Xue et al., *GFPack++*, arXiv:2406.07579v2, ICCV 2025 tr. 18014–18023, doi:10.1109/ICCV51701.2025.01674. Bản trước là GFPack, arXiv:2310.19814 (2023), chỉ tịnh tiến | Bài báo thừa nhận "small overlaps may be observed". Tỉ lệ lời giải khả thi trung bình 96,3 % trên bộ Dental có xoay. Tối đa 200 đa giác. Bộ Garment: 77,04 % trong 10,5 s, so với SVGnest 72,75 % trong 80,21 s. Không so với sparrow | V |
| L8 | A. Lehuger, G. Henon-Just, *Geometry-Aware Reinforcement Learning for 2D Irregular Nesting*, arXiv:2606.10611v3 (2026) | Dùng RL (Polygons Transformer và CORL), so trực tiếp với sparrow: nhỉnh hơn ở bài 4 đa giác, còn "clear scaling gap" ở bài 8 đa giác | V |
| L9 | K. Abdou et al., *Nest smarter, not harder: a hybrid vision-based DRL agent… rotational placement*, J. Intelligent Manufacturing 37(4):1753–1767, doi:10.1007/s10845-025-02620-6 | DRL kết hợp luật. So với một phần mềm nesting mã mở trên dữ liệu tôn tấm: nhanh hơn 97 % và sử dụng vật liệu tốt hơn 11 %. Trên dữ liệu mở: "competitive" và nhanh hơn ít nhất 6 lần | V (tóm tắt qua Crossref) |
| L10 | Z. Yang et al., *Learning Based 2D Irregular Shape Packing*, ACM TOG 42(6), 2023, doi:10.1145/3618348 | Đóng gói UV atlas; mạng nơ-ron gom mảnh thành "siêu mảnh" gần chữ nhật; xử lý hàng trăm mảnh | V (tóm tắt) |
| L11 | A. Lin, H. Park, *Deriving Reduced Waste Clothing Patterns Using Reinforcement Learning*, Sustainability 18(23):11980, 2026, doi:10.3390/su182311980 | RL cắt và xếp lại rập (phương pháp slash) cho 39 sản phẩm. Cách này **sửa rập**, khác với giác sơ đồ trên rập cố định | V (tóm tắt) |
| L12 | A. Barlas, M. Korosteleva, *FittedGenes: Domain-Aware Sewing Pattern Layout Optimization*, arXiv:2611.28022, VMV 2026, doi:10.2312/vmv20261004 | GA cho sơ đồ rập may, có đột biến "hiểu" quần áo (tách mảnh, chỉnh thiết kế mà vẫn giữ form) | V (tóm tắt) |
| L13 | Các tổng quan và phân loại bài toán | A. A. S. Leao et al., *Irregular packing problems: A review of mathematical models*, EJOR 282(3):803–822, 2020, doi:10.1016/j.ejor.2019.04.045. B. Guo et al., *Two-dimensional irregular packing problems: A review*, Front. Mech. Eng. 8:966691, 2022, doi:10.3389/fmech.2022.966691. G. Wäscher, H. Haußner, H. Schumann, *An improved typology of cutting and packing problems*, EJOR 183(3):1109–1130, 2007, doi:10.1016/j.ejor.2005.12.047 | M |
| L14 | A. K. Sato et al., *Raster penetration map applied to the irregular packing problem* (ROMA, đối chứng của sparrow), EJOR 279(2):657–671, 2019, doi:10.1016/j.ejor.2019.06.008 | Đối chứng mạnh trước sparrow | M |
| L15 | N. Giovenali, G. Bruno, P. Chiabert, *Comparative Evaluation of Irregular Shape Strip-Packing Algorithms*, CCIS tr. 115–127, 2025, doi:10.1007/978-3-031-80760-2_7 | Theo đoạn trích, kết quả chỉ được báo cáo trên ít bộ dữ liệu và không thuật toán nào vượt trội tất cả | metadata M; nội dung U |
| L16 | J. Fang et al., *A reinforcement learning algorithm for two-dimensional irregular packing problems*, ACAI 2021, doi:10.1145/3508546.3508614 | Một trong các bài RL sớm cho nesting | M |

**Lập luận "mức độ ứng dụng AI phù hợp"** cho tiêu chí Kỹ thuật & AI [Đ, dựa trên L7–L9]. Các phương
pháp học hiện nay:

- hoặc không bảo đảm hết chồng lấn (L7);
- hoặc mới cạnh tranh được ở quy mô 4–8 đa giác (L8);
- hoặc chỉ so với đối chứng yếu như SVGnest hay một phần mềm mã mở (L7, L9).

Với đề có hàng trăm đến hàng nghìn mảnh, nơi một vi phạm là mất toàn bộ điểm, đặt mô hình học vào
vòng quyết định tính hợp lệ là không phù hợp. Có hai chỗ dùng AI hợp lý:

1. Công cụ AI hỗ trợ phát triển, có khai báo.
2. Hướng mở rộng: học cách chọn vùng lân cận (như GeoNest, đã có trong REFERENCES.md) bên trong
   khung tìm kiếm vẫn giữ validator.

---

## 3. Khoảng trống cho "tính mới"

Mỗi điểm gồm ba phần: điều nhóm làm, điều công trình hiện có đã làm hoặc chưa làm (có nguồn), và
cách nói an toàn.

**G1. Khe cắt có bảo đảm ở mức chứng minh.**

- *Hiện có:* khoảng cách tối thiểu **đã được hỗ trợ** trong jagua-rs/sparrow (L4, L5), SVGnest (L6)
  và phần mềm CAD thương mại (buffer/gap, U).
  - jagua-rs phình bằng buffer bo tròn với bước 0,1 rad rồi lưu `f32` (L4).
  - SVGnest dùng `jtRound` với độ lệch cung 0,3 đơn vị (L6).
  - Thí nghiệm công bố của sparrow không dùng khoảng cách (L1).
  - GFPack++ còn chồng lấn nhỏ (L7).
- *Nhận định của nhóm [Đ]:*
  - Cung bo tròn được xấp xỉ bằng các dây cung có đỉnh nằm trên cung. Khi đó đa giác xấp xỉ nằm
    *bên trong* phép phình đúng, nên khe thật có thể hụt tới r(1−cos(θ/2)). Với θ = 0,1 rad và
    r = 0,5 mm, mức hụt ≈ 0,0006 mm.
  - Nhóm chưa kiểm tra mã `geo`/`i_overlay` để xác nhận đỉnh nằm trên cung.
  - Riêng sai số `f32` ở toạ độ khoảng 6000 mm đã ≈ 0,0005 mm (một ulp). Con số này lớn hơn sai số
    10⁻⁶ mm của checker.
- *Cách nói an toàn:* "Các bộ giải mở hiện có hỗ trợ khoảng cách bằng phép phình xấp xỉ. Theo những
  gì nhóm đã đọc, chưa có công trình nào công bố bảo đảm hình phình *chứa* phép phình chính xác
  (đa giác ngoại tiếp) kèm một validator độc lập trên hình gốc."
- **Không** viết "các công trình khác không xử lý khe cắt".

**G2. Mục tiêu là số bộ hoàn chỉnh trên tấm cố định, không phải chiều dài nhỏ nhất.**

- *Hiện có:*
  - sparrow và các bộ chuẩn ESICUP là strip packing, tối thiểu chiều dài (L1).
  - Cut order planning trong ngành may cũng tối thiểu chiều dài vải (F2).
  - Thực tế ở Việt Nam là cố định tỉ lệ cỡ (1S2M1L) rồi đo chiều dài sơ đồ (F8).
  - Một bài trong nước tối đa *số mảnh* khi dập kim loại, không xét theo bộ (F16).
  - Phân loại của Wäscher et al. (L13, M) là khung để gọi tên biến thể "tối đa đầu ra trên một vật
    chứa".
- *Nhận định của nhóm [Đ]:* không tìm thấy bài nào về nesting đa giác bất quy tắc với ràng buộc
  "chỉ tính bộ đủ mảnh". Đây là kết luận dựa trên các lượt tìm kiếm, nên viết "chưa thấy", không
  viết "chưa có".

**G3. Quy mô và thời gian.**

- *Hiện có:*
  - Bộ học thuật lớn nhất 99 mảnh; bộ thực tế mới của sparrow lớn nhất 161 mảnh (L2).
  - sparrow chạy 20 phút với 3 luồng (L1).
  - Các phương pháp học: 4–8 đa giác (L8), tối đa 200 đa giác nhưng có chồng lấn (L7).
- *Đề tài:* 180–1428 mảnh mỗi tấm, 2 phút. Đây là so sánh trực tiếp bằng số, nhóm tự đếm.

**G4. Không nên nhận làm điểm mới.**

- "Mã nguồn mở": sparrow và jagua-rs đã mở mã (L1, L4).
- "Lần đầu dùng GLS cho nesting": đã có trong Umetani 2009 và sparrow.

**G5. Bối cảnh Việt Nam.** Doanh nghiệp dùng phần mềm nhập khẩu đóng mã (F12, F13). Nghiên cứu trong
nước dừng ở mức dùng Deepnest (F15) hoặc phần mềm lập kế hoạch (F12). Đề tài có thể là bộ giải nesting
mở đầu tiên **có kiểm chứng tính hợp lệ** do sinh viên Việt Nam làm, nhưng câu này là [Đ] và chỉ nên
viết "theo hiểu biết của nhóm".

### 3.1 Câu trong S1.md cần sửa (chỉ ghi lại, chưa sửa file)

1. **B1, vấn đề 4:** câu "phần mềm mã nguồn mở mạnh nhất (sparrow) viết cho bài toán khác (không
   khe cắt…)" sai với L1, L4, L5. Nên viết: sparrow tối thiểu chiều dài; hỗ trợ khoảng cách bằng phép
   phình xấp xỉ trong `f32`; kết quả công bố không dùng khoảng cách.
2. **B1, vấn đề 1:** câu "thường không có khe cắt hoặc xử lý bằng xấp xỉ" đã có nguồn L1, L4, L6.
   Nên dẫn các nguồn này.
3. **B1, vấn đề 2:** câu "20–100 mảnh, hàng chục phút" nên đổi thành "12–99 mảnh (bộ học thuật),
   tới 161 mảnh (bộ thực tế mới); chạy 20 phút với 3 luồng" (L1, L2).
4. **B1, "Trong nước":** đoạn này đang để chỗ trống. Có thể điền bằng F12, F13, F8, F15, F16.
5. **B2, "Vải chiếm phần lớn giá thành":** thêm nguồn F1, F4, F3.

---

## 4. Những gì chưa kiểm chứng hoặc không tìm thấy

- F6: con số 15–25 % và "vải chiếm 50–60 % chi phí" của Vilumsone-Nemes 2020. Máy chủ tạp chí từ chối
  kết nối; chỉ thấy đoạn trích.
- F2: nội dung bài M'Hallah & Bouziri (bài có phí; mới kiểm tra metadata).
- F7: con số 68,6 % của Enes & Kipöz (chỉ có qua F5).
- F9b, F11b: con số 46,2 tỷ USD (3/2026) và tổng lao động 3–3,3 triệu người.
- F14: Việt Tiến là "doanh nghiệp trong nước đầu tiên" dùng AccuMark; ngày Lectra mở công ty con ở
  Việt Nam.
- L15: nội dung bài Giovenali et al. 2025 (bài có phí).
- Tính năng buffer/gap của Gerber AccuMark và Optitex: chỉ thấy tên mục trong đoạn trích tài liệu
  hướng dẫn; trang trợ giúp Optitex chuyển hướng, không mở được.
- Bennell & Oliveira 2008 có bàn về khoảng cách giữa mảnh hay không: bản PDF trả 403.
- Đỉnh của cung bo tròn trong `geo`/`i_overlay` có nằm trên cung (tức đa giác nội tiếp) hay không:
  chưa đọc mã thư viện.
- DOI 10.32508/stdj.v11i3.2623 (F16) không phân giải.
- **Không tìm thấy:**
  - tỉ lệ hao hụt khâu cắt trong bài Niinimäki et al. 2020 (doi:10.1038/s43017-020-0039-9, M; bài
    có phí);
  - phiếu chấm chính thức của IU hoặc BTC cho mẫu S1;
  - khảo sát tỉ lệ doanh nghiệp may Việt Nam dùng CAD;
  - hiệu suất sơ đồ trung bình toàn ngành ở Việt Nam;
  - nghiên cứu bình duyệt ở Việt Nam về NFP hoặc GLS cho sơ đồ may;
  - bài nesting đa giác nào tối đa số *bộ* hoàn chỉnh.
