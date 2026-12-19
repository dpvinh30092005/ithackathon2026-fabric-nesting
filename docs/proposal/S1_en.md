# Form S1 – Research Proposal, IT Hackathon 2026 Qualifying Round

<!-- Bản thuyết minh chính thức, thay cho docs/proposal/S1.md (bản nháp 10/12/2026).
     Quy ước: mọi số liệu có chú thích ẩn "src:" ghi tệp nguồn. Các chỗ [...] do nhóm tự điền.
     Khi chuyển sang Word: giữ nguyên thứ tự mục; các chú thích ẩn không hiển thị. -->

## A. General information

### A1. Team name

`[...]`

### A2. Project title

- **Vietnamese:** Giác sơ đồ cắt vải có bảo đảm khe cắt: tối đa số bộ hoàn chỉnh trên khổ vải cố
  định bằng xếp dựng NFP và tìm kiếm cục bộ có hướng dẫn
- **English:** Gap-guaranteed garment marker making: maximising complete sets on a fixed fabric
  sheet with no-fit-polygon construction and guided local search

### A3. Team leader

Full name: `[...]` · University/Unit: `[...]` · Email: `[...]` · Phone: `[...]`

### A5. Team members

| No. | Full name | University/Unit | Role in the team |
|---|---|---|---|
| 1 | `[...]` | `[...]` | `[...]` |
| 2 | `[...]` | `[...]` | `[...]` |
| 3 | `[...]` | `[...]` | `[...]` |

---

## B. Project description

### B1. Overview of related research in Vietnam and worldwide

**The problem.** Marker making is the step in which pattern pieces are arranged on the fabric before
cutting. The qualifying problem [1] specifies a sheet L × W = 6000 × 1500 mm; a *set* consists of
several piece types, each a polygon (possibly concave) or a circle. Pieces may be rotated by any angle
but not flipped, and any two pieces must be at least 1 mm apart (the *cutting gap*). Let n be the
number of complete sets and A_set the area of one set; the score of each file is the wasted fabric
WA = L·W − n·A_set, so the objective is to maximise n. A single pair of pieces that violates the
cutting gap causes the solution to be scored as 0 sets.

This is an irregular packing (*nesting*) problem, which belongs to the NP-hard class [2]. Across the
1000 training files, a set has 9–40 pieces, a piece has 4–96 vertices and a sheet holds 180–1428 pieces
<!-- src: docs/ALGO.md §1 -->; at this scale only approximate solution is feasible (Figure 1).

