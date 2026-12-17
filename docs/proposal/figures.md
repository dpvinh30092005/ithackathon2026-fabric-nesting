# Hình cho thuyết minh (Mẫu S1) / Proposal figures

Tạo bằng `python tools/proposal/make_figures.py --run runs/20261208-221345_full1000 --run-p1 runs/20261209-021502_full1000_p1 --out docs/proposal/img --lang all` ngày 2026-12-16. Mỗi hình có hai bản: tiếng Việt (`docs/proposal/img/vi/`) và tiếng Anh (`docs/proposal/img/en/`), cùng dữ liệu, cùng bố cục; chú thích dưới đây ghi cả hai thứ tiếng (vi trước, en sau). Mọi số và mọi hình đều tính từ dữ liệu của dự án (đầu ra bộ giải, CSV benchmark, hình học đầu vào, git log); không có hình vẽ tay hay ảnh sinh bằng AI.

- Lần chạy đầy đủ: `runs/20261208-221345_full1000` (tham số: `--all --jobs 4 --label full1000 -- --threads 4`), 1000 file, hợp lệ 1000.
- Lần chạy chỉ giai đoạn 1: `runs/20261209-021502_full1000_p1` (tham số: `--all --jobs 8 --label full1000_p1 -- --threads 2 --phase1-only`), 1000 file, hợp lệ 1000.
- Đầu vào: `data/raw/train`; hình va chạm: `build/nest.exe --dump-shapes`.

## fig01_problem

![fig01_problem (vi)](img/vi/fig01_problem.png)

![fig01_problem (en)](img/en/fig01_problem.png)

**Chú thích (vi).** Bài toán trên một file huấn luyện thật (set_000892). (a) Các loại mảnh của một bộ, vẽ đúng tỉ lệ; nét đứt là bao lồi, cho thấy mảnh lõm. (b) Đề cho xoay góc bất kỳ nhưng không lật; bộ giải dùng cho mỗi biến thể một tập góc hữu hạn (in4, in2, hull4, mbr4, thêm góc dự phòng khi mảnh không vừa tấm). Hình vẽ mảnh piece1 ở đúng các góc (so với hướng đầu vào) mà lời giải dùng; lời giải này đến từ biến thể 0 (in4: hướng đầu vào + k·90°). (c) Tấm vải 6000 × 1500 mm với 19 bộ hoàn chỉnh do bộ giải xếp.

**Caption (en).** The problem on a real training file (set_000892). (a) The piece types of one set, drawn to scale; dashed lines are convex hulls, which show the concave pieces. (b) Pieces may be rotated by any angle but not flipped; for each variant the solver uses a finite angle set (in4, in2, hull4, mbr4, plus fallback angles when a piece does not fit the sheet). Piece piece1 is drawn at exactly the angles (relative to its input orientation) used in the solution, which comes from variant 0 (in4: input orientation + k·90°). (c) The 6000 × 1500 mm fabric sheet with 19 complete sets placed by the solver.

**Nguồn dữ liệu.**

- data/raw/train/set_000892.json
- runs/20261208-221345_full1000/out/set_000892.json
- runs/20261208-221345_full1000/results.csv

**Số liệu chính.**

- 8 loại mảnh, 19 mảnh/bộ, A_bộ = 375534 mm²; mảnh lõm: 6/8 loại
- n = 19, ub_gap = 23, n/ub_gap = 0,8261, tận dụng 79,28 %
- góc xoay dùng trong lời giải (mọi loại mảnh, so với hướng đầu vào): 0,0°, 90,0°, 180,0°, 270,0°; biến thể 0 = in4
- chính sách góc (solver/src/geom/polygon.hpp, place/portfolio.cpp): in4 = đầu vào + k·90°, in2 = đầu vào + {0°, 180°}, hull4 = cạnh dài nhất của bao lồi nằm ngang + k·90°, mbr4 = cạnh dài của hình chữ nhật bao nhỏ nhất nằm ngang + k·90°; góc dự phòng khi không góc nào vừa tấm (ALGO §14.14); giai đoạn 2 giữ tập góc của biến thể xuất phát (xoay liên tục --free-rot tắt mặc định)

