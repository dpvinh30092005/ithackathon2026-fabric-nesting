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

**The problem.** Marker making is the step of arranging pattern pieces on the fabric before cutting.
The qualifying problem [1] gives a fabric sheet L × W = 6000 × 1500 mm and a "set" made up of several
piece types (concave polygons or circles). Pieces may be rotated by any angle but not flipped, and
every pair of pieces must be at least 1 mm apart (the cutting gap). Let n be the number of complete
sets placed and A_set the area of one set. The score of each file is the wasted fabric
WA = L·W − n·A_set, so the goal is to maximise n. A single violating pair makes the whole solution
count as 0 sets.

This is an irregular packing (*nesting*) problem, a class of NP-hard problems [2]. Across the 1000
training files, a set has 9–40 pieces, a piece has 4–96 vertices, and one sheet holds as many as
180–1428 pieces
<!-- src: docs/ALGO.md §1 -->. The problem can therefore only be solved approximately (Figure 1).

![Figure 1. The problem on a real training file. (a) The eight piece types of one set, drawn to scale; dashed lines are convex hulls, showing that 6/8 types are concave. (b) Pieces are rotated freely but not flipped; each solver variant uses a finite angle set. (c) The 6000 × 1500 mm sheet with 19 complete sets (361 pieces) placed by the solver, fabric utilisation 79.3%.](img/en/fig01_problem.png)
<!-- src: docs/proposal/figures.md (fig01): set_000892, 8 loại, 19 mảnh/bộ, 6/8 loại lõm, n = 19, tận dụng 79,28 % -->

**Worldwide.** There are four lines of methods.

1. *Collision geometry.* The **NFP** (*no-fit polygon*) of two pieces is the set of relative
   positions at which they overlap. Robust NFP construction for concave polygons has been solved [2], [3].
2. *Construction.* **BLF** (*bottom-left-fill*) places pieces one at a time in the bottom-most,
   left-most free position [4]. It is fast but greedy: a piece, once placed, is never revisited.
3. *Local search that temporarily allows overlap,* then gradually reduces the total overlap [5], [6].
   It commonly uses **GLS** (*guided local search*) [7]: the penalty for pairs of pieces that keep
   overlapping is increased to escape local minima. The strongest today are the open-source solver
   sparrow and the collision library jagua-rs [8], [9].
4. *Machine learning and reinforcement learning.* These have made progress but have not yet replaced
   search (B2.3) [10], [11].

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

**In Vietnam.** Garment companies commonly use Gerber AccuMark, Lectra Diamino and Optitex. Cut
planning is still often done by hand [16]. Song Hong Garment Joint Stock Company uses Lectra's
automated marker-making service, processing 360 markers a day [17]. A survey of shirt marker making
with Lectra reported a marker efficiency of 85.15% for plain fabric but only 70.13–79.04% for striped
and checked fabric [18]. The domestic research we found comprises a fabric-cutting machine that uses
Deepnest [14], marker-assembly software [16], and nesting for metal stamping [19]. Within the scope
of our search, we have not found any domestic work that uses NFPs or local search for garment markers.

**Open problems** exposed by the contest problem:

- **V1. The cutting gap lacks a sufficiently strict guarantee.** Open tools use approximate inflation
  [9], [13], and sparrow's published results use no gap [8]. The contest checks with a tolerance of
  10⁻⁶ mm, and a single violation scores 0 points [1].
- **V2. A different objective.** The contest maximises the *number of complete sets*; benchmarks and
  the garment industry minimise length [8], [18]. We have not found any irregular nesting paper that
  maximises the number of complete sets.
- **V3. Scale and time.** Benchmarks have 12–161 pieces and run for 20 minutes [8], [12]; the contest
  has up to 1428 pieces and 2 minutes per test case [1].
- **V4. Generalisation.** The scoring test set differs from the sample data (circles, up to 256
  vertices, 30 types), and the rules forbid per-file tuning [1].
- **V5. No verifiable open tool yet exists in Vietnam** [14], [16], [17].

### B2. Scientific idea, urgency and novelty

#### B2.1 Core idea

In short: **separate "being legal" from "packing well".** Each piece is wrapped in a coat slightly
thicker than 0.5 mm; we prove that as long as the coats do not touch, every gap is ≥ 1 mm. The packing
algorithm therefore never needs to know about the cutting gap. It works in two steps: first, quickly
build a layout with many greedy constructions in parallel; then add one set at a time by appending the
new set to the end of the fabric strip and gradually shrinking the strip back to 6000 mm. Every
solution is re-checked on the original shapes, against a threshold stricter than the contest's,
before it is written (Figure 2).

![Figure 2. Solver architecture: geometric preprocessing with a guaranteed cutting gap; Phase 1 construction with 16 parallel NFP-BLF variants; Phase 2 adding one set at a time by strip shrinking and multi-threaded GLS. Every solution passes the strict validator (gap ≥ 1.0001 mm on the original shapes) before it is written.](img/en/fig03_architecture.png)
<!-- src: docs/proposal/figures.md (fig03); solver/src/place/portfolio.hpp (16 biến thể); solver/src/validate/validate.hpp (kGapReq = 1.0001) -->

*Table 2. Problems and how they are addressed.*

| Problem | How it is addressed (mechanism in B2.2) |
|---|---|
| V1 | Collision shape containing the exact offset + independent validator (1, 4) |
| V2 | Reduced to a sequence of questions "Do N sets fit?", reusing strip-shrinking techniques (2) |
| V3 | Guaranteed shape simplification; evaluating only neighbouring pieces; a portfolio run in parallel (1, 3) |
| V4 | General rules only; testing on synthetic data and international benchmarks (3, B3) |
| V5 | Public source code, reproducible numbers (B6) |