![Figure 1. The problem on a training file. (a) The eight piece types of one set, drawn to scale; dashed lines are convex hulls, showing that 6/8 types are concave. (b) Pieces are rotated freely but not flipped; each solver variant uses a finite set of angles. (c) The solver's solution on the 6000 × 1500 mm sheet: 19 complete sets (361 pieces), fabric utilisation 79.3%.](img/en/fig01_problem.png)
<!-- src: docs/proposal/figures.md (fig01): set_000892, 8 loại, 19 mảnh/bộ, 6/8 loại lõm, n = 19, tận dụng 79,28 % -->

**International research.** Research on nesting follows four lines (Table 1). The collision-geometry
line is based on the *no-fit polygon* (NFP), the set of relative positions at which two pieces overlap;
robust NFP construction for concave polygons has been solved [2], [3]. The construction line, typified
by *bottom-left-fill* (BLF), places pieces one at a time in the lowest, left-most free position [4];
the method is fast but greedy, and placed pieces are not reconsidered. The local-search line allows
temporary overlap and then progressively reduces the total overlap [5], [6], commonly by *guided local
search* (GLS) [7], which gradually increases the penalty weights of persistently overlapping pairs in
order to escape local minima; the best current results belong to this line, including the open-source
solver sparrow and the collision library jagua-rs [8], [9]. Machine learning and reinforcement learning
have made progress but have not yet replaced search [10], [11] (Section B2.3).

*Table 1. Comparison of related work (—: not stated in the publication, or not yet verified by the team).*

| Approach | Cutting gap: handled? guaranteed? | Objective | Scale / reported time | Source |
|---|---|---|---|---|
| sparrow + jagua-rs (GLS, open source) | Spacing parameter (since 2025): inflation with an approximated rounded arc, 0.1 rad step, 32-bit floating-point coordinates; no published guarantee; the experiments in the paper use no gap | Minimise strip length | 12–161 pieces; 20 min × 3 threads | [8], [9], [12] |
| SVGnest / Deepnest (NFP + genetic algorithm, open source) | Yes: rounded inflation, default arc tolerance 0.3 units; no published guarantee | Place pieces on a sheet | — | [13], [14] |
| GFPack++ (deep learning, ICCV 2025) | Gap not considered; overlaps remain (96.3% feasible solutions on one dataset) | Utilisation ratio | ≤ 200 polygons | [10] |
| Reinforcement learning (2026) | — | Compared with sparrow; sheet metal | 4–8 polygons [11]; sheet metal [15] | [11], [15] |
| Commercial CAD (Lectra, Gerber, Optitex) | — (closed-source software) | In Vietnam: fixed size ratio, minimise marker length | — | [16]–[18] |
| **This project** | **Yes: collision shape proven to contain the exact offset, plus an independent validator on the original shapes** | **Maximise complete sets on a fixed sheet** | **180–1428 pieces; ≤ 100 s** | B2, B3 |

<!-- src: docs/proposal/research_notes.md L1 (20 phút, 3 luồng, không dùng khe), L2 (12–99; GARDEYN 47–161), L4 (Round(0.1), f32), L5, L6 (jtRound, 0,3), L7 (96,3 %, ≤ 200), L8 (4–8), L9, F8, F12, F13; docs/ALGO.md §1 -->

**Research in Vietnam.** Garment companies commonly use Gerber AccuMark, Lectra Diamino and Optitex,
while cut planning is still largely done by hand [16]. Song Hong Garment Joint Stock Company uses
Lectra's automated marker-making service, which processes 360 markers per day [17]. A survey of shirt
marker making with Lectra reported a marker efficiency of 85.15% for plain fabric but only
70.13–79.04% for striped and checked fabrics [18]. Related domestic studies include a fabric-cutting
machine based on Deepnest [14], marker-assembly software [16] and nesting for metal stamping [19];
within the scope of the survey, no work was found that applies NFPs or local search to garment markers.

**Open problems.** A comparison of the literature with the contest problem reveals five open problems:

- *V1. The cutting gap is not rigorously guaranteed.* Open-source tools use approximate inflation
  [9], [13], and the published sparrow experiments use no gap [8], whereas the contest scores with a
  tolerance of 10⁻⁶ mm and a single violation scores 0 points [1].
- *V2. A different objective.* The contest maximises the *number of complete sets*, whereas benchmarks
  and the garment industry minimise length [8], [18]; the team has found no irregular nesting study
  that maximises the number of complete sets.
- *V3. Scale and time.* Benchmarks have 12–161 pieces and are run for 20 minutes [8], [12]; the contest
  has up to 1428 pieces and 2 minutes per test case [1].
- *V4. Generalisation.* The scoring test set differs from the sample data (circles, up to 256
  vertices, 30 types), and the rules forbid per-file tuning [1].
- *V5. No verifiable open-source tool is available in Vietnam* [14], [16], [17].

### B2. Scientific idea, urgency and novelty

#### B2.1 Core idea

The central idea of the project is to separate the validity condition from the placement problem:
each piece is replaced by a *collision shape* such that, whenever the collision shapes do not
intersect, every cutting gap exceeds 1 mm (Proposition 1), so the placement algorithm need not
consider the cutting gap. The solver has two phases, parallel construction followed by the addition of
one set at a time by shrinking the strip back to 6000 mm, and every solution is re-checked on the
original shapes before it is written (Figure 2).

![Figure 2. Solver architecture. Geometric preprocessing guarantees the cutting gap; Phase 1 performs construction with 16 NFP-BLF variants run in parallel; Phase 2 adds one set at a time by strip shrinking and multi-threaded GLS. Every solution must pass the validator (gap ≥ 1.0001 mm on the original shapes) before it is written.](img/en/fig03_architecture.png)
<!-- src: docs/proposal/figures.md (fig03); solver/src/place/portfolio.hpp (16 biến thể); solver/src/validate/validate.hpp (kGapReq = 1.0001) -->

*Table 2. Problems and how they are addressed.*

| Problem | How it is addressed (mechanism in B2.2) |
|---|---|
| V1 | Collision shape containing the exact offset + independent validator (1, 4) |
| V2 | Reduced to a sequence of questions "Do N sets fit?", reusing strip-shrinking techniques (2) |
| V3 | Guaranteed shape simplification; evaluating only neighbouring pieces; a portfolio run in parallel (1, 3) |
| V4 | General rules only; testing on synthetic data and international benchmarks (3, B3) |
| V5 | Public source code, reproducible numbers (B6) |

#### B2.2 Main mechanisms and theoretical basis

**Mechanism 1. Cutting-gap guarantee through collision shapes.** Let D(δ) denote the disc of radius δ
centred at the origin and ⊕ the Minkowski sum; the *offset* A ⊕ D(δ) of a piece A is the set of points
within distance δ of A. The solver replaces each piece A by a polygon C(A), called its *collision
shape*.

**Proposition 1.** If C(A) ⊇ A ⊕ D(0.501), C(B) ⊇ B ⊕ D(0.501) and C(A) ∩ C(B) = ∅, then
dist(A, B) > 1.002 mm.

*Proof.* Suppose d = dist(A, B) ≤ 1.002 mm. Since A and B are closed and bounded, there exist a ∈ A
and b ∈ B with |a − b| = d. The midpoint m of ab lies at distance d/2 ≤ 0.501 mm from both a and b,
so m ∈ C(A) ∩ C(B), a contradiction. ∎

**Proposition 2.** The collision shape constructed by the solver satisfies C(A) ⊇ A ⊕ D(0.501).

*Proof.* Let δ = 0.501 mm; C(A) is constructed by miter inflation followed by vertex reduction. At a
convex corner, the boundary of the exact offset is a circular arc of radius δ about the vertex; the
miter corner is the intersection of two half-planes whose boundary lines are tangent to the arc, and
therefore contains the whole disc (circumscribed approximation). A corner that is too sharp is
truncated by a line that is also tangent to the arc, so containment is preserved. Each reduction step
replaces a polygon S by S ∪ T, where T is a triangle lying outside S, so S' ⊇ S; by induction, the
final polygon still contains the offset. ∎

Approximating the arc by inscribed chords (with end points on the arc) does not have this property:
the midpoint of a chord subtending an angle φ lies only δ·cos(φ/2) < δ from the vertex, so the gap may
fall short by up to δ(1 − cos(φ/2)). The reduction adds at most 0.25% of area. The rounding error of
the geometry library (0.0001 mm grid, estimated at about 0.0003 mm) is several times smaller than the
0.001 mm padding of each piece. Independently of the two propositions, the validator recomputes the
output coordinates from the original vertices (64-bit floating point), measures exact distances and
requires ≥ 1.0001 mm, which is stricter than the contest's ≥ 1 − 10⁻⁶ mm.

<!-- src: docs/ALGO.md §0, §2 (miter limit 2, Clipper2 scale 1e4, rounding ~0,3 µm, validator 1,0001); solver/src/validate/validate.hpp -->

The measurements are consistent with the two propositions. On a real piece, the minimum distance from
the piece boundary to the collision-shape boundary is 0.5013 mm, and the part of the exact offset lying
outside the collision shape has an area of 0 mm² (Figure 3)
<!-- src: docs/proposal/figures.md (fig02): 0,501339 mm; 0 mm² -->. Over 1000 solutions (434 285
pieces), the smallest independently re-measured gap is 1.0029 mm, consistent with the 1.002 mm bound
(Figure 7)
<!-- src: docs/proposal/figures.md (fig06): 1,002892 mm; 434285 mảnh -->. In 1200 logged runs, the
validator detected no violation
<!-- src: grep "VALIDATOR BUG" runs/20261208-221345_full1000/out/*.log (1000) và runs/20261216-072303_p2c200x100_base_s1/out/*.log (200): 0 dòng -->.

![Figure 3. Cutting-gap guarantee on a real piece. (a) The solver's collision shape (orange) encloses the exact 0.5 mm offset (blue, dashed). (b) At a convex corner, the miter polyline lies outside the circular arc. (c) The simplification only adds area. The minimum distance from the original piece to the collision-shape boundary is 0.5013 mm.](img/en/fig02_gap_guarantee.png)

Validity is therefore ensured by construction rather than by parameter tuning, and the placement
algorithm can be changed without affecting the guarantee. The cost of this approach is small: the
(mandatory) 1 mm gap accounts on average for 1.61% of the set area and the excess of the collision
shape adds only 0.169%, while the reduction lowers the vertex count from 41.4 to 14.0, making collision
tests 3.2 times faster and NFP construction 17 times faster
<!-- src: docs/ALGO.md §1 (1,61 %), §14.15 mục 4 (0,169 %), §0, §7 (41,4 → 14,0; 3,2×; 17×) -->.

**Mechanism 2. Reduction of the set-count objective to a sequence of feasibility problems.** Instead of
searching directly for the largest n, the solver asks in turn "Do N sets fit on the sheet?", with N
increasing from the Phase 1 result. Let q_t be the number of type-t pieces in one set.

**Proposition 3.** Any layout that contains exactly N·q_t pieces of type t, for every t, can be
partitioned into N complete sets.

*Proof.* The sets are identical, so a set is merely a label. Number the copies of type t as
k = 0, 1, …, N·q_t − 1 and assign copy k to set ⌊k/q_t⌋ + 1; each set then receives exactly q_t copies
of each type. ∎

The constraint "no incomplete set" thus reduces to a count constraint, and pieces from different sets
are packed together, filling each other's gaps.

**Proposition 4.** If N sets fit on the sheet, then N − 1 sets also fit; the set of feasible N has the
form {0, 1, …, n\*}, so increasing N one step at a time misses no value.

*Proof.* Removing the pieces of one set from a valid layout creates no new violation, and by
Proposition 3 the remainder consists of N − 1 complete sets. ∎

The question "Do N sets fit?" is equivalent to asking whether the shortest 1500 mm-wide strip that
holds the pieces of N sets has a length of at most 6000 mm, that is, the strip-length minimisation
problem, the most studied form of nesting [5], [6], [8]. The solver reuses the strip-shrinking
technique [8] and stops when the length is ≤ 6000 mm, so advances on this problem carry over to the
set-count objective. The approach is heuristic: failure to shrink the strip to 6000 mm does not prove
that N is infeasible, and optimality is proven only when n reaches the bound ub_gap (Proposition 5).
In the prototype, packing each cluster of sets separately and then repeating it was never better than
packing them together (equal on 4/12 files, worse on 8/12) <!-- src: docs/ALGO.md §0, §7 -->; on 1000
files, this mechanism adds 503 sets compared with construction alone (Section B3).

**Upper bound ub_gap.** Let a_t be a lower bound on the area of the 0.5 mm offset of a type-t piece,
and define
ub_gap = min(⌊L·W / A_set⌋, ⌊(L + 1)(W + 1) / Σ_t q_t·a_t⌋).

**Proposition 5.** Every valid solution satisfies n ≤ ub_gap.

*Proof.* The first term is the area bound. For the second, if a point p lies in the interior of the
0.5 mm offsets of two pieces A and B, then dist(A, B) ≤ dist(p, A) + dist(p, B) < 1 mm; hence, when
every gap is ≥ 1 mm, the offsets have disjoint interiors. They all lie within the sheet enlarged by
0.5 mm on each side, whose area is (L + 1)(W + 1), so n·Σ_t q_t·a_t ≤ (L + 1)(W + 1); since n is an
integer, the floor may be taken. ∎

The solver takes a_t from a rounded offset with *inscribed* arcs, so a_t does not exceed the true
area; here the inscribed approximation errs in the correct direction because a lower bound is required,
in contrast to Proposition 2, which requires a containing set
<!-- src: docs/ALGO.md §1 (Gap-aware upper bound, Orchestrator correction); solver/src/io/problem.cpp (ubGap) -->.
The ratio n/ub_gap is a *conservative* measure (it underestimates the true quality) but is comparable
across files; when n = ub_gap, the solution is optimal and the solver stops early. Because ub_gap
corresponds to a packing density of 100%, a ratio of 1.0 is practically unattainable for garment
patterns.

**Mechanism 3. Construction portfolio and strip shrinking with GLS.** Phase 1 runs many low-cost BLF
variants and keeps the best result instead of tuning a single variant. Because BLF is greedy, the
positions of the first pieces determine the free space available to every later piece, so the result
is highly sensitive to order and angles; on the same file, the densities of the variants differ by
±2–3 percentage points in either direction <!-- src: docs/ALGO.md §4 -->. When no variant clearly
dominates, the maximum over many variants exceeds each individual variant, and since the variants run
in parallel, the wall-clock time hardly increases. On the prototype (32 files), the best single variant
reached n/ub_gap 0.790 and a 6-variant portfolio 0.800 <!-- src: docs/ALGO.md §0, §7 -->; on 1000
files, the strongest variant run alone matches the portfolio's set count on only 847 files and loses
166 sets <!-- src: docs/ALGO.md §14.15 mục 2 -->.

Increasing the number of angles within a single greedy pass gave worse results (0.737 versus 0.788),
because the greedy criterion selects slightly tilted angles, which destroys the interlocking of
garment pieces laid along the grain line
<!-- src: docs/ALGO.md §0, §4 -->; each variant therefore uses ≤ 4 angles, and diversity is provided by
the portfolio. Variants with few angles or with geometry-based angles almost never win on the sample
data (sole winning variant on 2/1000 files) but are retained in case outlines are rotated in the
hidden test set
<!-- src: docs/ALGO.md §14.15 mục 2 (in2/hull4/mbr4 unique winner on 2 files) -->.

Adding sets requires revising earlier decisions, which BLF cannot do. Phase 2 allows pieces to overlap
temporarily, measures the overlap with a penalty function and moves overlapping pieces to positions
with less overlap [5]–[8], with penalty weights that increase for persistently overlapping pairs [7].
Each evaluation of a position considers only neighbouring pieces on a uniform grid, about 3 collision
tests on average, so the cost does not grow with the number of pieces (problem V3)
<!-- src: docs/ALGO.md §13.2, §14.16 (2,7–3,4 phép thử/lần đánh giá) -->. In the Python prototype, this
phase increased density by 2.1–19.4 percentage points over BLF
<!-- src: docs/ALGO.md §0, §7 -->; on 1000 files, mean n/ub_gap rises from 0.8015 to 0.8261 (Figures
5, 6). Phase 1 yields a valid solution within a few seconds, and the remaining time is devoted to
adding sets.

**Mechanism 4. Non-decreasing results and an always-valid output file.**

**Proposition 6.** At every moment, the output file contains a complete valid solution, and the number
of sets in the file does not decrease.

*Proof.* At start-up the solver immediately writes the empty solution, which is valid. Every solution
must pass the validator before it is written: a Phase 1 solution that violates the gap has its
most-violating set removed repeatedly until it is valid (the process always terminates, since removing
every set leaves the empty solution); a Phase 2 solution must be valid as it stands. A solution is
written only if it has more sets than the current file, so by induction the set count does not
decrease. Writing is done to a temporary file that is then renamed over the target, so no partially
written file can exist. ∎

In addition, a watchdog thread stops the program before the deadline
<!-- src: solver/src/main.cpp (publish, publishStrict, Output::writeLocked: tmp + rename); docs/ALGO.md §3, §6 -->.
The experiments are consistent with the proposition: every solution is valid, Phase 2 caused no file to
lose a set and no file exceeded the time limit (Section B3). The rule "one violation scores 0 points"
thus becomes a design principle (accepting one set fewer rather than submitting a solution that risks
being invalid), and the solver remains safe when it is stopped early.

#### B2.3 Choice of method: heuristic search instead of machine learning

The solver belongs to search-based artificial intelligence, is deterministic for a given random seed
and is verifiable. Whether machine learning could be used was tested by the team with data rather than
assumed, through three analyses <!-- src: docs/ALGO.md §14.15 -->.

First, there is no per-file signal to learn. On a 50-file sample, choosing the best configuration for
each file reduces wasted fabric by only 0.28·10⁶ mm² relative to the best fixed configuration, whereas
"choosing" between *identical* runs also reduces it, by 0.39 ± 0.20·10⁶ mm². On 1000 files, knowing in
advance which of two runs to take would reduce wasted fabric by at most 23.95·10⁶ mm² (1.25%), but a
fresh seed recovers that amount as well. The differences therefore reflect noise rather than
structure; the part a model could exploit is estimated at ≈ 0.

Second, a learned selector loses sets. When the winning variant is predicted from 12 features (5-fold
cross-validation), logistic regression reaches an accuracy of 0.408, lower than always predicting the
most frequent class (0.417); using the variant proposed by the selector as Phase 1 loses 171–174 sets
on 1000 files in exchange for about 2 s.

Third, the remaining score lies in packing density, since packing gaps account for most of the wasted
fabric (Figure 4). The median distance to the next set is only 0.6 sets, and each additional 1% of
strip-length compression is estimated to yield one more set on 92/1000 files; this is the part on which
search acts directly.

![Figure 4. Decomposition of the wasted fabric over 1000 files: 12.5% is the remainder due to the integer number of sets, 7.7% is the area required by the 1 mm cutting gap, and 79.8% is packing gaps, the only part that an algorithm can still reduce.](img/en/fig07_waste_split.png)
<!-- src: docs/proposal/figures.md (fig07): 233,8 / 143,3 / 1494,3 ·10⁶ mm², tổng 1871,4·10⁶; docs/ALGO.md §14.15 mục 1–3 (0,28; 0,39 ± 0,20; 23,95 = 1,25 %; 0,408/0,417; 171/174; 0,6 bộ; 92 file / +1 % L) -->

Recent publications report similar findings. GFPack++ still leaves small overlaps (96.3% feasible
solutions) and is compared only with SVGnest [10]; reinforcement learning has so far been competitive
with sparrow only at 4 polygons [11]. In GeoNest [20], most of the gain comes from neighbourhoods built
by fixed rules (+0.73 percentage points), the learned selector adds only 0.14 points, and on the
instances with concave pieces, which are closest to garment patterns, the gain is +0.07 with a
confidence interval that contains 0; this neighbourhood mechanism was tested in Phase 2 and gave no
improvement (Section B3)
<!-- src: docs/proposal/research_notes.md L7, L8; docs/ALGO.md §14.13 (+0,73; GNN +0,87; Gardeyn +0,07 [−0,17; 0,30]) -->.
With thousands of pieces and the rule "one violation scores 0 points", placing a model without
guarantees in the decision loop is not appropriate, and a learned selector brings no improvement; the
solver therefore uses verified optimisation search (metaheuristics) and contains no machine-learning
component.

**Use of AI tools.** The team uses the coding assistant Claude Code (Claude Opus 5.5) for planning,
writing code, analysing experiments and preparing documentation; every output is reviewed, tested,
checked with the checker and evaluated on data by the team, and design decisions are made by the team.
Usage is recorded by date in the AI declaration log in accordance with Article 10 of the rules
<!-- src: docs/AI_USAGE.md -->. The figures in this proposal are drawn by code from real data
<!-- src: docs/proposal/figures.md -->.

**Future directions.** Machine learning is suited to tasks *around* the solver, where it does not
determine validity; the following directions have not been pursued in this project: retrieving earlier
markers of repeat styles as starting points (still subject to the validator); rapid estimation of
fabric consumption for quotations, as in studies that predict marker efficiency from pattern features
[21]; and detection of fabric defects by computer vision to define forbidden zones on the sheet.

#### B2.4 Novelty

Open-sourcing the code and applying GLS to nesting are not novel contributions of this project, since
both are found in [6], [8], [9]. The novelty comprises three points:

1. *A cutting gap guaranteed by a geometric argument, with independent verification* (Propositions 1,
   2, 5). In the literature reviewed by the team, open solvers use approximate inflation [9], [13], and
   no work has published a guarantee that the inflated shape *contains* the exact inflation. According
   to the team's own estimate (the code of those libraries has not been inspected), inscribed chords
   with a 0.1 rad step and a 0.5 mm radius may cause the gap to fall short by about 0.0006 mm, and
   32-bit floating-point error at coordinates of 6000 mm is already about 0.0005 mm; this is negligible
   for length minimisation but significant under a 10⁻⁶ mm tolerance. The difference in mechanism is
   that the approximation always errs in the correct direction (circumscribed when a containing set is
   needed, inscribed when a lower bound is needed), with a margin against numerical error and a
   validator.
2. *Reduction of "maximise complete sets" to strip-length minimisation* (Propositions 3, 4). The
   closest work found by the team maximises the *number of parts* in metal stamping [19]; the reduction
   makes the strip-length minimisation research line reusable, and the gap-aware bound ub_gap provides
   an optimality certificate when n reaches the bound.
3. *Design for the contest's scale* (V3): 180–1428 pieces in ≤ 100 s, compared with 12–161 pieces in
   20 minutes × 3 threads in the sparrow publication [8], [12], achieved through guaranteed shape
   simplification, an NFP cache shared across threads and evaluation on neighbouring pieces only.

#### B2.5 Urgency and benefits

Fabric typically accounts for more than 50% of garment production cost [22]. About 15% of the fabric
that is cut is discarded because of the patterns and markers [23]; globally, 12% of clothing material
is lost at the production stage, including cutting-room scraps [24]. In Vietnam, measured shirt marker
efficiency is 70.13–85.15% depending on the fabric [18]. For example, raising efficiency from 80% to
81% reduces fabric use by about 1.2% for the same output (1 − 80/81), i.e. by more than 0.6% of total
cost when fabric accounts for more than half of the cost. Vietnam's textile and garment exports in 2025
are estimated at USD 46 billion, up 5.6% [25]; for 2026 they are estimated at USD 48 billion, with
USD 39.84 billion already reached in the first 10 months [26]. Meanwhile, companies remain dependent on
imported closed-source software [16], [17].
<!-- src: docs/proposal/research_notes.md F1, F3, F4, F8, F9, F10, F12, F13 -->

**Benefits.** For the garment industry, the project provides an open-source solver that runs on an
ordinary computer and makes every marker verifiable, so that small companies and training institutions
can use and extend it without depending on closed software. For educational institutions, it is a
research platform in optimisation and computational geometry with reproducible experiments, serving as
a basis for student research papers. For society, a reduction in wasted fabric is a reduction in
textile waste [24].

### B3. Preliminary results

**Measurement setup.** AMD Ryzen 7 4800H (8 cores, 16 threads), Windows 11; 4 threads per file, 3–4
files run in parallel; every output is checked by an independent checker rewritten from the scoring
rules
<!-- src: docs/results.md (Setup); runs/*/meta.json -->. The data comprise the Organising Committee's
1000 training files, 60 synthetic files generated by the team from the problem description and 24
international ESICUP benchmark instances converted to the contest format.

*Table 3. Main results (utilisation = n·A_set/(L·W); time measured from outside the process).*

| Run | Data | Valid | Mean n | Mean n/ub_gap | Mean utilisation | Time mean / max |
|---|---|---|---|---|---|---|
| Phase 1 only, version of 8 Dec 2026 | 1000 files | 1000/1000 | 17.87 | 0.8015 | 76.8% | 5.1 / 12.5 s |
| Phases 1 + 2, version of 8 Dec 2026, 60 s limit | 1000 files | 1000/1000 | 18.37 | 0.8261 | 79.2% | 57.6 / 57.7 s |
| Current version of 16 Dec 2026, default 100 s | 200 files | 200/200 | 18.48 | 0.8299 | 79.6% | 97.6 / 100.2 s |

<!-- src: docs/results.md (Headline: 17.871, 0.8015, 0.7684, 5.11/12.50 s; 18.374, 0.8261, 0.7921, 57.56/57.73 s; phiên bản 08/12 = commit 022afa6); runs/20261216-072303_p2c200x100_base_s1/results.csv (set_000200–399; 200 hợp lệ, 3696 bộ, n TB 18.480, n/ub_gap 0.8299, util 0.7956, time_s 97.58/100.18, 0 timeout; phiên bản 16/12 = commit 02dbe1f) -->

Every run yields 100% valid solutions (Figure 7). Phase 2 adds 503 sets over 1000 files and causes no
file to lose a set (Figures 5, 6). On the same 200 files, the current version at 100 s reaches 3696
sets, against 3682 sets for the 8 December version at 60 s, being better on 14 files and worse on none.
The maximum time of 100.2 s is below the 120 s limit; Phase 1 produces a non-empty solution after a
median time of 2.87 s.

<!-- src: docs/results.md (+503, 468 gained, 0 lost); runs/20261208-221345_full1000/results.csv so với runs/20261216-072303_p2c200x100_base_s1/results.csv trên set_000200–399 (3682 vs 3696; 14 hơn, 0 kém); docs/ALGO.md §14.15 mục 2 (2,87 s, 4 luồng) -->

![Figure 5. Solutions for the same file with Phase 1 only (18 sets, utilisation 75.6%) and with the full solver (19 sets, 79.8%). Phase 2 packs the pieces more tightly, making room for one more set while keeping the gap ≥ 1 mm.](img/en/fig04_phase2_gain.png)
<!-- src: docs/proposal/figures.md (fig04): set_000554, 18 → 19 bộ, 75,64 % → 79,85 %, ub_gap 23 -->

![Figure 6. Results on 1000 training files. (a) Phase 2 shifts the whole n/ub_gap distribution to the right (mean 0.801 → 0.826). (b) Phase 2 adds at least one set in 468 files and causes no file to lose a set.](img/en/fig05_results_1000.png)
<!-- src: docs/proposal/figures.md (fig05): 532 / 437 / 27 / 4; tổng 17871 → 18374 -->

![Figure 7. Validity check: the minimum gap of each solution across the 1000 files, recomputed independently from the output coordinates. The smallest value is 1.0029 mm; no file is below 1 mm.](img/en/fig06_min_gap.png)
<!-- src: docs/proposal/figures.md (fig06); docs/proposal/img/fig06_min_gap.csv -->

**Generalisation (V4).** The synthetic dataset derived from the problem description (60 files, 9
families: circles, mixed, concave pieces, up to 256 vertices, up to 30 types, very large pieces, narrow
strips, other sheet sizes, pieces that do not fit the sheet) revealed a weakness: 13/54 packable files
nevertheless yielded 0 sets. After general rules were added (a vertex limit for NFPs, fallback angles,
a proof that a piece "fits at no angle"), the total number of sets rose from 162 to 206, 60/60
solutions were valid, and 6 files were proven not to fit and returned 0 sets in 0.02–0.3 s; one file
with 0 sets remains, most likely infeasible. On the ESICUP benchmarks (24 instances, not used for
tuning), 24/24 solutions were valid and 14/24 instances reached exactly ub_gap, i.e. certified
optimality.
<!-- src: docs/ALGO.md §14.14 (13/54; 162 → 206; 0,02–0,3 s; set_023 most likely infeasible); runs/20261214-132403_synth_fix/results.csv (60/60, 206 bộ, 20 s, 4 luồng, 14/12/2026); docs/ALGO.md §14.17 và runs/20261215-235751_p2cesi_base_s1/results.csv (24/24, 14 file n = ub_gap, 20 s, 4 luồng, 15/12/2026) -->

**Experiments that guided the design.** A change is retained only if it wins an A/B comparison by a
margin that exceeds the noise level, measured through repeated runs of the same configuration.

*Table 4. Questions, measured results and decisions.*

| Question | Measured result | Decision |
|---|---|---|
| More time (60 → 100 s)? | Estimated +12–40 sets/1000 files; at most 97.6 s over 60 runs | Use 100 s, keep 20 s spare |
| Combine pieces into pairs/blocks before packing? | Excess strip length rises 4.66% → 5.59–8.61% | Not used |
| More starting points, restarts, hole insertion? | Within noise (32 variants: +4 sets/1000 files, 60 files better, 56 worse) | Unchanged |
| Free-space repair in the style of GeoNest [20]? | Full version loses 7 sets/50 files (takes 36% of Phase 2 time); light version within noise | Not used |
| Strip shrinking with smaller steps? | Shorter strip (excess length 3.66% → 3.25%) but no extra sets (200 files, 100 s: 6 better, 6 worse) | Unchanged |
| Speed-ups that leave results unchanged? | 1.47–1.74 times faster for the same amount of computation, byte-identical output | Applied |

<!-- src: docs/ALGO.md §14.6 (12–40/1000; 97,63 s / 60 lần chạy), §14.3 (4,66/5,59/8,61 %), §14.4, §14.5, §14.12 (+4, 60/56), §14.13 (fa9: −7 bộ, 36 %), §14.17 (3,66 → 3,25 %, 6/6), §14.16 (1,47–1,74×) -->

The results are consistent with the arguments of Section B2: 100% valid solutions on three kinds of
data, Phase 2 only adds sets, and run times are within the limit. The remaining direction for raising
the score is packing density (Section B2.3).

### B4. References

1. IT Hackathon 2026 Organising Committee. *Đề thi vòng loại* [Qualifying round problem statement]
   and *Thể lệ cuộc thi IT Hackathon 2026* [IT Hackathon 2026 contest rules], 2026 (contest documents).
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
   (sparrow). arXiv:2509.13329, version v4, 6 October 2026. Source code: https://github.com/JeroenGar/sparrow
9. J. Gardeyn, G. Vanden Berghe, T. Wauters. Decoupling geometry from optimization in 2D irregular
   cutting and packing problems: an open-source collision detection engine (jagua-rs). *INFORMS
   Journal on Computing*, 2026. https://doi.org/10.1287/ijoc.2024.1025; arXiv:2508.08341. Source code:
   https://github.com/JeroenGar/jagua-rs
10. T. Xue, L. Lu, Y. Liu, M. Wu, H. Dong, Y. Zhang, R. Han, B. Chen. GFPack++: Attention-driven
    gradient fields for optimizing 2D irregular packing. *Proc. ICCV 2025*, pp. 18014–18023.
    https://doi.org/10.1109/ICCV51701.2025.01674; arXiv:2406.07579
11. A. Lehuger, G. Henon-Just. Geometry-aware reinforcement learning for 2D irregular nesting.
    arXiv:2606.10611 (v3), 2026.
12. Benchmark datasets for 2D irregular nesting: ESICUP (EURO Special Interest Group on Cutting and
    Packing), https://github.com/ESICUP/datasets; OR-Datasets (O. Oliveira),
    https://github.com/Oscar-Oliveira/OR-Datasets; the GARDEYN0–9 sets in the sparrow repository [8].
    Piece counts were counted by the team from the data files.
13. Jack000. *SVGnest*: irregular nesting with NFPs and a genetic algorithm, open source (MIT), last
    release 2019. https://github.com/Jack000/SVGnest
14. Ngô Quốc Vinh, Phạm Thành Tâm, Phạm Phương Tùng, Nguyễn Quốc Chí. Thiết kế và phát triển máy cắt
    vải tự động [Design and development of an automatic fabric cutting machine]. *Tạp chí Khoa học
    Trường Đại học Cần Thơ* [Can Tho University Journal of Science] 59(4):50–56, 2023.
    https://doi.org/10.22144/ctujos.2023.159
15. K. Abdou, A. F. Ibrahim, K. Binder, M. F. Huber. Nest smarter, not harder: a hybrid vision-based
    deep reinforcement learning agent for packing 2D irregular geometries by rotational placement.
    *Journal of Intelligent Manufacturing* 37(4):1753–1767, 2026 (online 2025).
    https://doi.org/10.1007/s10845-025-02620-6
16. Nguyễn Hữu Trí, Nguyễn Thị Tú Trinh. Thiết kế phần mềm ghép sơ đồ phục vụ việc giác sơ đồ, tính
    định mức nguyên phụ liệu và lập lệnh cắt trong công nghệ may [Design of marker-assembly software
    for marker making, material consumption estimation and cut-order planning in garment technology].
    *Tạp chí Khoa học Trường Đại học Công Thương TP.HCM* [Journal of Science, Ho Chi Minh City
    University of Industry and Trade] 25(4):80–93, 2025. https://doi.org/10.62985/j.huit_ojs.vol25.no4.333
17. Lectra. *How Song Hong beat the odds with automated cloud nesting and marker making* (vendor case
    study, updated 4 October 2024).
    https://lectra.com/en/library/how-song-hong-beat-the-odds-with-automated-cloud-nesting-and-marker-making
18. Nguyễn Thị Thơm, Lê Thị Huệ, Vũ Thị Thư, Lê Thị Hải, Mạc Thị Phương, Phạm Thị Huyền. Nghiên cứu
    ảnh hưởng của bề mặt vải đến định mức vải may áo sơ mi nam [A study of the effect of fabric surface
    on fabric consumption for men's shirts]. *Tập san Sinh viên NCKH, Trường Đại học Công nghiệp Hà
    Nội* [Student Research Bulletin, Hanoi University of Industry], issue 10.2020, pp. 200–201.
    https://khcn.haui.edu.vn/media/30/uffile-upload-no-title30801.pdf
19. Trần Trung Anh Dũng, Trần Đăng Bổng, Phạm Ngọc Tuấn. Optimal strip layout of irregular shapes by
    die stamping them from metal sheet. *Tạp chí Phát triển Khoa học & Công nghệ (ĐHQG-HCM)* [Science
    and Technology Development Journal, VNU-HCM] 11(3):79–87, 2008.
    https://std.vnuhcmjournal.com.vn/index.php/stdj/article/view/2623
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
    Findings*, 2017, Figure 3, p. 20.
    https://content.ellenmacarthurfoundation.org/m/7f818b40f06e1afd/original/Summary-of-findings-A-New-Textiles-Economy.pdf
25. Báo Nhân Dân [Nhân Dân newspaper]. Xuất khẩu dệt may năm 2025 ước đạt 46 tỷ USD [Textile and
    garment exports in 2025 estimated at USD 46 billion], 25 November 2025.
    https://nhandan.vn/ocop/xuat-khau-det-may-nam-2025-uoc-dat-46-ty-usd-post925678.html
26. Trung tâm WTO và Hội nhập (VCCI) [WTO and Integration Center, VCCI], republished from Báo Đầu tư
    Chứng khoán [Investment & Securities newspaper]. Xuất khẩu dệt may năm 2026 sẽ cán đích 48 tỷ USD
    [Textile and garment exports in 2026 will reach USD 48 billion], 2 December 2026.
    https://trungtamwto.vn/tin-tuc/34104-xuat-khau-det-may-nam-2026-se-can-dich-48-ty-usd
27. A. Johnson. *Clipper2*: polygon clipping and offsetting library, version 1.5.4, Boost Software
    License 1.0. https://github.com/AngusJohnson/Clipper2
28. V. Agafonkin. *polylabel*: a fast algorithm for finding the pole of inaccessibility of a polygon.
    Mapbox, 2016. https://github.com/mapbox/polylabel
29. I. Loshchilov, M. Schoenauer, M. Sebag. Adaptive coordinate descent. *Proc. GECCO 2011*,
    pp. 885–892. https://doi.org/10.1145/2001576.2001697
30. N. Lohmann. *JSON for Modern C++* (nlohmann/json), version 3.12.0, MIT licence.
    https://github.com/nlohmann/json

<!-- src: docs/REFERENCES.md; docs/proposal/research_notes.md (F*, L*); THIRD_PARTY.md (phiên bản, giấy phép); tiêu đề [10], [15] và tác giả [8] kiểm tra lại qua arXiv/Crossref ngày 16/12/2026; [19]: DOI trên trang tạp chí không phân giải nên ghi URL -->

### B5. Research plan and methods

#### B5.1 Objectives

**Object and scope.** The object of study is the two-dimensional marker-making problem defined in
Section B1 (concave polygonal and circular pieces, free rotation, no flipping, a hard 1 mm cutting gap,
maximisation of complete sets on a fixed sheet), on the Organising Committee's data, synthetic data and
the ESICUP set in the qualifying round, extended according to the problem released in the final round.
Per-file optimisation, personal data and cutting-machine control are outside the scope.

**Overall objective.** To develop an open-source marker-making solver that always produces valid
solutions, achieves a set count close to the upper bound, runs within the contest time limit on an
ordinary computer and can be extended quickly in the final round.

*Table 5. Specific objectives and how attainment is assessed.*

| Objective | Indicator | Achieved so far | Target | How measured |
|---|---|---|---|---|
| M1. Validity | % of solutions passing the checker; smallest gap | 1000/1000; 200/200 at 100 s; 1.0029 mm | 100% on every dataset, including the final-round extension | Independent checker; gaps re-measured from output coordinates |
| M2. Quality | Mean n/ub_gap; total wasted fabric | 0.8261 (1000 files, 60 s); 0.8299 (200 files, 100 s) | ≥ 0.826 on 1000 files in the default configuration; every change must reduce wasted fabric beyond the noise level | A/B on a fixed sample, repeated to measure noise |
| M3. Time | Time per file | At most 100.2 s | ≤ 100 s by default, no file > 110 s (limit 120 s) | Measured from outside the process |
| M4. Generalisation | % valid; number of packable files yielding 0 sets | 60/60, 24/24; 1 file with 0 sets left (most likely infeasible) | 100% valid; no packable file yields 0 sets | 9-family synthetic set, ESICUP set |
| M5. Reproducibility | Output on re-run | Same seed, 1 thread, same iteration count: byte-identical | Every number in the proposal reproducible | Run twice, compare byte by byte |
| M6. Final-round extension | Inherited version and extension | — | Inherited version running within the first 2 hours; extension meets M1, M3 | As in Work package 6 |

<!-- src: M1–M3: docs/results.md, runs/20261216-072303_p2c200x100_base_s1/results.csv, figures.md (fig06); M4: docs/ALGO.md §14.14, §14.17; M5: docs/ALGO.md §13.4, §14.16 -->

#### B5.2 Work packages

Work packages 1–5 were carried out in the qualifying round and continue to be verified; Work package 6
is the plan for the final round. The work packages follow the processing flow of the solver (Figure 2);
the theoretical basis is given in Section B2.2, and alternatives were rejected on the basis of
measurements.

**Work package 1. Problem analysis, data and independent checker** (completed)

*Objective.* To determine the scoring rules precisely, so that no invalid solution is submitted (M1),
and to characterise the data as a basis for choosing the algorithm.

*Method.* The checker was rewritten from the problem description with a geometry library different
from that of the solver (rotation and translation match, no flipping, exact distance for every pair,
containment in the sheet, complete sets) and was tested with the problem's examples and hand-built
failure cases (flipped piece, 0.999 mm gap, missing piece, nested piece). Because a single error
scores 0 points, the checker was built before the algorithm and independently of the solver, so that a
solver error cannot mask itself. Statistics were computed over all 1000 files rather than a sample;
this revealed a discrepancy between the problem statement and the data (the statement gives 52–75
vertices, the data contain 4–96), so the solver accepts 3–256 vertices
<!-- src: docs/ALGO.md §1; docs/SPEC.md §1 -->.

**Work package 2. Safe geometry layer and validator** (completed)

*Objective.* To guarantee gaps ≥ 1 mm by construction while remaining fast enough for thousands of
pieces (M1, M3).

*Method.* The collision shape of each piece type is computed once (0.501 mm miter inflation with
Clipper2 [27], simplification that only adds area, ≤ 0.25%). Collision tests proceed from cheap to
expensive: uniform grid, bounding boxes, inscribed circles (the polygon's "pole" [28]) and finally edge
intersection. The validator measures exact distances on the original shapes with a 1.0001 mm
threshold. The alternatives were rejected because they lack a guarantee (checking the gap only at the
final step, where rounding error could cost the whole score; inflation with inscribed chords) or are
too slow (omitting the simplification step), as analysed under Mechanism 1.

**Work package 3. Construction with an NFP-BLF portfolio** (completed)

*Objective.* To obtain a good valid solution within a few seconds as the basis for Phase 2 (M2, M3).

*Method.* NFPs are constructed via Minkowski sums and cached in a store shared across threads. The
pieces of N sets are placed in a 1500 mm-wide strip by the bottom-left rule, with N increased or
decreased one step at a time. Sixteen variants run in parallel, differing in angle set (by input
orientation or by geometry), piece order and position-selection criterion; the best result is kept.
The alternatives that were measured and rejected are reported under Mechanism 3 and in Table 4. The
method reaches n/ub_gap 0.8015 on 1000 files, with a maximum time of 12.5 s.

**Work package 4. Improvement by strip shrinking and GLS** (completed; research on density continues)

*Objective.* To add sets beyond the Phase 1 result within the remaining time (M2).

*Method.* With N = n + 1, one set is appended to the end of the strip and the strip is then shrunk
back to 6000 mm step by step (1–2%, decreasing to 0.1% on failure). After each shrink, GLS removes the
overlaps: each step samples new positions for one piece over the whole strip and around its previous
position, then refines them by adaptive coordinate descent [29]; the threads share the best solution.
Once the strip has been shrunk to 6000 mm, the solution passes through the validator and the solver
moves on to N + 1 (Mechanisms 2, 3). Restarts, hole insertion, free-space repair and alternative
shrink schedules all failed to exceed the noise level (Table 4). The next step is to raise the packing
density of the N = n + 1 strip (Section B2.3); experiments indicate that compressing the strip by a
few more tenths of a percent has not yet translated into additional sets, so a density gain of roughly
≥ 3% appears to be required. A change becomes the default only if it wins an A/B comparison on 200
files at 100 s <!-- src: docs/ALGO.md §14.15 mục 3, §14.17 -->.

**Work package 5. Verification, generalisation and compliance** (ongoing)

*Objective.* To ensure that every conclusion rests on reproducible numbers (M5), that the solver is
correct on unseen data (M4) and that the submission complies with the rules.

*Method.* Batch evaluation is performed on fixed samples, with every output passed through the
checker; the default is changed only when total wasted fabric decreases beyond the noise level and no
file systematically loses sets. Two identical runs already differ on about 5 of 50 files because of
thread ordering, so without measuring the noise a real improvement cannot be distinguished from random
variation <!-- src: docs/ALGO.md §13.2, §14.15 -->. Generalisation is tested on two sets not used for
tuning: the ESICUP set and the synthetic set generated from the *problem description* rather than
from the sample data, because the scoring test set differs from the sample data.

*Rule compliance and responsible use of AI.*

- *Third-party code:* Clipper2 1.5.4 (Boost Software License 1.0) for inflation, Minkowski sums and
  polygon operations [27]; nlohmann/json 3.12.0 (MIT) for reading and writing JSON [30]. Neither is a
  nesting engine; the packing, search and checking algorithms were written by the team, and ideas from
  sparrow and jagua-rs were reimplemented without copying code.
- *Data:* the Organising Committee's 1000 files are used only for development and evaluation and are
  not uploaded to the public repository. The ESICUP set was obtained through the sparrow repository
  (MIT for the repository; the instances are public benchmarks) and is used only to test
  generalisation. The synthetic set was generated by the team. The project neither collects nor
  processes personal data.
- *AI transparency:* AI tools are declared (Section B2.3); the solver contains no machine-learning
  component.
- *Contest rules:* no network access at run time, no recognition of test files, no per-file tuning.
- *Pre-existing code (Article 9.2):* the qualifying-round repository will be made public before 9:00
  on 26 December 2026 and declared as pre-existing code; in the team's understanding, this part does
  not count towards the creativity and technical scores in the final round.

<!-- src: THIRD_PARTY.md; docs/REFERENCES.md (no code copied); docs/AI_USAGE.md; docs/SPEC.md §9; README.md (training data not in repo) -->

**Work package 6. Final-round plan: inheritance and extension** (9:00, 26 December – 11:00, 27 December 2026)

*Objective.* To create a new repository, inherit the qualifying-round product with a declaration and
extend it according to the released problem, while still meeting M1 and M3 (M6).

*Method.* Since pre-existing code is not scored, the team's contribution in the final round lies in
the *new* part. The existing architecture allows almost all of the available time to be devoted to
this part, owing to four features:

1. *Boundaries defined by JSON files and the command line:* the solver, checker, evaluation tools and
   demo interface exchange data only through files, so replacing one component does not affect the
   others.
2. *Validity layer separated from the optimisation layer* (Mechanism 1): new geometric rules affect
   only the geometry layer and the checker.
3. *Checker first, solver second:* every prototype is evaluated against the new rules from the outset.
4. *Existing batch-evaluation tools and demo interface* support measurement and demonstration.

All code for the extension will be written during the final round; before 26 December, the team only
analyses scenarios and rehearses the procedure.

*Table 6. Extension scenarios analysed (hypothetical; the actual problem may differ).*

| Scenario | What needs to change | Why the cost is low |
|---|---|---|
| Different sheet size, cutting gap or number of piece types | Input parameters | Already run on other sheet sizes (synthetic set, ESICUP) |
| Grain line (rotation by 0°/180° only) | Angle set | The portfolio already has the policy "input orientation + {0°, 180°}" |
| Minimise marker length for a given size ratio (common practice in Vietnam [18]) | Stopping condition of Phase 2 | Phase 2 is already a strip shrinker (Mechanism 2) |
| Several sizes in one marker (e.g. 1S2M1L) | Labelling sets per size | "Sets are just labels" still holds per size; searching over several dimensions needs further research |
| Fabric-defect zones, forbidden zones | Fixed obstacles in the collision grid and NFP region; validator | Collision tests already treat other pieces as obstacles |
| Tool for factory users | Interface | The demo interface already runs the solver and displays markers |

*Table 7. Risks and mitigation.*

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| The extended problem changes the geometric rules (flipping, a different gap, forbidden zones) | Medium | High | Fix the checker first; separate geometry layer; validator blocks invalid solutions; keep the old pipeline as a fallback |
| The extension is not finished in time | Medium | High | Hourly milestones, each with a runnable, valid version; new features enabled only after passing the checker and evaluation |
| The hidden test set has different outlines | Medium | Medium–High | 9-family synthetic set, ESICUP; fallback angles, NFP vertex limit, "does not fit" proof; no per-file tuning |
| The scoring machine is slower or measures time differently | Low–Medium | High | Watchdog thread; time and thread-count parameters; a valid solution always available; 20 s spare |
| Numerical error, library bugs | Low | High | 0.001 mm margin, 1.0001 mm validator, dropping violating sets; independent checker |
| Code inheritance not compliant with Article 9.2 | Low | High | Publish before 26 Dec and declare; new repository created after the problem is released, with the inherited part clearly recorded |
| Errors in code generated by AI tools | Medium | Medium | Every change goes through tests, the checker and A/B; the team understands and can present every algorithm |

*Table 8. Task assignment (filled in by the team).*

| Member | Role | Responsible for |
|---|---|---|
| `[...]` (team leader) | `[...]` | `[...]` |
| `[...]` | `[...]` | `[...]` |
| `[...]` | `[...]` | `[...]` |

*Table 9. Schedule.*

| Time | Tasks | Expected outcome |
|---|---|---|
| 17–19 Dec 2026 | Re-run all 1000 files with the current version in the default 100 s configuration; review all numbers | 100% valid; all B3 numbers from a single version |
| 20 Dec 2026 (before 23:59) | Finalise and submit the proposal | Submission complete with sections A, B1–B6 |
| 21–25 Dec 2026 | Publish the repository and declare the pre-existing code; rehearse setting up a new repository (build, checker, evaluation); analyse the scenarios in Table 6; prepare figures and slides | Public repository before 26 Dec; new repository set up and solver running within ≤ 30 minutes |
| 26 Dec, 9:00–11:00 | One member creates the new repository and inherits the solver with a declaration; the whole team reads the problem, updates the checker and test data to the new rules, and fixes the scope | Inherited version runs and passes the checker; new checker |
| 26 Dec, 11:00 – 27 Dec, 1:00 | Develop the extension: geometry and validity layers first, optimisation layer second | A runnable, valid version every 3–4 hours |
| 27 Dec, 1:00–7:00 | Batch evaluation, A/B, bug fixing | 100% valid on test data; numbers for the demo |
| 27 Dec, 7:00–11:00 | Demo, slides, update the AI and third-party declarations; submit | Product and presentation |

### B6. Deliverables

*Table 10. Deliverables.*

| Deliverable | Description | Evaluation criteria | Status |
|---|---|---|---|
| 01 marker-making solver | C++17, command line on an ordinary computer, JSON input/output; single-thread mode for reproducibility | M1–M5 (100% valid; n/ub_gap ≥ 0.826; ≤ 100 s; byte-for-byte reproducible) | Available |
| 01 independent checker | Reproduces the scoring rules: rotation + translation, cutting gap, inside the sheet, complete sets | Matches the problem's examples and every hand-built failure case | Available |
| 01 evaluation toolkit | Batch runs, A/B, synthetic data generation from the problem description, ESICUP conversion, marker plotting | Regenerates every number in the proposal | Available |
| 01 demo interface | Local web app: load the input, run the solver, monitor progress, view the marker and the check results | Runs on real data; used for demonstrations | Prototype available |
| 01 technical report | Algorithm design, 1000-file results, the studies in Table 4, this proposal | Every number states its source and measurement conditions | Updated before 20 Dec |
| 01 public repository | Source code, build/run instructions, third-party and AI declarations: `[repository link]` | Public before 26 Dec 2026; outsiders can build and run it | Planned |
| 01 final-round extension | Declared inheritance, further development according to the released problem | Meets M1, M3 under the new rules; demonstrable | Planned for 26–27 Dec |
| 01 draft student research paper | The cutting-gap guarantee mechanism and the reduction from "number of sets" to "strip length", with data | Submitted to a student conference at university level or above | Expected after the contest |

<!-- Đường dẫn kho mã: bản nháp cũ (S1.md) ghi https://github.com/dpvinh30092005/ithackathon2026-fabric-nesting; chỉ điền khi kho đã công khai, để tránh liên kết chết. -->