**Quy tắc chọn.** File có n/ub_gap gần trung vị của lần chạy nhất (trung vị 0,8261); hoà thì tận dụng gần trung vị nhất (79,34 %), rồi theo tên file. Panel (b): loại mảnh có nhiều góc xoay khác nhau nhất trong lời giải (làm tròn 0,1°), hoà thì diện tích lớn hơn, rồi theo id; vẽ tối đa 4 góc. Mảnh lõm: diện tích/diện tích bao lồi < 0,995.

## fig02_gap_guarantee

![fig02_gap_guarantee (vi)](img/vi/fig02_gap_guarantee.png)

![fig02_gap_guarantee (en)](img/en/fig02_gap_guarantee.png)

**Chú thích (vi).** Bảo đảm khe cắt trên một mảnh thật: hình va chạm mà bộ giải dùng (cam) luôn bao ngoài offset chính xác 0,5 mm (xanh, nét đứt). (b) Ở góc lồi, đường gấp khúc miter nằm ngoài cung tròn; (c) phép rút gọn chỉ thêm diện tích. Khoảng cách nhỏ nhất từ mảnh gốc tới hình va chạm là 0,5013 mm ≥ 0,5 mm.

**Caption (en).** Cutting-gap guarantee on a real piece: the collision shape used by the solver (orange) always contains the exact 0.5 mm offset (blue, dashed). (b) At a convex corner the miter polyline lies outside the circular arc; (c) the simplification only adds area. The minimum distance from the original piece to the collision shape is 0.5013 mm ≥ 0.5 mm.

**Nguồn dữ liệu.**

- data/raw/train/set_000892.json
- `build/nest.exe data/raw/train/set_000892.json --dump-shapes <tmp>` (orig, col = colShape của solver/src/io/problem.cpp)
- shapely buffer(0,5, quad_segs=512) cho offset chính xác

**Số liệu chính.**

- loại mảnh piece2: 76 đỉnh gốc → 19 đỉnh hình va chạm; diện tích tăng 1,51 % so với mảnh gốc
- khoảng cách nhỏ nhất biên gốc → biên hình va chạm: 0,501339 mm (offset 0,501 mm)
- diện tích offset chính xác 0,5 mm nằm ngoài hình va chạm: 0 mm²
- góc lồi nhọn nhất: đổi hướng 90,2°; tại (c) hình va chạm nằm ngoài offset chính xác 1,332 mm (do rút gọn)

**Quy tắc chọn.** Cùng file với Hình 1. Loại mảnh đa giác có điểm trên biên hình va chạm nằm xa offset chính xác 0,5 mm nhất (biên lấy mẫu mỗi 0,05 mm); (b) phóng to ±1,6 mm quanh góc lồi nhọn nhất (góc đổi hướng lớn nhất) của mảnh đó; (c) phóng to quanh điểm xa nhất cách đỉnh (b) hơn 5 mm.

## fig03_architecture

![fig03_architecture (vi)](img/vi/fig03_architecture.png)

![fig03_architecture (en)](img/en/fig03_architecture.png)

**Chú thích (vi).** Kiến trúc bộ giải: tiền xử lý hình học có bảo đảm khe cắt, giai đoạn 1 xếp dựng bằng 16 biến thể NFP-BLF song song, giai đoạn 2 thêm từng bộ bằng co dải và GLS đa luồng. Mọi lời giải đều qua validator chặt (khe ≥ 1,0001 mm trên hình gốc) trước khi được ghi ra.

**Caption (en).** Solver architecture: geometric preprocessing with a guaranteed cutting gap, Phase 1 construction with 16 parallel NFP-BLF variants, and Phase 2 adding one set at a time by strip shrinking and multi-threaded GLS. Every solution passes the strict validator (gap ≥ 1.0001 mm on the original shapes) before it is written.

**Nguồn dữ liệu.**

- solver/src/main.cpp (timeLimit, phase1Cap, reserve, publish/publishStrict)
- solver/src/place/portfolio.hpp (kNumVariants)
- solver/src/io/problem.hpp (kColDelta, kSimplifyFrac)
- solver/src/validate/validate.* (ngưỡng khe)
- docs/ALGO.md §2–§6