#### B2.2 Four key mechanisms and why they hold

Each mechanism follows the chain Claim → Why → Evidence → Consequence. Wherever something is only an
empirical observation, this is stated explicitly.

**Mechanism 1. The cutting gap is guaranteed by an enclosing shape.**

*Claim.* Each piece A is replaced by a **collision shape** C(A) that fully contains the exact
**offset** (inflation) A ⊕ D(0.501), i.e. the set of points within 0.501 mm of A. Then, if two
collision shapes do not touch, the two real pieces are more than 1 mm apart.

*Why.*

1. *Midpoint lemma.* If dist(A, B) = d ≤ 1, there exist a ∈ A, b ∈ B with |a − b| = d. Their
   midpoint lies d/2 ≤ 0.5 from each, so it belongs to both 0.5 mm offsets. Contrapositive: two
   disjoint 0.5 mm offsets ⇒ dist(A, B) > 1. With 0.501 mm we obtain dist(A, B) > 1.002 mm.
2. *Convex corners use a miter (circumscribed), not chords (inscribed).* At a convex corner the
   boundary of the exact offset is a circular arc of radius δ around the vertex. The miter corner is
   the intersection of two half-planes whose boundary lines are tangent to the arc, so it contains the
   whole disc. If the arc is approximated by chords whose vertices lie on the arc, the chord midpoint
   is only δ·cos(φ/2) < δ from the vertex: the approximation lies *inside* the offset and the gap can
   fall short by up to δ(1 − cos(φ/2)). When the corner is too sharp, the miter is cut off by a line
   that is also tangent to the arc, so containment still holds.
3. *Simplification only adds area.* Each vertex-reduction step replaces a polygon S by S ∪ T, where T
   is a triangle lying outside S. Hence S' ⊇ S, and by induction the final shape still contains the
   offset. The added area is at most 0.25%.
4. *Margin against numerical error.* The geometry library rounds on a 0.0001 mm grid, with an
   estimated error of about 0.0003 mm; the 0.001 mm padding per piece is several times larger.
5. *A second safety net.* The validator recomputes the output coordinates from the original vertices
   (64-bit floating point), measures exact distances and requires ≥ 1.0001 mm (the contest requires
   ≥ 1 − 10⁻⁶ mm).

<!-- src: docs/ALGO.md §0, §2 (miter limit 2, Clipper2 scale 1e4, rounding ~0,3 µm, validator 1,0001); solver/src/validate/validate.hpp -->

*Evidence.* On a real piece, the minimum distance from the piece boundary to the collision-shape
boundary is 0.5013 mm, and the part of the exact offset lying outside the collision shape has an area
of 0 mm² (Figure 3)
<!-- src: docs/proposal/figures.md (fig02): 0,501339 mm; 0 mm² -->. Over 1000 solutions (434 285
pieces), the smallest independently re-measured gap is 1.0029 mm, consistent with the ≥ 1.002 mm level
the argument predicts (Figure 7)
<!-- src: docs/proposal/figures.md (fig06): 1,002892 mm; 434285 mảnh -->. In 1200 logged runs, the
validator has not once detected a violation
<!-- src: grep "VALIDATOR BUG" runs/20261208-221345_full1000/out/*.log (1000) và runs/20261216-072303_p2c200x100_base_s1/out/*.log (200): 0 dòng -->.

![Figure 3. Cutting-gap guarantee on a real piece: the solver's collision shape (orange) always contains the exact 0.5 mm offset (blue, dashed). (b) At a convex corner the miter polyline lies outside the circular arc; (c) the simplification only adds area. The minimum distance from the original piece to the collision-shape boundary is 0.5013 mm.](img/en/fig02_gap_guarantee.png)

*Consequence.* Validity is guaranteed by construction, not by parameter tuning, and the packing
algorithm can be replaced without touching the guarantee. The cost is small and measured: the
(mandatory) 1 mm gap costs on average 1.61% of the set area; the excess of the collision shape adds
only 0.169%. In return, the vertex count drops from 41.4 to 14.0, collision tests become 3.2 times
faster and NFP construction 17 times faster
<!-- src: docs/ALGO.md §1 (1,61 %), §14.15 mục 4 (0,169 %), §0, §7 (41,4 → 14,0; 3,2×; 17×) -->.

**Mechanism 2. "Maximise complete sets" becomes a sequence of feasibility questions.**

*Claim.* Instead of searching for the largest n directly, the solver asks in turn "Do N sets fit on
the sheet?", with N increasing from the Phase 1 result.

*Why.*

1. *Sets are just labels.* All sets are identical. Let q_t be the number of type-t pieces in one set.
   Any layout that contains exactly N·q_t copies of each type t can be split into N complete sets:
   number the copies of type t as k = 0, 1, …, N·q_t − 1 and assign copy k to set ⌊k/q_t⌋ + 1. The constraint "no incomplete set" reduces to a
   count constraint, and pieces from different sets are packed together, filling each other's gaps.
2. *Monotonicity.* If N sets fit, then N − 1 sets fit too (removing a set creates no new violation).
   The feasible N form the set {0, 1, …, n\*}, so increasing N one step at a time misses nothing.
3. *Reduction to a familiar problem.* "Do N sets fit?" is equivalent to "Is the shortest 1500 mm-wide
   strip that holds the pieces of N sets at most 6000 mm long?". That is the strip-length
   minimisation problem, the most studied form of nesting [5], [6], [8]. The solver reuses the
   strip-shrinking technique [8] and stops as soon as the length is ≤ 6000 mm.

*Limitation.* The method is a heuristic: failing to shrink the strip to 6000 mm does not prove that N
is infeasible. Optimality is proven only when n reaches the upper bound ub_gap (below).

*Evidence.* In the prototype, packing each cluster of sets separately and then repeating it was never
better than packing everything together (equal on 4/12 files, worse on 8/12) <!-- src: docs/ALGO.md §0, §7 -->. On 1000 files, this mechanism adds 503 sets
compared with construction alone (B3).

*Consequence.* Any progress the community makes on strip-length minimisation can be reused for the
"number of sets" objective.

**The ub_gap measure and why it is a valid upper bound.** Let a_t be a lower bound on the area of the
0.5 mm offset of a type-t piece. Define ub_gap = min(⌊L·W / A_set⌋, ⌊(L + 1)(W + 1) / Σ_t q_t·a_t⌋).
By the midpoint lemma, when every gap is ≥ 1 mm the 0.5 mm offsets have disjoint interiors. They all
lie within the sheet enlarged by 0.5 mm on each side, whose area is (L + 1)(W + 1). The solver takes
a_t from a rounded offset with *inscribed* arcs, so a_t does not exceed the true area; here the
inscribed approximation is the correct direction because a lower bound is needed, the opposite of
mechanism 1, which needs a containing set. Hence n ≤ ub_gap for every valid solution
<!-- src: docs/ALGO.md §1 (Gap-aware upper bound, Orchestrator correction); solver/src/io/problem.cpp (ubGap) -->.
Consequence: n/ub_gap is a *conservative* measure (it underestimates the true quality) but it is
comparable across files. When n = ub_gap the solution is optimal and the solver stops early. Because
ub_gap assumes 100% dense packing, a ratio of 1.0 is practically unattainable for garment patterns.

**Mechanism 3. Construction portfolio and strip shrinking with GLS.**

*Claim (3a).* Running many cheap BLF variants and keeping the best result gives better solutions than
tuning a single "optimal" variant.

*Why.* BLF is greedy: where the early pieces go determines the free space for every later piece, so
the result is highly sensitive to order and angles. On the same file, the variants differ by ±2–3
percentage points of density in either direction <!-- src: docs/ALGO.md §4 -->. When no variant
clearly dominates, the maximum over many variants clearly exceeds any single one. The variants run in
parallel, so they cost almost no extra wall-clock time.

*Evidence.*

- Prototype (32 files): best single variant n/ub_gap 0.790, 6-variant portfolio 0.800
  <!-- src: docs/ALGO.md §0, §7 -->.
- 1000 files: the strongest variant run on its own matches the portfolio's set count on only 847
  files, losing 166 sets
  <!-- src: docs/ALGO.md §14.15 mục 2 -->.
- Counter-intuitively, giving a single greedy pass more angles is *worse* (0.737 vs 0.788). The reason:
  the greedy criterion picks slightly tilted angles, which breaks the interlocking of garment pieces
  laid along the grain line
  <!-- src: docs/ALGO.md §0, §4 -->. Each variant therefore uses ≤ 4 angles; the diversity lies in the portfolio.
  Variants with fewer angles or with geometry-based angles almost never win on the sample data (sole
  winning variant on 2/1000 files), but they are kept as insurance in case outlines are rotated in the
  hidden test set <!-- src: docs/ALGO.md §14.15 mục 2 (in2/hull4/mbr4 unique winner on 2 files) -->.

*Claim (3b).* Adding sets requires a step that can revise earlier decisions: strip shrinking and
overlap removal with GLS.

*Why.* BLF does not revisit placed pieces. Phase 2 lets pieces overlap temporarily, measures the
overlap with a penalty function and moves overlapping pieces to positions with less overlap [5]–[8].
The penalty weights of pairs that keep overlapping are raised gradually so that the search does not
get stuck [7]. Each evaluation of a position considers only neighbouring pieces on a uniform grid,
about 3 collision tests on average, so the cost does not grow with the number of pieces (addressing
V3) <!-- src: docs/ALGO.md §13.2, §14.16 (2,7–3,4 phép thử/lần đánh giá) -->.

*Evidence.* The Python prototype raised density by 2.1–19.4 percentage points over BLF
<!-- src: docs/ALGO.md §0, §7 -->. On 1000 files, mean n/ub_gap rises from 0.8015 to 0.8261
(Figures 5, 6).

*Consequence.* Phase 1 yields a valid solution within a few seconds; the remaining time is spent adding sets.

**Mechanism 4. Results never get worse, and the output file is always valid.**

*Claim.* At every moment, the output file holds a complete valid solution, and the number of sets in
the file only increases.

*Why.* (1) At start-up an empty solution, which is valid, is written immediately. (2) Every solution
must pass the validator before it is written. A Phase 1 solution that violates the gap has its
most-violating set removed, one at a time, until it is valid (this always terminates, since removing
everything leaves the empty solution); a Phase 2 solution must be valid as it stands. (3) A solution
is written only if it has more sets than the existing file, so by induction the set count never
decreases. (4) It is written to a temporary file and then renamed over the target, so there is never a
half-written file. (5) A watchdog thread stops the program before the deadline
<!-- src: solver/src/main.cpp (publish, publishStrict, Output::writeLocked: tmp + rename); docs/ALGO.md §3, §6 -->.

*Evidence.* 1000/1000 solutions valid; Phase 2 made no file lose a set; in the 100 s configuration,
200/200 valid and no file over time (B3).

*Consequence.* The rule "one violation scores 0 points" becomes a design rule: *better one set fewer than
a wrong solution*. The solver is also safe if it is stopped early.

#### B2.3 Why the solver does not use machine learning — and where AI is used

**Claim.** For this problem, the appropriate use of AI is a search-based solver that is deterministic
for a given seed (random seed) and verifiable. We tested the question "should we train a model?"
with data rather than assuming the answer.

**Why: three arguments from our experiments** <!-- src: docs/ALGO.md §14.15 -->.

1. *There is no per-file signal to learn.* On a 50-file sample, choosing the best configuration for
   each file reduces wasted fabric by only 0.28·10⁶ mm² compared with the best fixed configuration;
   "choosing" between *identical* runs also reduces it, by 0.39 ± 0.20·10⁶ mm². On 1000 files, knowing
   in advance which of two runs to take would reduce wasted fabric by at most 23.95·10⁶ mm² (1.25%), but
   a fresh seed recovers that amount. This is noise, not structure; the part a model could exploit is
   estimated at ≈ 0.
2. *A learned selector loses sets.* Predicting the winning variant from 12 features (5-fold
   cross-validation): logistic regression reaches an accuracy of 0.408, below always guessing the most
   frequent class (0.417). Running the variant the selector proposes as Phase 1 loses 171–174 sets on
   1000 files, in exchange for about 2 s.
3. *The remaining score lies in packing density* (Figure 4). Of the total wasted fabric, 12.5% is the
   remainder left because the number of sets must be an integer, 7.7% is the area the gap requires,
   and 79.8% is packing gaps. In the median file the next set is only 0.6 sets away; each additional
   1% of strip-length compression is estimated to yield one more set on 92/1000 files. This is what
   search attacks directly.

![Figure 4. Where the wasted fabric goes across 1000 files: 12.5% is the remainder left because the number of sets must be an integer, 7.7% is the area the 1 mm cutting gap requires, 79.8% is packing gaps — the only part an algorithm can still reduce.](img/en/fig07_waste_split.png)
<!-- src: docs/proposal/figures.md (fig07): 233,8 / 143,3 / 1494,3 ·10⁶ mm², tổng 1871,4·10⁶; docs/ALGO.md §14.15 mục 1–3 (0,28; 0,39 ± 0,20; 23,95 = 1,25 %; 0,408/0,417; 171/174; 0,6 bộ; 92 file / +1 % L) -->

**The literature points the same way.** GFPack++ still leaves small overlaps (96.3% feasible
solutions) and is compared only with SVGnest [10]. Reinforcement learning has so far become
competitive with sparrow only at 4 polygons [11]. In GeoNest [20], most of the gain comes from
neighbourhoods built by fixed rules (+0.73 percentage points); the learned selector adds only 0.14
points, and on the instances with concave pieces, the closest to garment patterns, the gain is +0.07
with a confidence interval that contains 0. We tried that neighbourhood mechanism in Phase 2 and saw no
benefit (B3)
<!-- src: docs/proposal/research_notes.md L7, L8; docs/ALGO.md §14.13 (+0,73; GNN +0,87; Gardeyn +0,07 [−0,17; 0,30]) -->.

**Consequence.** With thousands of pieces and the rule "one violation scores 0 points", placing a model
without guarantees in the decision loop is not appropriate, and training a selector brings no gain.
The solver uses verified optimisation search (metaheuristics) and **contains no machine-learning
component**.

**Where AI is used.** We use the coding assistant Claude Code (Claude Opus 5.5) for planning, writing
code, analysing experiments and writing documentation. Every output is reviewed, tested, checked with
the checker and evaluated on data by the team; design decisions are made by the team. Usage is logged
by date in the AI declaration log, as required by Article 10 of the rules <!-- src: docs/AI_USAGE.md -->. All figures in this
proposal are drawn by code from real data <!-- src: docs/proposal/figures.md -->.

**Future directions (not done; not a claim about the current product).** Machine learning makes sense
*around* the solver, where it does not decide validity: retrieving earlier markers of repeat styles as
starting points (still passing the validator); quick estimation of fabric consumption for quotations,
as in studies that predict marker efficiency from pattern features [21]; and computer-vision detection
of fabric defects to create forbidden zones on the sheet.

#### B2.4 Novelty

We do *not* claim open-sourcing the code or using GLS for nesting as novel; works [6], [8], [9] have
done that. The novelty lies in three places:

1. **A cutting gap guaranteed by a geometric argument, with independent verification.** Open solvers
   support spacing through approximate inflation [9], [13]. To our reading, no work has published a
   guarantee that the inflated shape *contains* the exact inflation, together with an independent
   validator on the original shapes. Our own estimate (we have not inspected those libraries' code):
   if the arc is approximated by inscribed chords with a 0.1 rad step and a 0.5 mm radius, the gap can
   fall short by about 0.0006 mm; 32-bit floating-point error at coordinates of 6000 mm is already
   about 0.0005 mm. For length minimisation this is negligible; with a 10⁻⁶ mm tolerance and the rule
   "one violation scores 0 points", it is not. The difference in mechanism: the approximation always errs
   in the correct direction (circumscribed when a containing set is needed, inscribed when a lower
   bound is needed), backed by a numerical-error margin and a validator.
2. **"Maximise complete sets" is reduced to strip-length minimisation.** We have not found any
   irregular nesting paper that maximises the number of complete sets; the closest maximises the
   *number of parts* in metal stamping [19]. The two arguments "sets are just labels" and
   "monotonicity" make the whole strip-length-minimisation research line reusable, and the gap-aware
   bound ub_gap provides an optimality certificate when n reaches it.
3. **Designed for the contest's scale:** 180–1428 pieces in ≤ 100 s, compared with 12–161 pieces in
   20 minutes × 3 threads in sparrow's publication [8], [12]. This is made possible by guaranteed shape
   simplification, an NFP cache shared across threads, and evaluation on neighbouring pieces only.

#### B2.5 Urgency and benefits

Fabric typically accounts for more than 50% of garment production cost [22]. About 15% of the fabric
that is cut is discarded because of the patterns and markers [23]; globally, 12% of clothing material
is lost at the production stage, including cutting-room scraps [24]. In Vietnam, measured shirt
marker efficiency is 70.13–85.15% depending on the fabric [18]. An illustrative calculation: raising
efficiency from 80% to 81% cuts fabric use by about 1.2% for the same output (1 − 80/81), i.e. more
than 0.6% of total cost when fabric is more than half of the cost. Vietnam's textile and garment
exports in 2025 are estimated at USD 46 billion, up 5.6% [25]; for 2026 they are estimated at USD 48
billion, with USD 39.84 billion already reached in the first 10 months [26]. Meanwhile, companies
depend on imported closed-source software [16], [17].
<!-- src: docs/proposal/research_notes.md F1, F3, F4, F8, F9, F10, F12, F13 -->

**Benefits.** *For the garment industry:* an open solver that runs on an ordinary computer and makes
every marker verifiable; small companies and training institutions can use and extend it without
depending on closed software. *For educational institutions:* a research platform in optimisation and
computational geometry with reproducible experiments, as a basis for student research papers. *For
society:* less wasted fabric means less textile waste [24].

### B3. Preliminary results

**Measurement setup.** AMD Ryzen 7 4800H (8 cores, 16 threads), Windows 11; 4 threads per file, 3–4
files run in parallel; every output is checked by an independent checker rewritten from the scoring
rules
<!-- src: docs/results.md (Setup); runs/*/meta.json -->. Data: the Organising Committee's 1000 training files,
60 synthetic files generated by the team from the problem description, and 24 international ESICUP
benchmark instances converted to the contest format.