**Số liệu chính.**

- 16 biến thể giai đoạn 1; giai đoạn 1 tối đa 12 s; --time mặc định 100 s, dự phòng 2,5 s; tối đa 16 luồng
- phình 0,501 mm, ngân sách rút gọn 0,25 %, validator khe ≥ 1,0001 mm

**Quy tắc chọn.** Sơ đồ vẽ bằng matplotlib; các hằng số đọc trực tiếp từ mã nguồn khi chạy script.

## fig04_phase2_gain

![fig04_phase2_gain (vi)](img/vi/fig04_phase2_gain.png)

![fig04_phase2_gain (en)](img/en/fig04_phase2_gain.png)

**Chú thích (vi).** Cùng một file (set_000554): lời giải chỉ có giai đoạn 1 (18 bộ) và lời giải đầy đủ (19 bộ). Giai đoạn 2 nén các mảnh sát nhau hơn để có chỗ cho thêm bộ, vẫn giữ khe cắt ≥ 1 mm.

**Caption (en).** The same file (set_000554): the Phase-1-only solution (18 sets) and the full solution (19 sets). Phase 2 packs the pieces more tightly to make room for another set, still keeping the cutting gap ≥ 1 mm.

**Nguồn dữ liệu.**

- runs/20261209-021502_full1000_p1/out/set_000554.json
- runs/20261208-221345_full1000/out/set_000554.json
- runs/20261209-021502_full1000_p1/results.csv
- runs/20261208-221345_full1000/results.csv

**Số liệu chính.**

- giai đoạn 1: n = 18, tận dụng 75,64 %; đầy đủ: n = 19, tận dụng 79,85 %; ub_gap = 23, n/ub_gap 0,783 → 0,826

**Quy tắc chọn.** Trong các file mà lần chạy đầy đủ có n lớn hơn lần chạy chỉ giai đoạn 1 ít nhất 1 bộ (467 file, không tính file của Hình 1): file có n/ub_gap (lần chạy đầy đủ) gần trung vị của cả lần chạy nhất (0,8261); hoà thì tận dụng gần trung vị nhất, rồi theo tên file.

## fig05_results_1000

![fig05_results_1000 (vi)](img/vi/fig05_results_1000.png)

![fig05_results_1000 (en)](img/en/fig05_results_1000.png)

**Chú thích (vi).** Kết quả trên 1000 file huấn luyện. (a) Giai đoạn 2 dịch cả phân bố n/ub_gap sang phải (trung bình 0,801 → 0,826). (b) Giai đoạn 2 thêm ít nhất một bộ ở 468 file và không làm mất bộ nào.

**Caption (en).** Results on 1000 training files. (a) Phase 2 shifts the whole n/ub_gap distribution to the right (mean 0.801 → 0.826). (b) Phase 2 adds at least one set in 468 files and never loses a set.

**Nguồn dữ liệu.**

- runs/20261208-221345_full1000/results.csv
- runs/20261209-021502_full1000_p1/results.csv

**Số liệu chính.**

- n/ub_gap trung bình: chỉ giai đoạn 1 0,8015, đầy đủ 0,8261; trung vị 0,8000 → 0,8261
- số bộ thêm (n − solver_n0 (cùng lần chạy)): 0: 532, +1: 437, +2: 27, ≥ +3: 4; âm: 0
- tổng số bộ: 17871 → 18374; file không hợp lệ: 0 (đầy đủ), 0 (giai đoạn 1)

**Quy tắc chọn.** Tất cả file hợp lệ có trong cả hai lần chạy; bin rộng 0,02.

## fig06_min_gap

![fig06_min_gap (vi)](img/vi/fig06_min_gap.png)

![fig06_min_gap (en)](img/en/fig06_min_gap.png)

**Chú thích (vi).** Kiểm chứng tính hợp lệ: với từng lời giải trong 1000 file, khoảng cách nhỏ nhất giữa hai mảnh bất kỳ, tính lại độc lập từ toạ độ đầu ra. Giá trị nhỏ nhất là 1,0029 mm; không file nào dưới 1 mm.