*Table 3. Main results (utilisation = n·A_set/(L·W); time measured from outside the process).*

| Run | Data | Valid | Mean n | Mean n/ub_gap | Mean utilisation | Time mean / max |
|---|---|---|---|---|---|---|
| Phase 1 only, version of 8 Dec 2026 | 1000 files | 1000/1000 | 17.87 | 0.8015 | 76.8% | 5.1 / 12.5 s |
| Phases 1 + 2, version of 8 Dec 2026, 60 s limit | 1000 files | **1000/1000** | **18.37** | **0.8261** | **79.2%** | 57.6 / 57.7 s |
| Current version of 16 Dec 2026, default 100 s | 200 files | **200/200** | **18.48** | **0.8299** | 79.6% | 97.6 / 100.2 s |

<!-- src: docs/results.md (Headline: 17.871, 0.8015, 0.7684, 5.11/12.50 s; 18.374, 0.8261, 0.7921, 57.56/57.73 s; phiên bản 08/12 = commit 022afa6); runs/20261216-072303_p2c200x100_base_s1/results.csv (set_000200–399; 200 hợp lệ, 3696 bộ, n TB 18.480, n/ub_gap 0.8299, util 0.7956, time_s 97.58/100.18, 0 timeout; phiên bản 16/12 = commit 02dbe1f) -->

- *Validity:* 100% in every run; smallest gap over 1000 solutions 1.0029 mm (Figure 7).
- *Quality:* Phase 2 adds 503 sets over 1000 files; 468 files gain at least one set, and no file loses
  a set (Figures 5, 6). On the same 200 files, the current version at 100 s reaches 3696 sets, against
  3682 for the 8 December version at 60 s: better on 14 files, worse on none.
- *Time:* at most 100.2 s, under the 120 s limit; Phase 1 yields a solution with sets after a median
  of 2.87 s.

<!-- src: docs/results.md (+503, 468 gained, 0 lost); runs/20261208-221345_full1000/results.csv so với runs/20261216-072303_p2c200x100_base_s1/results.csv trên set_000200–399 (3682 vs 3696; 14 hơn, 0 kém); docs/ALGO.md §14.15 mục 2 (2,87 s, 4 luồng) -->

![Figure 5. The same file: the Phase-1-only solution (18 sets, utilisation 75.6%) and the full solution (19 sets, 79.8%). Phase 2 packs the pieces more tightly to make room for one more set, still keeping the gap ≥ 1 mm.](img/en/fig04_phase2_gain.png)
<!-- src: docs/proposal/figures.md (fig04): set_000554, 18 → 19 bộ, 75,64 % → 79,85 %, ub_gap 23 -->

![Figure 6. Results on 1000 training files. (a) Phase 2 shifts the whole n/ub_gap distribution to the right (mean 0.801 → 0.826). (b) Phase 2 adds at least one set in 468 files and never loses a set.](img/en/fig05_results_1000.png)
<!-- src: docs/proposal/figures.md (fig05): 532 / 437 / 27 / 4; tổng 17871 → 18374 -->

![Figure 7. Validity check: the minimum gap of each solution across the 1000 files, recomputed independently from the output coordinates. The smallest value is 1.0029 mm; no file is below 1 mm.](img/en/fig06_min_gap.png)
<!-- src: docs/proposal/figures.md (fig06); docs/proposal/img/fig06_min_gap.csv -->