**Caption (en).** Validity check: for each solution of the 1000 files, the minimum distance between any two pieces, recomputed independently from the output coordinates. The smallest value is 1.0029 mm; no file is below 1 mm.

**Nguồn dữ liệu.**

- runs/20261208-221345_full1000/out/*.json
- data/raw/train/*.json
- docs/proposal/img/fig06_min_gap.csv (cache, tạo lại khi đầu ra đổi)

**Số liệu chính.**

- nhỏ nhất 1,002892 mm (set_000804.json, cặp 10/piece5 – 13/piece5); trung vị 1,0058 mm; p99 1,0060 mm; số file < 1 mm: 0
- khoảng cách mảnh–mép tấm nhỏ nhất: 0,000000 mm (đề cho phép chạm mép, ≥ −1e-6)
- số mảnh đã đo: 434285

**Quy tắc chọn.** Mọi file của lần chạy. Khoảng cách chính xác GEOS (shapely.distance) giữa mọi cặp mảnh có hộp bao cách nhau ≤ 25 mm (STRtree); hình tròn: khoảng cách tâm trừ bán kính.

## fig07_waste_split

![fig07_waste_split (vi)](img/vi/fig07_waste_split.png)

![fig07_waste_split (en)](img/en/fig07_waste_split.png)

**Chú thích (vi).** Phần vải thừa đi đâu: 12,5 % là phần dư không thể dùng do số bộ phải nguyên, 7,7 % là diện tích bắt buộc của khe cắt 1 mm, còn 79,8 % là khoảng trống xếp — phần duy nhất thuật toán còn có thể giảm.

**Caption (en).** Where the wasted fabric goes: 12.5% is the remainder that no layout can use because the number of sets is whole, 7.7% is the area the 1 mm cutting gap requires, and 79.8% is packing gaps — the only part an algorithm can still reduce.

**Nguồn dữ liệu.**

- runs/20261208-221345_full1000/results.csv
- research/headroom_features.csv (A_set, a_round = diện tích offset tròn 0,5 mm)
- research/headroom_bound.py, research/headroom_bound.out (đối chiếu)
- docs/ALGO.md §14.15

**Số liệu chính.**

- phần dư 233,8·10⁶ mm² (12,5 %), khe cắt 143,3·10⁶ (7,7 %), khoảng trống 1494,3·10⁶ (79,8 %); tổng WA 1871,4·10⁶ mm²
- khớp research/headroom_bound.out (# run full1000): [12.5, 7.7, 79.8] %

**Quy tắc chọn.** Tính lại theo đúng công thức của research/headroom_bound.py: n_ub = ⌊L·W/A_bộ⌋, n_area = ⌊L·W/A_phình⌋; phần dư = L·W − n_ub·A_bộ, khe cắt = (n_ub − n_area)·A_bộ, khoảng trống = (n_area − n)·A_bộ.

## fig08_time_budget

![fig08_time_budget (vi)](img/vi/fig08_time_budget.png)

![fig08_time_budget (en)](img/en/fig08_time_budget.png)

**Chú thích (vi).** n/ub_gap trung bình theo thời gian chạy, đọc từ nhật ký của bộ giải: một lần chạy với giới hạn T giây dừng giai đoạn 2 ở T − 2,5 s, nên giá trị tại vạch đứt chính là kết quả của --time T trên cùng quỹ đạo tìm kiếm. Phần lớn số bộ thêm được đến trong 20 giây đầu. Mốc 100 s không có trong lần chạy này.

**Caption (en).** Mean n/ub_gap over run time, read from the solver logs: a run with a limit of T seconds stops Phase 2 at T − 2.5 s, so the value at a dashed line is the result of --time T on the same search trajectory. Most of the added sets arrive within the first 20 seconds. The 100 s budget is not covered by this run.

**Nguồn dữ liệu.**

- runs/20261208-221345_full1000/out/*.log (dòng `nest: phase2 N=.. by worker .. at t=..` và dòng tóm tắt n0)
- runs/20261208-221345_full1000/results.csv
- docs/ALGO.md §14.6 (cùng phương pháp cắt quỹ đạo)

**Số liệu chính.**

- sau giai đoạn 1: 0,8015 (17871 bộ)
- --time 20 (cắt tại 17,5 s): n/ub_gap 0,8205, 18273 bộ, diện tích các bộ đã xếp 7080,1·10⁶ mm²
- --time 60 (cắt tại 57,5 s): n/ub_gap 0,8261, 18374 bộ, diện tích các bộ đã xếp 7128,6·10⁶ mm²
- số file mà n cuối từ nhật ký ≠ n trong CSV: 0

**Quy tắc chọn.** Mọi file của lần chạy (1000). Mốc T được vẽ khi T − 2,5 s ≤ thời gian chạy trung vị của lần chạy (57,5 s). n tại thời điểm t = max(n₀, mọi N đã công bố trước t); n₀ coi như có từ t = 0 (giai đoạn 1 xong trong ≤ 12 s).

## fig09_gallery

![fig09_gallery (vi)](img/vi/fig09_gallery.png)

![fig09_gallery (en)](img/en/fig09_gallery.png)

**Chú thích (vi).** Ba sơ đồ thật của bộ giải, từ file có n/ub_gap thấp nhất, trung vị và cao nhất trong lần chạy 1000 file. Mỗi màu là một bộ; mọi sơ đồ đều hợp lệ theo checker.

**Caption (en).** Three real layouts produced by the solver, from the files with the lowest, median and highest n/ub_gap in the 1000-file run. Each colour is one set; every layout passes the checker.

**Nguồn dữ liệu.**

- runs/20261208-221345_full1000/out/set_000659.json
- runs/20261208-221345_full1000/out/set_000892.json
- runs/20261208-221345_full1000/out/set_000130.json
- runs/20261208-221345_full1000/results.csv

**Số liệu chính.**

- set_000659: n = 5, ub_gap = 7, n/ub_gap = 0,7143, tận dụng 67,98 %
- set_000892: n = 19, ub_gap = 23, n/ub_gap = 0,8261, tận dụng 79,28 %
- set_000130: n = 38, ub_gap = 41, n/ub_gap = 0,9268, tận dụng 88,61 %

**Quy tắc chọn.** Thấp nhất: n/ub_gap nhỏ nhất, hoà thì tận dụng thấp nhất; cao nhất: n/ub_gap lớn nhất, hoà thì tận dụng cao nhất; trung vị: như Hình 1. Cuối cùng theo tên file.

## fig10_timeline

![fig10_timeline (vi)](img/vi/fig10_timeline.png)

![fig10_timeline (en)](img/en/fig10_timeline.png)

**Chú thích (vi).** Tiến độ: các nhóm công việc đã làm từ 8/12 đến 16/12/2026 (theo ngày commit trong git) và các mốc sắp tới theo thể lệ cuộc thi.

**Caption (en).** Timeline: work packages done from 8 to 16 December 2026 (by commit date in git) and the upcoming contest milestones.

**Nguồn dữ liệu.**

- `git log --date=short --format=%ad|%s`
- docs/SPEC.md §9, thể lệ IT Hackathon 2026 (các mốc)

**Số liệu chính.**

- Phân tích dữ liệu, checker: 2 commit, 8/12–8/12
- Hình học, offset, validator: 1 commit, 8/12–8/12
- Giai đoạn 1: danh mục BLF: 1 commit, 8/12–8/12
- Giai đoạn 2: GLS: 2 commit, 8/12–8/12
- Benchmark, giao diện thử: 6 commit, 8/12–12/12
- Nghiên cứu cải tiến: 6 commit, 12/12–16/12
- Thuyết minh, tài liệu: 3 commit, 8/12–12/12

**Quy tắc chọn.** Vạch chia trục = 00:00 của ngày. Mỗi commit vào nhóm đầu tiên có từ khoá khớp tiêu đề (bảng PHASES trong script); thanh = ngày commit đầu → ngày commit cuối của nhóm. Thanh 'đã làm' lấy theo ngày commit, không phải ngày làm thực tế: mã được commit theo đợt, nên các giai đoạn đầu cùng một ngày (8/12). Mốc theo thể lệ; chung kết 09:00 26/12 – 11:00 27/12 (Điều 8), các mốc một ngày vẽ ở giữa ngày.