**Generalisation (V4).** *Synthetic data derived from the problem description* (60 files, 9
families: circles, mixed, concave pieces, up to 256 vertices, up to 30 types, very large pieces,
narrow strips, other sheet sizes, pieces that do not fit the sheet) exposed a weakness: 13/54 packable
files nevertheless came out with 0 sets. After adding general rules (a vertex limit for NFPs, fallback
angles, a proof that a piece "fits at no angle"), the total number of sets rose from 162 to 206, 60/60
were valid, and 6 non-fitting files were proven as such and returned 0 sets in 0.02–0.3 s; only one
file with 0 sets remains, most likely infeasible. *ESICUP benchmarks* (24 instances, not used for
tuning): 24/24 valid, and 14/24 instances reach exactly ub_gap, i.e. they are certified optimal.
<!-- src: docs/ALGO.md §14.14 (13/54; 162 → 206; 0,02–0,3 s; set_023 most likely infeasible); runs/20261214-132403_synth_fix/results.csv (60/60, 206 bộ, 20 s, 4 luồng, 14/12/2026); docs/ALGO.md §14.17 và runs/20261215-235751_p2cesi_base_s1/results.csv (24/24, 14 file n = ub_gap, 20 s, 4 luồng, 15/12/2026) -->

**Studies that guided the design.** A change is kept only if it wins an A/B comparison beyond the
noise level, which is measured with repeated runs of the same configuration.

*Table 4. Questions, measured results and decisions.*

| Question | Measured result | Decision |
|---|---|---|
| More time (60 → 100 s)? | Estimated +12–40 sets/1000 files; at most 97.6 s over 60 runs | Use 100 s, keep 20 s spare |
| Combine pieces into pairs/blocks before packing? | Excess strip length rises from 4.66% → 5.59–8.61% | Not used |
| More starting points, restarts, hole insertion? | Within noise (32 variants: +4 sets/1000 files, 60 files better, 56 worse) | Unchanged |
| Free-space repair in the style of GeoNest [20]? | Full version loses 7 sets/50 files (takes 36% of Phase 2 time); light version within noise | Not used |
| Strip shrinking with smaller steps? | Shorter strip (excess length 3.66% → 3.25%) but no extra sets (200 files, 100 s: 6 better, 6 worse) | Unchanged |
| Speed-ups that leave results unchanged? | 1.47–1.74 times faster for the same amount of computation, byte-identical output | Applied |

<!-- src: docs/ALGO.md §14.6 (12–40/1000; 97,63 s / 60 lần chạy), §14.3 (4,66/5,59/8,61 %), §14.4, §14.5, §14.12 (+4, 60/56), §14.13 (fa9: −7 bộ, 36 %), §14.17 (3,66 → 3,25 %, 6/6), §14.16 (1,47–1,74×) -->

Conclusion: the arguments in B2 are confirmed experimentally (100% valid on three kinds of data,
Phase 2 only adds sets, time within the limit). The remaining direction for raising the score is
packing density, exactly as B2.3 indicates.

### B4. References

1. IT Hackathon 2026 Organising Committee. *Đề thi vòng loại* [Qualifying round problem statement]
   and *Thể lệ cuộc thi IT Hackathon 2026* [IT Hackathon 2026 contest rules], 2026 (contest documents).
2. J. A. Bennell, J. F. Oliveira. The geometry of nesting problems: a tutorial. *European Journal of
   Operational Research* 184(2):397–415, 2008. doi:10.1016/j.ejor.2006.11.038
3. E. K. Burke, R. S. R. Hellier, G. Kendall, G. Whitwell. Complete and robust no-fit polygon
   generation for the irregular stock cutting problem. *European Journal of Operational Research*
   179(1):27–49, 2007. doi:10.1016/j.ejor.2006.03.011
4. E. K. Burke, R. S. R. Hellier, G. Kendall, G. Whitwell. A new bottom-left-fill heuristic algorithm
   for the two-dimensional irregular packing problem. *Operations Research* 54(3):587–601, 2006.
   doi:10.1287/opre.1060.0293
5. J. Egeblad, B. K. Nielsen, A. Odgaard. Fast neighborhood search for two- and three-dimensional
   nesting problems. *European Journal of Operational Research* 183(3):1249–1266, 2007.
   doi:10.1016/j.ejor.2005.11.063
6. S. Umetani, M. Yagiura, S. Imahori, T. Imamichi, K. Nonobe, T. Ibaraki. Solving the irregular
   strip packing problem via guided local search for overlap minimization. *International
   Transactions in Operational Research* 16(6):661–683, 2009. doi:10.1111/j.1475-3995.2009.00707.x
7. C. Voudouris, E. Tsang. Guided local search and its application to the traveling salesman
   problem. *European Journal of Operational Research* 113(2):469–499, 1999.
   doi:10.1016/S0377-2217(98)00099-X
8. J. Gardeyn, G. Vanden Berghe, T. Wauters. An open-source heuristic to reboot 2D nesting research
   (sparrow). arXiv:2509.13329, version v4, 6 October 2026. Source code: https://github.com/JeroenGar/sparrow
9. J. Gardeyn, G. Vanden Berghe, T. Wauters. Decoupling geometry from optimization in 2D irregular
   cutting and packing problems: an open-source collision detection engine (jagua-rs). *INFORMS
   Journal on Computing*, 2026. doi:10.1287/ijoc.2024.1025; arXiv:2508.08341. Source code:
   https://github.com/JeroenGar/jagua-rs
10. T. Xue, L. Lu, Y. Liu, M. Wu, H. Dong, Y. Zhang, R. Han, B. Chen. GFPack++: Attention-driven
    gradient fields for optimizing 2D irregular packing. *Proc. ICCV 2025*, pp. 18014–18023.
    doi:10.1109/ICCV51701.2025.01674; arXiv:2406.07579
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
    doi:10.22144/ctujos.2023.159
15. K. Abdou, A. F. Ibrahim, K. Binder, M. F. Huber. Nest smarter, not harder: a hybrid vision-based
    deep reinforcement learning agent for packing 2D irregular geometries by rotational placement.
    *Journal of Intelligent Manufacturing* 37(4):1753–1767, 2026 (online 2025).
    doi:10.1007/s10845-025-02620-6
16. Nguyễn Hữu Trí, Nguyễn Thị Tú Trinh. Thiết kế phần mềm ghép sơ đồ phục vụ việc giác sơ đồ, tính
    định mức nguyên phụ liệu và lập lệnh cắt trong công nghệ may [Design of marker-assembly software
    for marker making, material consumption estimation and cut-order planning in garment technology].
    *Tạp chí Khoa học Trường Đại học Công Thương TP.HCM* [Journal of Science, Ho Chi Minh City
    University of Industry and Trade] 25(4):80–93, 2025. doi:10.62985/j.huit_ojs.vol25.no4.333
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
    utilization efficiency. *Eng* 6(12):368, 2025. doi:10.3390/eng6120368
22. W. K. Wong, S. Y. S. Leung. Genetic optimization of fabric utilization in apparel manufacturing.
    *International Journal of Production Economics* 114(1):376–387, 2008.
    doi:10.1016/j.ijpe.2008.02.012
23. M. Carrico et al. An inquiry into gradable zero-waste apparel design. *Sustainability*
    14(1):452, 2022. doi:10.3390/su14010452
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
    pp. 885–892. doi:10.1145/2001576.2001697
30. N. Lohmann. *JSON for Modern C++* (nlohmann/json), version 3.12.0, MIT licence.
    https://github.com/nlohmann/json

<!-- src: docs/REFERENCES.md; docs/proposal/research_notes.md (F*, L*); THIRD_PARTY.md (phiên bản, giấy phép); tiêu đề [10], [15] và tác giả [8] kiểm tra lại qua arXiv/Crossref ngày 16/12/2026; [19]: DOI trên trang tạp chí không phân giải nên ghi URL -->

### B5. Research plan and methods

#### B5.1 Objectives

**Object and scope.** The object of study is two-dimensional marker making with concave polygonal and
circular pieces, free rotation, no flipping, a hard 1 mm cutting gap, and the objective of maximising
complete sets on a fixed sheet. The qualifying round uses the Organising Committee's data, synthetic
data derived from the problem description and the ESICUP benchmarks; the final round extends this
according to the problem released there. Out of scope: per-file optimisation, personal data,
cutting-machine control.

**Overall objective.** An open-source marker-making solver that always produces valid solutions, with
a set count close to the upper bound, runs within the contest time limit on an ordinary computer, and
can be extended quickly in the final round.

*Table 5. Specific objectives and how we know they are met.*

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
is the plan for the final. They are ordered along the solver's flow (Figure 2). The detailed reasoning
behind each choice is in B2.2; here we record the methods and the alternatives that were rejected by
measurement.

**Work package 1. Problem analysis, data and independent checker** (done)

- *Objective:* understand the scoring rules exactly, so that we never submit an invalid solution (M1);
  know the characteristics of the data in order to choose the algorithm.
- *Method:* rewrite the checker exactly as the problem describes, with a geometry library different
  from the solver's (rotation + translation match, no flipping, exact distance for every pair, inside
  the sheet, complete sets), and test it with the problem's examples and hand-built failure cases
  (flipped piece, 0.999 mm gap, missing piece, nested piece). Compute statistics over all 1000 files.
- *Rationale:* under the rule "one error scores 0 points", the checker must exist before the algorithm,
  and it must be independent so that a solver bug cannot hide itself. Statistics over all files
  rather than a sample revealed where the problem statement and the data disagree (the statement says
  52–75 vertices, the data has 4–96), so the solver accepts 3–256 vertices
  <!-- src: docs/ALGO.md §1; docs/SPEC.md §1 -->.

**Work package 2. Safe geometry layer and validator** (done)

- *Objective:* guarantee gaps ≥ 1 mm by construction while staying fast enough for thousands of
  pieces (M1, M3).
- *Method:* for each piece type, compute the collision shape once (0.501 mm miter inflation with
  Clipper2 [27], area-only-adding simplification ≤ 0.25%). Collision tests run from cheap to
  expensive: uniform grid, bounding boxes, inscribed circles (the polygon's "pole" [28]) for quick
  decisions, and finally edge intersection. The validator measures exact distances on the original
  shapes with a 1.0001 mm threshold.
- *Rationale:* if the gap is checked only at the final step, any rounding error can cost the whole
  score; inflation with inscribed chords gives no "containment" guarantee (B2.4); without
  simplification, collision tests are 3.2 times slower and NFP construction 17 times slower. Of the
  three options, this is the only one that is both guaranteed and fast enough (mechanism 1).

**Work package 3. Construction with an NFP-BLF portfolio** (done)

- *Objective:* obtain a good valid solution within a few seconds as the starting point for Phase 2
  (M2, M3).
- *Method:* build NFPs via Minkowski sums, cached and shared across threads. Place all pieces of N
  sets in a 1500 mm-wide strip by the bottom-left rule; N increases or decreases one step at a time.
  Sixteen variants run in parallel, differing in angle set (by input orientation or by geometry), piece
  order and position-selection criterion; the best result is kept.
- *Rationale:* see mechanism 3a. Three alternatives were measured and rejected: a single greedy pass
  with more angles (worse), combining pieces into pairs/blocks (worse), and a 32-variant portfolio (no
  better beyond noise; Table 4).
- *Result:* n/ub_gap 0.8015 on 1000 files, at most 12.5 s.

**Work package 4. Improvement by strip shrinking and GLS** (done; research on density continues)

- *Objective:* add sets beyond Phase 1 in the remaining time (M2).
- *Method:* with N = n + 1, append one set to the end of the strip and then shrink the strip back to
  6000 mm step by step (1–2%, decreasing to 0.1% on failure). After each shrink, GLS removes overlaps:
  each step samples new positions for one piece over the whole strip and around its old position, then
  refines them with adaptive coordinate descent [29]. Several threads share the best solution. Once the
  strip has shrunk to 6000 mm, the solution goes through the validator and the search moves on to
  N + 1.
- *Rationale:* see mechanisms 2 and 3b. The alternatives (restarts, hole insertion, free-space
  repair, different shrink schedules) all failed to beat the noise (Table 4).
- *Next steps:* raise the packing density of the N = n + 1 strip. Each additional 1% of length
  compression is worth about 92 sets/1000 files (B2.3), but experiments show that compressing a few
  more tenths of a percent has not yet turned into sets; a density step of roughly ≥ 3% is needed. A
  change becomes the default only if it wins an A/B comparison on 200 files at 100 s
  <!-- src: docs/ALGO.md §14.15 mục 3, §14.17 -->.

**Work package 5. Verification, generalisation and compliance** (ongoing)

- *Objective:* every conclusion rests on reproducible numbers (M5); the solver is correct on unseen
  data (M4); the submission complies with the rules.
- *Method:* batch evaluation on fixed samples, with every output passed through the checker. The
  default is changed only when total wasted fabric falls beyond the noise level and no file
  systematically loses sets. Testing on two sets not used for tuning: the synthetic set generated from
  the problem description and the ESICUP set.
- *Rationale:* two identical runs already change the result on about 5 of 50 files because of thread
  ordering, so without measuring noise one cannot tell a real improvement from luck
  <!-- src: docs/ALGO.md §13.2, §14.15 -->. The scoring test set differs from the sample data, so test data must be generated
  from the *problem description*, not from the sample data.
- **Rule compliance and responsible AI.**
  - *Third-party code:* Clipper2 1.5.4 (Boost Software License 1.0) for inflation, Minkowski sums and
    polygon operations [27]; nlohmann/json 3.12.0 (MIT) for reading/writing JSON [30]. Neither is a
    nesting engine; the packing, search and checking algorithms were written by the team. Ideas from
    sparrow and jagua-rs were reimplemented, with no code copied.
  - *Data:* the Organising Committee's 1000 files are used only for development and evaluation and are
    not uploaded to the public repository. The ESICUP set was obtained through the sparrow repository
    (MIT for the repository; the instances are public benchmarks) and is used only to test
    generalisation. The synthetic set was generated by the team. No personal data is collected or
    processed.
  - *AI transparency:* AI tools are declared truthfully (B2.3); the solver contains no
    machine-learning component.
  - *Contest rules:* no network access at run time, no recognition of test files, no per-file tuning.
  - *Pre-existing code (Article 9.2):* the qualifying-round repository will be made public before 9:00
    on 26 December 2026 and declared as pre-existing code; we understand that this part does not count
    towards the creativity and technical scores in the final.

<!-- src: THIRD_PARTY.md; docs/REFERENCES.md (no code copied); docs/AI_USAGE.md; docs/SPEC.md §9; README.md (training data not in repo) -->

**Work package 6. Final-round plan: inheritance and extension** (9:00, 26 December – 11:00, 27 December 2026)

- *Objective:* create a new repository, inherit the qualifying-round product with a declaration, and
  develop it further according to the released problem, while keeping M1 and M3 (M6).
- *Method:* pre-existing code is not scored, so the team's value in the final lies in the *new* part.
  The existing architecture lets us devote almost all of the time to that part:
  1. *Boundaries via JSON files and the command line:* the solver, checker, evaluation tools and demo
     interface exchange data only through files; replacing one part does not break the others.
  2. *Validity layer separated from the optimisation layer* (mechanism 1): new geometric rules touch
     only the geometry layer and the checker.
  3. *Checker first, solver second:* every prototype is measured against the new rules from the start.
  4. *Existing batch evaluation and demo interface* for measurement and demonstration.

  All code for the extension will be written during the final; before 26 December the team only
  analyses scenarios and rehearses the procedure.

*Table 6. Extension scenarios analysed (hypothetical; the actual problem may differ).*

| Scenario | What needs to change | Why the cost is low |
|---|---|---|
| Different sheet size, cutting gap or number of piece types | Input parameters | Already run on other sheet sizes (synthetic set, ESICUP) |
| Grain line (rotation by 0°/180° only) | Angle set | The portfolio already has the policy "input orientation + {0°, 180°}" |
| Minimise marker length for a given size ratio (common practice in Vietnam [18]) | Stopping condition of Phase 2 | Phase 2 is a strip shrinker already (mechanism 2) |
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
