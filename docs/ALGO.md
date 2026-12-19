# ALGO — chosen algorithm (task 3)

Status: decided by task 3 from measurements in `research/` (raw numbers: `research/results.md`).
Read with `docs/SPEC.md` (problem, geometry model §5) — this file refines SPEC §6 and is the
implementation reference for tasks 4, 5 and 7.

## 0. Decisions at a glance

| Question | Decision | Evidence (research/results.md) |
|---|---|---|
| Collision representation | **Hybrid.** Construction uses **no-fit polygons (NFP)** built with Clipper2 Minkowski sums on a discrete rotation set; local search and the validator use **direct polygon–polygon tests** (uniform-grid broad phase, pole fail-fast, edge test filtered to the AABB-overlap box, point-in-polygon for containment). | NFP-BLF prototype: exact contact positions, 0 invalid layouts in all 732 validated prototype layouts after the NFP cleanup and candidate verification. Direct test in C++: 0.48 µs per near pair on simplified shapes. |
| Gap handling | Two inflated shapes per type: `colShape` = outward-simplified miter offset by 0.501 mm, `nfpShape` = `colShape` offset outward by 0.001 mm (miter). Pieces are feasible when `colShape`s do not intersect; the validator checks the original shapes at ≥ 1.0001 mm. | Miter/square joins are circumscribed, so the offsets are supersets of the exact 0.5 mm offset. The 0.5 mm offset costs 1.0–2.9 % of the set area (mean 1.6 %). |
| Simplification | **Inflation-only greedy simplification with a 0.25 % area budget** (jagua-rs style). No convex decomposition. | Vertices fall from 41.4 to 14.0 on average (p90 24). The C++ collision test is 3.2× faster and NFPs are 17× faster. BLF density drops 0.3 pp, which is inside the noise. 2 % costs 0.7–1 pp. |
| Rotations | **Small discrete sets, chosen per portfolio variant.** `in4` = input angle + k·90° is the main policy; `in2` = input + {0°, 180°}. Two geometric policies are insurance against rotated hidden outlines: `hull4` (longest convex-hull edge on x, + k·90°) and `mbr4` (long side of the min-area bounding rectangle on x, + k·90°). Circles use {0}. Phase 2 samples from the start variant's set; continuous fine rotation is optional (flag, task 7 decides by benchmark). | n-search on 32 files, mean n/ub_gap: in4 0.788–0.790, in2 0.773, mbr4 0.737, union of all (`mix`) 0.737. Greedy placement picks bad tilts when offered more angles (8 angles −0.2 pp, ±3° tilts −0.7 pp density). The input orientation of the training pieces is grain-aligned and cannot be recovered from geometry (MBR or dominant edge direction is within 0.5° of it for only 40 % of pieces). |
| Construction | **NFP bottom-left-fill on the joint item list of N sets (area or length descending)** in a strip of width 1500. n0 is the largest N with used length ≤ 6000. It runs as a **portfolio** of variants (rotation policy × order × placement criterion), one per thread, and keeps the best. | 32 files: best single variant n/ub_gap 0.790, portfolio of 6 variants 0.800 (utilisation 76.4 %). At fixed N, best of 45 variants gives 78.6 % strip density against 75.6 % for one. 180° pair clusters (−2 pp) and set-by-set order (−1.3 pp) are rejected. |
| Improvement | **Strip-shrink exploration + guided local search (GLS) overlap minimisation** in the style of sparrow (Gardeyn, Vanden Berghe & Wauters 2025). Target N = best+1: append one set at the right end, then shrink the strip toward 6000 while separating overlaps. On success, go to N+1. Use the pole-based overlap proxy and GLS pair weights. | Python PoC (9 instances, 72–102 pieces, 900 s): density +2.1 to +19.4 pp over BLF, 0 gap violations; +3.6 pp mean where BLF was already ≥ 75 %, still rising at the end. Set-cluster tiling never beat joint packing (12 files). |
| Threads | Phase 1 runs a portfolio of BLF variants. Phase 2 runs independent explorer workers that share the best solution. With `--threads 1` the same algorithm runs serially. | — |
| Stop | n = `ub_gap` (provable), time limit, or optional stall rule. | — |

## 1. Data facts that drive the design (1000 training files)

| Quantity | Range (p10 / median / p90) |
|---|---|
| A_set | 201 518 – 1 350 210 mm² (246 k / 420 k / 745 k) |
| pieces per set / types | 9–40 (15 / 25 / 35) / 6–16 |
| ub = ⌊L·W / A_set⌋ | 6–44 (12 / 21 / 36) |
| ub_gap (see below) | 6–43 (11 / 21 / 35); lower than ub in 361 files |
| pieces on the sheet at ub | 180–1428 (299 / 483 / 832) |
| vertices per piece | 4–96, mean 41 (the statement says 52–75; the code must accept 3–256) |
| largest piece, min-area bounding rectangle | length 326–561 mm, width 104–249 mm (≤ 583 mm diameter, so every piece fits across W at any angle) |
| area / convex-hull area | weighted mean ≈ 0.89 (pieces are mostly convex-ish, with some deep notches) |
| one set as a share of the sheet | 2.2 %–15 %, so each extra set needs that much more utilisation |
| input orientation | the longest edge lies within 1° of an axis for 42 % of pieces and within 5° for 79 % (grain-aligned patterns) |

**Gap-aware upper bound.** With exact 0.5 mm offsets, the inflated pieces are pairwise
interior-disjoint and lie inside the sheet grown by 0.5 mm on every side. So
`ub_gap = ⌊(L+1)(W+1) / Σ q·(A + 0.5·perimeter + π·0.25)⌋` is a valid upper bound and the solver
stops when it reaches it. Inflation costs 1.04–2.88 % of A_set (mean 1.61 %).

**Orchestrator correction.** `A + 0.5·perimeter + π·0.25` (Steiner) is exact only for convex
pieces; at reflex corners the true 0.5 mm offset has *less* area, so this formula can make
`ub_gap` too small and stop the solver below a feasible n. In the solver, compute the inflated
area per type from a Clipper2 **round** offset by 0.5 mm (its inscribed arcs give a lower bound
on the true offset area), use that in `ub_gap`, and never let `ub_gap` exceed `ub`. The Steiner
version in `tools/bench.py` is only a reporting metric.

## 2. Geometry model and tolerances (refines SPEC §5)

Units are mm, in double precision. Clipper2 works on int64 with scale `K = 1e4` (0.1 µm).

**Local frame.** For each type, `c` = shoelace centroid of the input polygon `P`, and
`local = P − c`. A placement is `(θ, p)`: world = `p + Rot(θ)·local`, so `p` is the world
position of the centroid. Output vertex `i` is `Q_i = p + Rot(θ)·(P_i − c)`, computed from the
original input vertices in double and printed with `%.12f`. Circles have `local` = the centre,
and the output `center = p`.

**Shapes per type** (computed once, in the local frame):

1. `orig` — the input polygon in the local frame. Used for containment, the final validator and output.
2. `colShape` — `simplifyOutward(inflateMiter(orig, 0.501), 0.0025)`. Clipper2 `InflatePaths` with
   `JoinType::Miter`, `miter_limit = 2` (beyond the limit Clipper squares the corner at distance δ
   from the vertex, which is tangent to the true arc, so the result is still a superset),
   `EndType::Polygon`, **precision 4** (the `PathsD` overload defaults to 2, a 0.01 mm grid, which
   is coarser than the safety margin, so always pass 4). If the offset returns several loops, keep
   the outer loop only (filling a closed-up inlet keeps it a superset). This shape is a superset of
   the exact 0.501 mm offset and is used by every collision test (phase 2, BLF verification).
3. `nfpShape` — `inflateMiter(colShape, +0.001)`. An outward miter offset is a superset of the exact
   dilation, so `nfpShape ⊇ colShape ⊕ disk(0.001)`. Every BLF contact (touching `nfpShape`s)
   therefore leaves ≥ 2 µm between `colShape`s, and the direct test never rejects a true BLF
   contact. Used only for NFPs in phase 1. Do not derive `colShape` from `nfpShape` by an *inward*
   miter offset: at reflex corners an inward miter is a subset of the exact erosion, so the
   superset guarantee would break by up to 0.4 µm. When `colShape` has more than 48 vertices,
   `nfpShape` is built from `simplifyOutward(colShape, 0, 48)` instead (still a superset; §14.14).
4. `poles` — up to 10 inscribed circles of `colShape`. Algorithm: polylabel (Agafonkin 2016)
   with previous poles treated as holes. Stop at 10 poles, at 90 % area coverage, or when the next
   radius is < 5 % of the first. Used for fail-fast collision and the overlap proxy.
5. `diam` = 2·max‖v‖ over `colShape` vertices; `lam` = √area(convex hull of `colShape`).
6. Circle types: `nfpShape` / `colShape` are regular 32-gons that circumscribe the circle of radius
   r+0.502 / r+0.501 (vertex radius R / cos(π/32)). There is one pole (r+0.501), `R_t = {0}`, and
   the validator is analytic.

**Outward simplification** (`simplifyOutward(ring, frac)`). Greedy loop. At each step, list every
elementary operation that only adds area:
(a) remove a reflex or collinear vertex b (adds triangle a-b-c);
(b) remove a convex edge b–c whose neighbours a–b and c–d are both convex, by extending a→b and d→c
to their intersection q (q must lie beyond b on ray a→b and beyond c on ray d→c; adds triangle b-q-c).
Take the operation with the smallest added area whose result is still a simple polygon. Stop when
the next one would push the cumulative added area above `frac·area(original ring)` or when 4
vertices are left. Each accepted result is the old polygon ∪ a triangle that lies outside it, so
the result is always a superset (Gardeyn et al. 2025, jagua-rs, use the same idea).
Implementation: O(n²) per step is fine (n ≤ 256, run once per type).

**Feasibility semantics.**

* Search: a layout is feasible when no two `colShape`s intersect (touching counts as intersecting,
  which is conservative) and every `orig` lies inside the container.
* Containment is never penalised. Every sampled position is clamped into the inner-fit rectangle
  `IFP(t, θ) = [−minx(θ)+1e-7, Lc − maxx(θ)−1e-7] × [−miny(θ)+1e-7, W − maxy(θ)−1e-7]`, where
  min/max come from `orig` rotated by θ and `Lc` is the current container length.
* Final validator (original shapes, double): every pair has distance ≥ **1.0001**; every vertex
  lies in [−1e-9, L+1e-9] × [−1e-9, W+1e-9]; circles are checked analytically. By construction
  the distance is ≥ 1.002 minus Clipper rounding (~0.3 µm), so the validator should never fire.
  If it does, drop the offending sets (§6) rather than output a violation.
* The checker allows 1 − 1e-6 and [−1e-6, L+1e-6]. Printing with 12 decimals moves coordinates by
  ≤ 5e-13, and the checker's rigid fit by ~1e-10, both negligible against our margins.

## 3. Pipeline and time budget (default `--time 100`, 16 threads)

```
read JSON ─► preprocess types ─► PHASE 1: BLF portfolio ─► PHASE 2: shrink+GLS for N=best+1,+2… ─► validate ─► write
             (shapes, R_t,        (threads = variants,       (threads = explorer workers,
              poles, ub_gap)       N-search per variant)       shared incumbent)
```

| Step | Budget | Notes |
|---|---|---|
| Parse + preprocess | ≤ 0.5 s | inflate/simplify/poles per type (≤ 30 types), ub_gap |
| Phase 1 (construction) | until all variants finish or **12 s** | NFP cache shared (lazy, thread-safe) |
| Phase 2 (improvement) | until `time − 2.5 s` | stops early when N = ub_gap |
| Validation + output | ≤ 1 s (reserved 2.5 s) | validator ~0.1–0.5 s for 1400 pieces |

A watchdog checks the clock in every inner loop (at least every 10 ms). The best validated solution
is always kept, so the program can exit at any moment with a valid answer (initially the empty
layout, n = 0).

## 4. Phase 1 — NFP bottom-left-fill portfolio (task 5)

**Items.** For a target N: all pieces of N sets (q_t·N copies of each type), sorted by the variant's
order. Set labels are assigned only at output (§6).

**Kinds and NFPs.** kind = (type t, angle index a). `NFP(kA, kB)` is the set of offsets
`p_B − p_A` where `nfpShape(kB)` would overlap `nfpShape(kA)`. With A = rotated `nfpShape` of kA
and B = rotated `nfpShape` of kB, both as Path64 at scale K:

```
loops = Union( MinkowskiSum(A, −B, closed=true)   // Clipper2: union of edge quads = sum of boundaries
               ∪ (A − B[0]) ∪ (−B + A[0]) , NonZero)   // fill the interior (the quads only cover the boundary band)
loops = SimplifyPaths/Union again with NonZero         // split bow-ties into simple loops
drop hole loops with |area| < 100 mm²                  // sliver artefacts; dropping a hole only enlarges the forbidden set (safe)
```

Cache NFPs in a thread-safe map keyed by (kA, kB), computed lazily (or eagerly in parallel when
Σ_t|R_t| ≤ 64). Measured on simplified shapes: ~30 NFP vertices, 1.7 ms each in pyclipper
including Python overhead; expect ≤ 0.3 ms in C++. On unsimplified shapes they cost 30 ms each,
which is why simplification is mandatory.

**Strip-region BLF.** The container is [0, Lmax] × [0, W] with Lmax = 3·L, so the strip is
effectively unbounded. `R_t` is the angle list of type t under the variant's policy. For an item of type t, for each angle a in `R_t`:

1. `IFP` rectangle for (t, a) (above, in K units, shrunk by 1 unit).
2. The reference x-axis is cut into strips of width `S_w = 120 mm`. Start at strip `ptr[kind]`
   (initially the strip that contains IFP.x0). Free space only shrinks, so a strip that was empty
   for a kind stays empty.
3. region = `(IFP ∩ strip) − ∪_j (NFP(kind_j, kind) + p_j)` over placed parts j whose translated
   NFP bounding box meets the strip rectangle. Use a Clipper64 Difference with NonZero. Find
   candidate j quickly with x-buckets of placed parts (bucket width S_w by world `nfpShape`
   x-range).
4. If the region is empty, set `ptr[kind]++` and repeat. Otherwise sort the region vertices by
   (x, y) and take the first one that passes verification: the direct `colShape` collision test
   against grid neighbours. This is a safety net against Clipper artefacts. In the prototype,
   before the bow-tie cleanup, 1 layout in 168 contained an overlap. After the cleanup, and with a
   3 µm tolerance for rounding-level contacts, no candidate was rejected. Because
   `nfpShape = colShape ⊕ 0.001`, a true contact keeps ~2 µm of clearance in `colShape` geometry,
   so the direct test accepts it without any tolerance tuning.

Choose the angle by the criterion of the variant: `right` = minimise `p.x + maxx_orig(θ)` (the
rightmost point of the piece), `left` = minimise `p.x + minx_orig(θ)`. Break ties by lower
`p.y + miny_orig(θ)`. Commit the placement: add it to the placed list, the x-buckets and the
collision grid.

**N-search per variant.** N starts at `clamp(round(0.79·ub_gap), 1, ub_gap)` (measured mean n/ub_gap 0.79). Run BLF(N). If the
used length ℓ ≤ 6000, try N+1, otherwise N−1. Stop at the first change of sign or at ub_gap. The
result is `n_v` and every layout it built, keyed by N: `F_v` for `n_v` (feasible) and the strip
layouts with ℓ > 6000, which are phase 2 starts. Use at most 5 BLF runs per variant.

**Variants** (thread k runs variant k mod 16; deterministic list):

| # | rotation policy | order | criterion | measured n/ub_gap (32 files) |
|---|---|---|---|---|
| 0 | in4 | area desc | right | 0.788 (best or tied on 25/32 files) |
| 1 | in4 | length desc (longest MBR side) | right | 0.790 (24/32) |
| 2 | in2 | area desc | right | 0.773 (14/32) |
| 3 | in4 | area desc | left | 0.773 (14/32) |
| 4 | in2 | length desc | right | — |
| 5 | hull4 | area desc | right | — (insurance for rotated inputs) |
| 6 | mbr4 | area desc | right | 0.737 (9/32) |
| 7 | in4 | area desc, seeded perturbation | right | — |
| 8–15 | variants 0–7, with the order perturbed by the thread's seed: walk the list and swap neighbouring items of *different* types with p = 0.15 (swapping identical pieces changes nothing) | | | |

Variants differ by ±2–3 pp of density on a single file, in both directions (BLF is chaotic). The
portfolio maximum gains about +0.01·ub_gap in n over the best single variant, and +3 pp density
at fixed N. Do not offer the union of all angle policies to one greedy run. "mix" scored 0.737
because the greedy right-edge criterion then picks slightly tilted angles that break the
complementary shapes of grain-aligned pieces.

**Complexity.** Per placement: |R_t| × (≥ 1) region computations, each a Clipper difference with
~10–40 clip loops of ~30 vertices, roughly 50–200 µs. That is 0.5–2 ms per placement and
0.3–3 s per BLF run for 200–1400 pieces. The Python prototype takes 1–15 s per run.

## 5. Phase 2 — strip-shrink + GLS overlap minimisation (task 7)

Adapted from sparrow (Gardeyn, Vanden Berghe & Wauters 2025). That method turns length
minimisation into a sequence of feasibility problems and removes collisions with guided local
search (Voudouris & Tsang; for nesting see Egeblad et al. 2007 and Umetani et al. 2009).

### 5.1 State and data structures

* `Item {type, angle θ (double; usually one of R_t), p (centroid), cached world colShape ring + AABB + world poles}`.
* `Grid`: uniform cells of `cell = max(40, 0.5·median diam)` mm over [0, 3L] × [0, W]. Each cell
  holds a `vector<int>` of item ids whose `colShape` AABB touches it; a stamp array dedupes
  query results.
* `pairs`: hash map (i<j) → current overlap `o_ij` for colliding pairs, and per-item partner lists.
  Total `z = Σ o_ij`.
* `w`: hash map (i<j) → GLS weight ≥ 1 (absent means 1). Reset at the start of every `separate`.
* Container length `Lc`. Every pose is clamped into `IFP(t, θ, Lc)`.

### 5.2 Overlap proxy (sparrow, eq. 5–7)

Compute it only when the exact test says the `colShape`s collide (otherwise 0):

```
for every pole pair (a in A, b in B) in world coordinates:
    δ  = r_a + r_b − |c_a − c_b|
    ε  = 0.01 · max(diam_A, diam_B)
    δ' = δ                     if δ ≥ ε
         ε² / (−δ + 2ε)        otherwise          // continuous, > 0, so collisions in pole-free ears still count
    α += δ' · min(2 r_a, 2 r_b)
o_AB = sqrt(α) · sqrt(lam_A · lam_B)
```

### 5.3 Collision test (shared with BLF verification and the validator's broad phase)

`collide(A, B)`: (1) AABB overlap, else false. (2) Pole fail-fast: if any pole pair overlaps
(`|c_a − c_b| < r_a + r_b`), true. (3) Restrict to edges whose bounding box meets the
AABB-intersection box; test edge pairs with an orientation-based closed-segment test, early exit.
(4) No edge crossings: test whether A's first vertex is inside B or B's first vertex is inside A
(ray casting). Measured: 0.48 µs per near pair at 25 vertices and 1.5 µs at 82 vertices
(filtered), versus 12 µs naive.

### 5.4 Move: `searchPosition(i)`

1. `best` = evaluate the current pose.
2. Evaluate **32 diverse samples**: θ uniform in R_t and p uniform in IFP(t, θ, Lc).
3. Evaluate **32 focused samples**: θ = current with probability 0.8, else uniform in R_t;
   p = current + uniform([−0.5·diam, 0.5·diam]²), clamped into the IFP.
4. Keep the 3 best distinct poses (different θ, or |Δp| > 0.1·diam). Refine each with adaptive
   coordinate descent (in the spirit of Loshchilov et al. 2011): steps `sx = sy = 0.1·diam`. Try
   ±x, ±y in random order and accept the first improvement, then multiply that axis's step by 1.5
   (cap 0.5·diam). When no direction improves, halve both steps. Stop when steps < 0.01 mm, after
   60 evaluations, or when the value reaches 0. If `--free-rot` is on, also try θ ± Δθ
   (Δθ from 1° down to 0.02°).
5. Move item i to the best pose found. The current pose is a candidate, so the weighted value never
   increases.

Evaluate a pose with `Σ_j w_ij · o_ij` over grid neighbours j. Pass the current best as an upper
bound and abandon the evaluation as soon as the partial sum exceeds it.

### 5.5 `separate(state, Lc)` — GLS

```
w := {}                       // all weights 1
best := state, zbest := z(state)
strikes := 0
while strikes < Kmax (=3):
    noImp := 0; improved := false
    while noImp < Nmax (=200 exploration, 100 final squeeze):
        C := items with any collision; if C empty: return FEASIBLE(state)
        for i in shuffle(C): searchPosition(i)
        // GLS weights (sparrow Alg. 8): e_max = max o_ij over colliding pairs
        for colliding (i,j): w_ij := max(1, w_ij · (1.2 + 0.8 · o_ij / e_max))
        for other stored (i,j): w_ij := max(1, 0.95 · w_ij)
        if z(state) < zbest: best := state; zbest := z; noImp := 0; improved := true
        else noImp++
        if timeUp(): return best (infeasible)
    strikes := improved ? 0 : strikes + 1
    state := best (keep w)
return INFEASIBLE(best)
```

### 5.6 `explore(N)` — strip shrink toward L = 6000

```
F := feasible layout for N-1 sets (incumbent) ; G := F + one more set appended to the right
     (BLF of the new set's pieces in [ℓ(F)+1.002, ∞) × [0, W], the existing pieces as a wall)
     — for the first N = n0+1, worker k uses variant (k mod 16)'s phase-1 BLF layout for exactly
       n0+1 sets if its N-search produced one; otherwise it appends a set to the incumbent as above
ℓbest := used length of G (feasible as a strip packing); bestFeas := G; r := 1 %
loop until timeUp:
    if ℓbest ≤ L: publish N as solved (validate first); return
    ℓtry := max(L, ℓbest·(1−r))
    s := bestFeas; s.Lc := ℓtry; clamp every item into its IFP (items beyond ℓtry slide left)
    if separate(s, ℓtry) is feasible: bestFeas := s; ℓbest := used length(s); r := min(2 %, 1.5·r)
    else: r := max(0.1 %, r/2); fails++
        if fails ≥ 3 at r = 0.1 %: disrupt bestFeas (swap the poses of two large items of different
        types whose AABBs are similar, then separate at ℓbest to restore feasibility); fails := 0
```

`used length` = max over items of `p.x + maxx_orig(θ)`.

### 5.7 Threads, determinism, stopping

* **Workers.** T = `--threads` (default = hardware threads, capped at 16). Worker k owns its state
  and an RNG seeded with `splitmix64(seed, k, N)`. For the first N (= n0+1), each worker picks its
  start as described in §5.6. All workers explore the same N. The first worker that reaches ℓ ≤ 6000
  validates and publishes (mutex + atomic `solvedN`). Workers poll `solvedN` once per GLS
  iteration and restart on `solvedN+1` from the published layout, each appending the new set with
  its own seeded order.
* **Determinism.** `--seed` fixes every RNG. `--threads 1` plus an iteration budget (`--iters`,
  for tests) is bit-reproducible. With a time budget the result depends on how far the search
  got. That is acceptable for the contest and documented.
* **Stopping.** N = ub_gap (no better answer exists). Time = `--time − 2.5 s`. Optional
  `--stall S`: stop if ℓbest has not improved by ≥ 0.05 % for S seconds (default off; see §11,
  question 2).

### 5.8 Cost estimate

One evaluation = grid query (~6–10 neighbours) × (AABB + poles + ~0.3–0.5 µs narrow phase), so
about 2–5 µs. One move is about 64 samples + 3·60 descent evaluations ≈ 250 evaluations ≈ 1 ms.
One GLS iteration moves the colliding items (typically 10–60), so 10–60 ms. The Python PoC
reached ~4 k evaluations/s. The C++ target is ≥ 300 k/s per thread, about 100× more search per
second; task 7 must measure and report it.

## 6. Set assignment, validation, output (tasks 4/5)

* **Set ids.** For each type t, sort its placed copies by (x, y) and give copy k the set
  `k / q_t + 1`. Every set is complete by construction (the layout holds exactly N·q_t copies of
  type t).
* **Validator** (`validate()`; task 4). (1) Recompute every Q from (θ, p) and the input
  vertices. (2) Rigid-fit self-check in checker style (vertex mean + complex rotation): deviation
  ≤ 1e-9. (3) Bounds within [−1e-9, L+1e-9] × [−1e-9, W+1e-9]. (4) Grid broad phase over
  AABBs grown by 1.0001. (5) For each candidate pair, the exact polygon distance (0 if edges cross
  or one contains the other; otherwise the minimum segment–segment distance) must be ≥ 1.0001.
  Circle–polygon uses the centre-to-polygon distance minus r (0 if the centre is inside);
  circle–circle is analytic. (6) Set completeness.
* **Repair.** While violations remain, drop the set id that appears in the most violating pairs.
  This always ends with a valid layout (n may drop). Log it loudly: it means a bug.
* **Output.** `{"placements":[{"set_id", "piece_id", "vertices": [[x,y],…]} | {"set_id", "piece_id", "center": [x,y]}]}`
  with `%.12f`. Print the summary to stderr: n, ub, ub_gap, utilisation, phase-1 n0, time.

## 7. Evidence summary (details and raw tables in `research/results.md`)

* Simplification at 0.25 %: 41.4 → 14.0 vertices; area +0.16 % mean / 0.25 % max; NFP 30 → 1.7 ms;
  C++ collision 1.54 → 0.48 µs.
* BLF (Python prototype, 12 diverse files, fixed N ≈ 0.75·ub_gap, 3 order seeds): strip density
  75–78 % per variant, 78.6 % best-of-portfolio. 0 invalid layouts after NFP cleanup and candidate
  verification.
* BLF n vs ub_gap (32 files): best single variant 0.790, 6-variant portfolio **0.800** (utilisation
  76.4 %); input-orientation variants 0.800 against geometric-only 0.744.
* GLS proof of concept (Python, 900 s, 72–102 pieces): every instance improved, by +2.1 to +19.4 pp
  (mean +8.0; +3.6 where BLF ≥ 75 %); 0 gap violations on the original shapes.
* Set-cluster tiling (k sets packed alone and repeated): never better than joint packing (equal on
  4 of 12 files, worse on 8).

## 8. Expected results, risks, fallbacks

**Expected.** Phase 1 alone: utilisation ≈ 76 %, n ≈ 0.80·ub_gap. That is the measured Python
portfolio; C++ should match it, since it is the same algorithm. Phase 2 in C++ for ~45 s: the PoC
and the compute scaling (results.md §6) suggest **+3 to +5 pp**, so 79–82 % and n ≈ 0.84–0.87·ub_gap.
In sets: about +1 on the median file (one set = 4.7 % of the sheet), +1 to +2 on small-A files
(2.2–3 % per set), often +0 on the largest sets (9–15 % per set). The stretch goal after tuning is
≥ 85 %. Trouser markers in the literature reach 88–92 % (sparrow on TROUSERS: 91.7 % in 20 min,
64 pieces, no gap), but we have a 1 mm gap (−1.6 % area), 60 s and 5–20× more pieces.

| Risk | Mitigation / fallback |
|---|---|
| GLS too slow on 800–1400 pieces | Window mode: only items with x > ℓtry − 2·W may move and diverse samples are drawn from that window; the rest are static obstacles in the grid. Lower sample counts (16+16). |
| Clipper NFP artefacts (slivers, bow-ties) | Cleanup + candidate verification with the direct test + final validator. Never trust a region vertex alone. |
| Validator finds a violation | Drop sets (n−1), keep the earlier validated incumbent; the bug is logged. |
| Hidden tests: circles, 256-vertex outlines, 30 types | Circles are 32-gons in search and analytic in the validator. Simplification keeps vertex counts low. Every policy has ≤ 4 angles per type, so one policy needs at most (4·30)² = 14 400 NFPs, built lazily (~0.2 ms each in C++), and only the pairs that actually meet. |
| Rotated hidden outlines | The input orientation is the strongest prior on training data. If the hidden outlines are randomly rotated, only the geometric variants (hull4, mbr4) stay meaningful, and they are measured ~5 % worse (n/ub_gap 0.744 against 0.800). Phase 2, especially with `--free-rot`, should recover part of that. Keep the two geometric variants in the portfolio. |
| Unknown timing method / slower judge machine | `--threads` and `--time` flags; the watchdog keeps an answer ready; default 100 s, 20 s under the limit. |
| Phase 2 not ready in time | Phase 1 alone is a complete, validated solver (task 5 DoD). |

## 9. Implementation briefs

### Task 4 — geometry core + strict validator (Careful)

Files: `solver/src/geom/{vec.hpp, polygon.hpp/.cpp, offset.hpp/.cpp, poles.hpp/.cpp}`,
`solver/src/collide/{collide.hpp/.cpp, grid.hpp/.cpp}`, `solver/src/validate/validate.hpp/.cpp`,
`solver/src/io/{problem.hpp/.cpp}` (problem model + JSON read/write), tests in
`solver/tests/`. Add the new sources to CMake (`nest` and `nest_tests`). No new dependencies.

```cpp
namespace geom {
struct Vec2 { double x, y; };               // + - * dot cross, norm
using Ring = std::vector<Vec2>;             // CCW, no closing duplicate
struct AABB { double x0, y0, x1, y1; };
struct Circle { Vec2 c; double r; };
double signedArea(const Ring&);
Vec2   centroid(const Ring&);               // shoelace centroid
Ring   rotated(const Ring&, double theta);  // about the origin
Ring   transformed(const Ring&, double theta, Vec2 t);   // t + Rot(theta)*v
AABB   bounds(const Ring&);
bool   isSimple(const Ring&);
bool   pointInPolygon(const Ring&, Vec2);   // ray casting; boundary may go either way (document it)
bool   segmentsIntersect(Vec2 a, Vec2 b, Vec2 c, Vec2 d);   // closed segments, collinear overlap = true
double segSegDistance(Vec2 a, Vec2 b, Vec2 c, Vec2 d);
double polygonDistance(const Ring& A, const Ring& B);       // 0 if they intersect or one contains the other
double circlePolygonDistance(Circle, const Ring&);           // 0 if overlapping or containing
Ring   inflateMiter(const Ring&, double delta, double miterLimit = 2.0); // Clipper2, precision 4, outer loop
Ring   simplifyOutward(const Ring&, double maxAreaFrac);    // §2, always a superset
std::vector<Circle> poles(const Ring&, int maxPoles = 10, double coverage = 0.9);
enum class AnglePolicy { In4, In2, Hull4, Mbr4 };
std::vector<double> policyAngles(const Ring& orig, AnglePolicy);  // §0: R_t for one variant (radians, deduped within 1°)
}
namespace collide {
struct Shape { geom::Ring ring; geom::AABB box; std::vector<geom::Circle> poles; double diam, lam; };
Shape placed(const Shape& local, double theta, geom::Vec2 p);
bool  collide(const Shape&, const Shape&);                   // §5.3
double overlapProxy(const Shape&, const Shape&);             // §5.2, call only if collide()
class Grid { public: Grid(double cell, geom::AABB area); void insert(int id, geom::AABB); void erase(int id);
             void update(int id, geom::AABB); void query(geom::AABB, std::vector<int>& out) const; };
}
namespace validate {
struct Placement { int type; double theta; geom::Vec2 p; int setId; };
struct Violation { int a, b; double dist; std::string what; };
struct Report { bool ok; double minGap; std::vector<Violation> v; };
Report check(const Problem&, const std::vector<Placement>&, double gapReq = 1.0001);
std::vector<Placement> dropViolatingSets(const Problem&, std::vector<Placement>);
}
```

Tolerances: see §2. `PieceType` (in `io/problem.hpp`) holds id, quantity, circle flag/radius,
`orig` (local frame), centroid `c`, `nfpShape`, `col` (`collide::Shape`), and the four angle lists. Problem holds L,
W, types, A_set, ub, ub_gap.

Unit tests (assert-based, in `nest_tests`):
* area/centroid on squares and L-shapes;
* rotation round-trip;
* segment intersection cases (cross, touch at an endpoint, collinear overlap, disjoint);
* `polygonDistance` against hand values (two squares 1 mm apart give exactly 1; nested gives 0;
  a notch case);
* `inflateMiter`: the result contains every point of the exact offset (sample 10 000 boundary
  points of the true offset and test containment);
* `simplifyOutward`: superset (every original vertex inside or on the result, and no result edge
  crosses the original), area increase ≤ frac, simple result, on all piece types of 20 training
  files;
* `poles` lie inside and do not overlap;
* `collide` agrees with `polygonDistance == 0` on 10 000 random near pairs of real pieces;
* the validator flags a gap of 0.9999 and passes 1.0001;
* circles.

**DoD.** All tests are green. Generate ≥ 200 random layouts (a Python script in `tools/tests/`
may build them; include near-1 mm pairs at 0.999 / 1.0 / 1.001 mm, nested pieces, and pieces
touching the sheet edge). `validate::check` and `tools/checker.py` agree on validity on every
layout, except that layouts with a gap in [1 − 1e-6, 1.0001) must be rejected by ours and
accepted by the checker. Verify with `build/nest_tests.exe` and a pytest that runs the C++
validator through a small CLI mode (`nest --validate in.json out.json`).

### Task 5 — NFP-BLF constructive + CLI (Medium)

Files: `solver/src/place/{nfp.hpp/.cpp, blf.hpp/.cpp, portfolio.hpp/.cpp}`, `solver/src/main.cpp`.

```cpp
namespace place {
struct Kind { int type; int angleIdx; };
class NfpCache { public: const Paths64& get(Kind fixed, Kind moving); };   // §4, thread-safe, lazy
struct Layout { std::vector<validate::Placement> items; double usedLength() const; };
struct BlfConfig { int policy; int order; bool critRight; uint64_t seed; };
// Place all pieces of N sets in [x0, 3L] x [0, W] after `fixed` (already placed, treated as obstacles).
std::optional<Layout> blf(const Problem&, NfpCache&, int N, const BlfConfig&, const Layout* fixed = nullptr, double x0 = 0);
struct VariantResult { int n; Layout feasible; std::map<int, Layout> strips; };  // n, layout(n), every BLF strip layout built (by N)
VariantResult searchN(const Problem&, NfpCache&, const BlfConfig&, Deadline);
}
```

* `blf` implements §4 exactly: strip regions, pointers, x-buckets, vertex order, verification
  through `collide::collide` with grid neighbours, angle choice by criterion.
* `portfolio`: T threads take variants 0..15 (§4 table) round-robin. Return the best n, prefer
  shorter `usedLength` on ties, then the lowest variant index (deterministic). Pass every
  variant's strip layouts on to phase 2 (§5.6 picks the starts).
* CLI: `nest in.json out.json [--time S=60] [--seed K=1] [--threads T=hw] [--phase1-only]
  [--iters N] [--free-rot 0|1] [--stall S=0] [--validate]`. Print the summary to stderr.
* Always validate before writing. On an exception or timeout, write the best validated layout
  (maybe empty).

**DoD.** 20 training files (include 376, 749, 563, 119, 902): every output is valid according to
`tools/checker.py`, each run takes < 10 s with `--phase1-only`, mean n/ub_gap ≥ 0.78, and the
results are recorded in a table. Test unit: an NFP of two squares equals the analytic square sum;
points on random rays agree with `collide` (as `research/test_nfp.py` does). Verify with
`tools/bench.py` once task 6 exists, or with a loop over the 20 files plus `checker.py`.

### Task 7 — improvement (Heavy)

Files: `solver/src/opt/{state.hpp/.cpp, gls.hpp/.cpp, explore.hpp/.cpp}`.

```cpp
namespace opt {
struct Params { int nDiv = 32, nFoc = 32, nRefine = 3, cdMaxEval = 60; int kMax = 3, nMaxExplore = 200, nMaxFinal = 100;
                double mU = 2.0, mL = 1.2, mD = 0.95, eps = 0.01, r0 = 0.01, rMin = 0.001, rMax = 0.02; bool freeRot = false; };
class State { /* items, grid, pair overlaps, weights, Lc, RNG */ };
bool separate(State&, const Params&, Deadline);          // §5.5, true if feasible
std::optional<place::Layout> explore(const Problem&, const place::Layout& start, int N, const Params&, uint64_t seed, Deadline, std::atomic<int>& solvedN);
place::Layout improve(const Problem&, const place::PortfolioResult&, const Params&, int threads, uint64_t seed, Deadline);  // §5.7
}
```

* Implement §5 exactly first and tune later. Each tuning change must be justified by `bench.py`
  numbers on a fixed sample of ≥ 50 files.
* Every published N goes through `validate::check` before it replaces the incumbent.
* Measure and report: evaluations/s per thread, time to n0+1, the final n distribution.

**DoD.** Bench on 100 files with default flags: 100 % valid by `tools/checker.py`; every run
≤ 60 s wall (never > 62 s); mean n strictly above task 5 on the same files; ≥ 30 % of files gain
≥ 1 set; no file loses a set (phase 1 is the floor). With `--threads 1 --iters N --seed K` two
runs produce identical output files. Verify with `tools/bench.py --sample 100`, comparing against
task 5's CSV.

## 10. References

1. J. Gardeyn, G. Vanden Berghe, T. Wauters. *An open-source heuristic to reboot 2D nesting research* (sparrow). arXiv:2509.13329, 2025 (submitted to EJOR).
2. J. Gardeyn, G. Vanden Berghe, T. Wauters. *Decoupling geometry from optimization in 2D irregular cutting and packing problems: an open-source collision detection engine* (jagua-rs). arXiv:2508.08341, 2025; software in INFORMS Journal on Computing, doi:10.1287/ijoc.2024.1025.
3. J. Egeblad, B. K. Nielsen, A. Odgaard. *Fast neighborhood search for two- and three-dimensional nesting problems.* European Journal of Operational Research 183(3):1249–1266, 2007.
4. T. Imamichi, M. Yagiura, H. Nagamochi. *An iterated local search algorithm based on nonlinear programming for the irregular strip packing problem.* Discrete Optimization 6(4):345–361, 2009.
5. S. Umetani, M. Yagiura, S. Imahori, T. Imamichi, K. Nonobe, T. Ibaraki. *Solving the irregular strip packing problem via guided local search for overlap minimization.* International Transactions in Operational Research 16(6):661–683, 2009.
6. S. C. H. Leung, Y. Lin, D. Zhang. *Extended local search algorithm based on nonlinear programming for two-dimensional irregular strip packing problem.* Computers & Operations Research 39(3):678–686, 2012.
7. E. K. Burke, R. S. R. Hellier, G. Kendall, G. Whitwell. *A new bottom-left-fill heuristic algorithm for the two-dimensional irregular packing problem.* Operations Research 54(3):587–601, 2006.
8. E. K. Burke, R. S. R. Hellier, G. Kendall, G. Whitwell. *Complete and robust no-fit polygon generation for the irregular stock cutting problem.* European Journal of Operational Research 179(1):27–49, 2007.
9. J. A. Bennell, J. F. Oliveira. *The geometry of nesting problems: a tutorial.* European Journal of Operational Research 184(2):397–415, 2008.
10. A. Elkeran. *A new approach for sheet nesting problem using guided cuckoo search and pairwise clustering.* European Journal of Operational Research 231(3):757–769, 2013.
11. A. M. Gomes, J. F. Oliveira. *Solving irregular strip packing problems by hybridising simulated annealing and linear programming.* European Journal of Operational Research 171(3):811–829, 2006.
12. I. Loshchilov, M. Schoenauer, M. Sebag. *Adaptive coordinate descent.* Proc. GECCO 2011, pp. 885–892.
13. V. Agafonkin. *polylabel: a fast algorithm for finding the pole of inaccessibility of a polygon.* Mapbox, 2016 (algorithm description).
14. A. Johnson. *Clipper2 — polygon clipping and offsetting library* (Boost Software License), used for offsets, Minkowski sums and boolean operations.
15. C. Voudouris, E. Tsang. *Guided local search and its application to the traveling salesman problem.* European Journal of Operational Research 113(2):469–499, 1999.

## 11. Orchestrator decisions (2026-12-08)

1. Input-orientation prior: accepted. Keep `hull4`/`mbr4` (and their perturbed copies) in the portfolio as insurance; revisit only if the organisers publish rotated test outlines.
2. Stall rule: task 7 implements `--stall S` and measures on the 100-file sample how many late +1 sets a stall of 10/15/20 s would lose. The default is set from that data (on if it loses no sets on the sample).
3. Threads: default = hardware threads (cap 16). `--threads 1` stays supported and benchmarked, so the default can flip once the timing method is published.

## 12. Open questions (original, kept for context)

1. **Input-orientation prior.** The best variants use the input angle (+k·90°). That is not
   per-file tuning, and the geometric variants stay in the portfolio, but if the hidden outlines
   are randomly rotated, phase 1 loses ~5 % of the sets. Accept, or spend more of the portfolio on
   geometric variants?
2. **Runtime tie-break.** The timing method is unknown. Should `--stall S` (stop when the strip
   length has not improved for S s) be on by default, for example S = 15? It saves time on files
   where n is stuck, at a small risk of missing a late +1.
3. **Threads on the judge machine.** The default `--threads` = hardware threads (cap 16). If the
   judge measures CPU time rather than wall time, `--threads 1` may rank better on ties.

## 13. Task 7 results and tuning log

### 13.1 Implementation (solver/src/opt)

* `state` — `State`: items (rotated local + world `colShape`, rotated `orig` box), uniform grid
  (`cell = max(40, 0.5·median diam)` over [0, 3L] × [0, W]), colliding pairs with their overlap
  proxy kept incrementally (per-item partner lists), symmetric GLS weight lists plus a dense weight
  array primed for the item being moved, IFP clamping, pose snapshots/restore. `Params` holds every
  §5 knob plus the tuning extensions below; `--param name=value` sets any of them from the CLI.
* `gls` — `Searcher::searchPosition` (§5.4: diverse + focused samples, top-3 distinct poses,
  adaptive coordinate descent, optional ±θ steps with `--free-rot`; evaluations abandon at the
  current upper bound) and `Searcher::separate` (§5.5, GLS weights as sparrow Alg. 8).
* `explore` — `explore()` (§5.6 strip shrink for one N) and `improve()` (§5.7 workers, shared
  `solvedN`, publish under a mutex through main's strict validator, `--stall`, per-worker
  `--iters` budget).
* `main.cpp` — phase 2 runs after phase 1 unless `--phase1-only`; a phase-2 layout replaces the
  file only when `validate::check` passes without repair and N beats the file. Extra summary keys:
  `n1 p2_evals_per_s t_first_gain p2_iters p2_time p2_stalled next0 stallS stallS_n` (S = 10, 15,
  20: when a stall rule of S s would have stopped the run, and the n it would have kept).
* Change outside opt/: `collide::overlapProxy` uses `sqrt(dx²+dy²)` instead of `std::hypot`. The
  proxy is ~100 pole pairs per colliding pair and dominated evaluations: 177 k → 402 k
  evaluations/s per worker on set_000376 (4 threads). No result of `collide()` changes.

### 13.2 Tuning log

Fixed sample: `python tools/bench.py --sample 50 --sample-seed 11 --jobs 4 -- --threads 4 --time 20`
(phase-1 baseline on it, same flags with `--phase1-only`: mean n 18.380, n/ub_gap 0.8000).
"gained" = files with n above phase 1; "excess" = mean of (best length reached for the first
unsolved N) / L − 1 over the 50 files, a continuous measure of how far the next set still is
(lower is better). No run lost a set or produced an invalid file.

| run | change (cumulative unless noted) | mean n | gained | +2 | excess | t_first_gain median | evals/s/worker |
|---|---|---|---|---|---|---|---|
| T0 | phase 1 only | 18.380 | — | — | — | — | — |
| T1 | §5 as written (defaults of the §9 `Params`) | 18.700 | 14 | 2 | 3.91 % | 3.8 s | 202 k |
| T2 | T1 + `shrinkMode=1` (sparrow-style: shift items right of a random x instead of clamping at the end) | 18.700 | 15 | 1 | 4.20 % | 7.1 s | 213 k |
| T3 | T1 + `failMode=1` (on failure keep the best infeasible state at the same length, disrupt, retry; ≤ 4 retries) | 18.720 | 15 | 2 | 4.03 % | 4.1 s | 203 k |
| T4 | T3 + `impFrac=0.01`, `nMaxExplore=nMaxFinal=50` | 18.740 | 16 | 2 | 3.85 % | 3.7 s | 219 k |
| T5 | T4 + `shareTol=0.001` (share mode) | 18.760 | 17 | 1 | 3.61 % | 4.4 s | 219 k |
| T6 | T5 + `--free-rot 1` | 18.720 | 16 | 1 | 3.80 % | 3.5 s | 186 k |
| T7 | T5 + cheaper moves (`nDiv=nFoc=16`, `nRefine=2`, `cdMaxEval=40`) | 18.740 | 16 | 2 | 3.86 % | 4.5 s | 204 k |
| T8 | T5 with `shareTol=0.0001` (follow the leader almost at once) | 18.700 | 15 | 1 | 3.45 % | 4.3 s | 205 k |
| T9 | T5 + `appendBack=600` (BLF appends the next set from len(F) − 600 mm, so it fills the ragged end) | 18.700 | 15 | 1 | 3.34 % | 3.6 s | 198 k |
| T5b | T5 repeated (same flags; threads make runs non-deterministic) | 18.760 | 17 | 2 | 3.76 % | 4.6 s | 218 k |

Reading the table:

* Noise. 14 files gain in every run; 5 marginal files (042, 405, 520, 630, 799) flip between runs,
  so differences of ±3 in total sets (±0.06 mean n) and ±0.15 pp in excess are within noise.
  T1–T9 all sit between +16 and +19 sets; no single change is a clear win on its own.
* What decides a gain is how short phase 1's strip for n0 + 1 already is: files whose first
  strip of N = n0 + 1 is < 3 % over L gain in 14–16 of 20; files at 3–5 % (19 of 50) gain in
  0–1 of 19; compression from the first feasible strip plateaus at ~2–2.5 % in 20 s.
* Defaults chosen (now the `Params` defaults): T5 = `failMode=1 impFrac=0.01 nMaxExplore=50
  nMaxFinal=50 shareTol=0.001`, the only configuration that reached +19 twice. T9's lower excess
  did not turn into sets, so `appendBack` stays off.
* ALGO §8 fallbacks tried: smaller sample counts (T7) and free rotation (T6, also 15 % fewer
  evaluations/s) do not help; window mode is not needed because separate() only moves colliding
  items and every query is local (grid), so evaluation cost does not grow with the item count.
* Share mode (`shareTol > 0`): every published improvement of the best feasible length for the
  current N is stored; a worker whose own best length is more than `shareTol` above it is
  pre-empted out of separate() at the next GLS iteration and continues from the shared layout
  (with its own RNG stream). With one worker it never fires, so `--threads 1` stays reproducible.
* Speed: `State::eval` 430–460 k evaluations/s single-threaded (unit-test micro benchmark on
  set_000376); 360–450 k/s per worker with 1 thread on a whole run; ~200–220 k/s per worker with
  16 workers on 8 physical cores (SMT and 4 concurrent bench jobs).

### 13.3 Stall rule (`--stall S`)

Measured on the tuning sample at the production budget, final defaults, no stall:
`bench.py --sample 50 --sample-seed 11 --jobs 4 -- --threads 4 --time 60` (run `stall60`): mean n
18.380 → 18.900 (+26 sets), 22/50 files gained (44 %, 3 of them ≥ +2), none lost, all valid,
max wall 57.7 s. The solver logs, for S = 10/15/20 s, when a stall rule would have fired and the
n it would have kept (`stallS`, `stallS_n`), so one run measures all three rules:

| rule | fires on | sets lost | files losing a set | mean time saved on firing files |
|---|---|---|---|---|
| `--stall 10` | 50 / 50 | 7 | 405, 573, 609, 665, 669, 799, 875 | 38.0 s |
| `--stall 15` | 50 / 50 | 6 | 573, 609, 665, 669, 799, 875 | 31.5 s |
| `--stall 20` | 48 / 50 | 1 | 799 (its N=34 came at 34.3 s after a 30 s plateau) | 22.9 s |

Late gains are common: 8 of the 22 first gains came after 20 s (24.9–34.3 s), each after a
plateau longer than 10 s. Every rule loses sets, so by §11.2 the default stays **off**
(`--stall 0`). `--stall S` works when given (checked: set_000987, `--stall 5 --time 30` stops
phase 2 at 10.4 s with `stopped by --stall`). If the judge breaks ties on run time, `--stall 20`
is the cheapest rule (−1 set in 50 files, ~23 s saved per file).

### 13.4 Reproducibility

`nest.exe set_000119.json out.json --threads 1 --iters 400 --seed 7` and
`nest.exe set_000987.json out.json --threads 1 --iters 3000 --seed 3` (the latter publishes
N = 9 > n0 = 8), each run twice with the final defaults: byte-identical outputs (`cmp`); the
second layout passes `tools/checker.py`. The `opt_explore` test group also runs `improve()` twice
with one worker and an iteration budget and requires identical results.

### 13.5 Definition-of-done run

`bench.py --sample 100 --sample-seed 3 --jobs 1 --label p2final` (default flags: 60 s, 16
threads, final defaults, no stall) against `p1base` (same sample, `--phase1-only`):

| | phase 1 (`p1base`) | phase 1 + 2 (`p2final`) |
|---|---|---|
| valid | 100 % | 100 % |
| mean n | 17.510 | **18.060** (+55 sets) |
| mean n/ub_gap | 0.8022 | 0.8301 |
| n/ub_gap min / q1 / median / q3 / max | 0.700 / 0.773 / 0.806 / 0.827 / 0.885 | 0.750 / 0.812 / 0.833 / 0.848 / 0.895 |
| files with n/ub_gap < 0.80 / 0.80–0.85 / ≥ 0.85 | 37 / 54 / 9 | 9 / 67 / 24 |
| files gaining ≥ 1 set | — | 51 (47 × +1, 4 × +2), none lost |
| wall time max / mean (bench-measured) | 2.69 s | 58.23 s / 57.55 s |

Phase 2: 206 k evaluations/s per worker (16 workers on 8 cores; ~3.3 M/s per run); time to first
gain median 4.2 s, mean 7.9 s, max 35.9 s. Gains by phase-1 excess of the first strip for
n0 + 1: < 1 %: 14/15, 1–2 %: 10/18, 2–3 %: 14/16, 3–5 %: 9/24, 5–10 %: 4/22, > 10 %: 0/5. For
the unsolved N = n + 1 the best strip is still 4.0 % (median 3.5 %) over L at the end. No file
reaches ub_gap. Stall what-if on this run (the §11.2 sample): `--stall 10` −6 sets, `15` −5,
`20` −2 (562, 875), confirming the default off.

## 14. Improvement study (2026-12-12)

Question: which of four candidate improvements (A pair/row blocks in phase 1, B phase-2 restarts,
C inserting the next set into holes, D a longer time budget), plus one found on the way (E, more
start diversity), raise the contest score, the **sum of WA = L·W − n·A_set over files**. Raw numbers, run directories and scripts: `research/results.md` §9.

### 14.1 Method

* Sample 1: the §13.2 tuning sample (`--sample 50 --sample-seed 11 --jobs 4 -- --threads 4 --time
  20`). Sample 2: the ten weakest files of `docs/results.md`. Fresh samples `--sample-seed 12` and
  `13` (50 files each) to confirm E. Reference: `full1000` (60 s, 4 threads, every training file)
  and `stall60` (60 s, tuning sample). About 3.5 h of bench wall clock in all.
* Every run is judged by total WA from `results.csv`, plus sets, gained files and the final
  excess (best strip length for the first unsolved N / 6000 − 1). Every output passed
  `tools/checker.py` (bench validates every file): 0 invalid in every run.
* Noise: five 20 s runs with default flags gave 936–939 sets and total WA 9.749e7–9.855e7 (spread
  1.1e6, about two sets of a mean file); two 60 s runs gave 942 and 945 sets (WA spread 7.5e5). A
  change must beat the whole band, repeatedly and on fresh files, to count.
* Prototypes default off: `--param restartStall=S`, `restartMode=0|1`, `appendStart=K`
  (`opt::Params`), `--variants V` (main; default 16). With default flags the outputs are
  byte-identical to HEAD (`--threads 1 --iters` runs, `cmp`).

### 14.2 What the score is made of (full1000)

| A_set quartile (250 files each) | share of total WA | mean n | WA of one set | phase-2 sets | median next0 excess | median idle at end |
|---|---|---|---|---|---|---|
| 0.20–0.30 M mm² | 22.6 % | 29.2 | 0.25 M | 154 | 2.0 % | 42.9 s |
| 0.30–0.42 M | 24.4 % | 20.0 | 0.36 M | 141 | 2.5 % | 37.8 s |
| 0.42–0.57 M | 25.2 % | 14.7 | 0.49 M | 129 | 3.5 % | 37.9 s |
| 0.57–1.35 M | 27.8 % | 9.6 | 0.75 M | 79 | 5.3 % | 32.5 s |

1. **A set is worth A_set.** A set on a large-A file is worth 3× a set on a small-A file, and the
   largest quartile carries the most WA and gains the fewest sets: its phase-1 strip for n0 + 1 is
   5.3 % over L (median), more than phase 2 compresses (§13.5: ~2–2.5 %).
2. **Phase 2 plateaus early.** For the unsolved N the last ≥ 0.05 % improvement comes a median
   38 s before the end of a 57 s run (77 % of files idle > 20 s). Gains per 5 s window fall from
   222 (0–5 s) to 54 (10–15 s), 20 (20–25 s), 6–7 (40–50 s) and 3–4 (50–57 s); the last 20 s of a
   60 s run yield 25 sets per 1000 files (WA −1.26e7, 0.7 % of the total). Late gains lean to
   large-A files: 29 of the 46 gains after 30 s and 10 of the 14 after 45 s are in the top half.
3. Gains still follow next0 (§13.5): files with next0 < 1 % gain 86 %, 3–5 % 32 %, 5–10 % 13 %,
   > 10 % 8 %.

### 14.3 A — phase-1 blocks (pairs, rows): **don't**

* Supply: every file has types with q ≥ 2 (71.8 % of types), and with N sets every type has ≥ N
  copies, so pairs are always available. Near-rectangular types (area / AABB ≥ 0.95) are 23 % of
  types but only **4.5 % of the set area** (narrow strips): rows of rectangles cannot move a
  file's density by more than a fraction of that, and BLF already stacks rectangles tightly.
* Density (`research/imp_pairs.py`, 11 593 types, shapes inflated by 0.5 mm so members keep the
  gap): a 180° pair has a denser bounding box than its member (area-weighted 0.718 vs 0.700;
  ≥ +0.08 on 10.5 % of the set area) but a **less** compact convex hull (0.849 vs 0.877, worse for
  83 % of types). A pair removes bounding-box waste that BLF fills with other pieces anyway.
* Phase-1 effect (`research/imp_blocks.py`, Python BLF in4/area/right at N = n0 + 1 on the 50
  tuning files; pairs glued at the NFP vertex with the smallest pair box, as the task-3 prototype):
  mean strip excess **4.66 %** without blocks, **5.59 %** pairing only types whose box gain is
  ≥ 0.08 (better on 10 files, worse on 29), **8.61 %** pairing every type (6 / 44). This repeats
  the task-3 result (−2 pp density with pairs, §0).
* As an extra portfolio member a block variant is worth what any order perturbation is worth:
  best-of(base, all-pairs) 4.28 % vs best-of(base, perturbed order) 4.11 % / 4.31 %; three block
  variants 4.00 % vs three perturbed orders 3.97 % (A_set-weighted 4.56 % vs 4.52 %). Blocks bring
  no structural gain, so the C++ composite machinery (pseudo-types, NFPs of unions, set assignment
  through composites) is not worth building. The phase-1 n and next0 would not change beyond what
  more variants give (see E below).

### 14.4 B — phase-2 restarts: **don't** restart after a stall; start diversity instead (§14.7)

* After a stall the current code keeps grinding: `explore()` never returns before N is solved;
  failed shrinks (failMode 1) disrupt and retry at the same length, then r halves down to 0.1 %,
  and share mode pulls every worker onto the shortest layout, so all workers work one layout.
* Prototype `--param restartStall=S` (default 0): when the best length of N has not improved by
  ≥ 0.05 % for S s, a new epoch starts and every worker restarts N from a new start —
  `restartMode=0`: the next unused phase-1 strips of n0 + 1 by length (median 6 variants reach n0,
  so a pool of ~6 strips), then the incumbent with a set re-appended by another variant/seed;
  `restartMode=1`: a fresh BLF of all N sets (variant (k + epoch·T) mod 16, new seed). Share mode
  is reset per epoch.
* 20 s runs: `restartStall=5` mode 0: 936 sets (WA +7.2e5 vs base20a, 71 restarts), mode 1: 937
  (+3.9e5). `startSort=1` (start from the 4 shortest n0 + 1 strips instead of variants 0–3): 938
  (+0.9e5). All inside the default band (936–939 sets).
* 60 s (`restartStall=15`, mode 0): 943 sets against the two 60 s references 945 / 942 (WA +2.2e5 /
  −5.3e5); 91 restarts on all 50 files; 2 of its 24 gains came after a restart of the same N. One
  file gained a set no reference run has (set_000463, A_set 674 k, 11 vs 10 / 10) and one lost a set
  both have (set_000609, 22 vs 23 / 23). A restart rule restricted to large-excess (large-A)
  files might be worth ~1 set per 50 files at best; resolving that needs a full 1000-file pair of
  runs (2 × 4 h), and nothing measured here justifies it.
* Why the epoch restart does not pay: it throws away the most compressed layout for a start 1–5 %
  longer, and 24 % of the gains in full1000 came after a plateau > 5 s (13 % > 10 s) on the
  incumbent layout, which a restart forfeits.
* But **start diversity is real on single files**. set_000463 (A_set 674 k) reaches 11 sets in
  every run that starts some workers from another layout (startSort, rs5m1, ins_as2, rs15_t60, and
  both E runs below) and never in the 8 runs with default flags, including 60 s and 100 s;
  set_000194 behaves the same way in three of them. With 4 threads the default always starts from
  variants 0–3, so a file whose good start is elsewhere never gets it. In the aggregate these
  wins are cancelled by noise-level losses elsewhere, except in the E configuration (§14.7), which
  takes them without paying phase-2 time for restarts.

### 14.5 C — inserting the next set into holes: **don't**

* `--param appendBack=100000` makes the existing append BLF place the new set from x = 0 with all
  existing pieces as obstacles (a genuine insertion into every hole, not T9's last 600 mm). It
  only applies to the appended starts (every N > n0 + 1, and N = n0 + 1 for workers without a
  strip); `appendStart=2` makes 2 of the 4 workers start N = n0 + 1 that way too.
* 20 s runs: 937 sets each (WA +4.3e5 and +2.4e5 vs base20a), inside the noise band; T9
  (`appendBack=600`) 935.
* Mechanism, measured: the start length barely changes — over 18 common (file, N > n0 + 1) the
  first logged length is 7.25 % over L when appending at the end and 7.21 % when inserting from
  x = 0. A compressed layout's holes are too small for the new set's large pieces, which still end
  up at the strip end; the small ones that do fit in holes are the ones GLS relocates anyway.
* Ruin-and-recreate of a region was not built: it needs a region choice, removal and BLF
  re-placement, and its effect would show up the same way (a shorter start for the new N). GLS
  already relocates any colliding piece anywhere in the container (32 diverse samples per move),
  which is a soft form of the same move, and the start length is not what limits the outcome (the
  insertion start was no shorter than the append start, and T9's lower excess gave no sets).

### 14.6 D — a longer time budget: **do** (`--time 100` default)

* It reduces to "use more of the 120 s": files are independent runs, the WA of a file depends only
  on its own n, and nothing in the solver couples files. A per-file rule ("more time when A_set is
  large") buys nothing over giving every file the longer budget; it would only matter if run time
  broke ties, and then a stall rule is the tool (§13.3).
* Measured within one trajectory: up to 57.5 s a `--time 100` run is the same random process as a
  `--time 60` run (the phase-1 cap is 12 s in both, and the deadline is only ever checked for
  expiry), so every N published after 57.5 s is a set the 60 s run cannot have. Tuning sample at
  100 s (`s14_t100`): **2 sets after 57.5 s** (set_000609 at 62.4 s, set_000644 at 57.6 s), WA
  −5.3e5 (−0.55 % of the sample's WA); the unsolved N's excess fell from 3.56 % at 57.5 s to
  3.27 % at 97.5 s (21 of 50 files still improving). Weak ten at 100 s: 0 sets after 57.5 s
  (excess 4.11 % in the 60 s run → 3.34 % at 100 s; the six that never gain have next0 5–10 %
  over L, out of reach). Totals against the 60 s references are inside the noise: sample 946 vs
  945 / 942 sets; weak ten 103 vs 104 / 102.
* Extrapolation from full1000 (gains per 5 s fall by about half every 10 s; 20 gains in
  40–57.5 s): 12–40 more sets per 1000 files from 60 → 100 s, mostly on mid/large A_set (late
  gains are 63 % top-half), i.e. **WA −0.6e7 to −2e7, 0.3–1.1 % of the total** (phase 2 as a whole
  is −2.1e8). The sample's 2 / 50 is at the top of that range (Poisson noise).
* Timeout risk: wall time is controlled by the solver's own watchdog (steady clock from the start
  of `main`): phase 2 stops at `time − 2.5 s`, the watchdog exits at `time − 0.25 s` with the last
  validated layout. Max bench wall time at `--time 100`: 97.63 s over 60 runs (0 timeouts), i.e.
  ~22 s under the 120 s limit. The remaining risks are the same as at 60 s, scaled: a judge that
  counts CPU time over all threads (then 16 threads × 100 s fails, but so would 16 × 60 s), or a
  judge clock that starts long before the process (container start-up > 20 s). If the organisers
  confirm wall time, 105–110 s is also safe; if they are silent, 100 s keeps a 20 s margin.

### 14.7 E (found on the way) — more start diversity: a larger phase-1 portfolio + `startSort`

Since next0 decides gains (§13.5) and phase 2 idles for most of the run, a bigger phase-1 pool of
starts looked like a cheap lever (in the Python control above one more perturbed variant lowers a
single run's best-of excess by 0.4–0.6 pp). Prototype `--variants V` (default 16; variants 16+
are perturbed copies of 0–7 with their own seeds); `--param startSort=1` (existing) makes worker k
start from the k-th shortest phase-1 strip of n0 + 1 instead of variant k's.

| run (20 s unless noted) | sample | sets | total WA | Σ n0 | next0 excess |
|---|---|---|---|---|---|
| defaults ×5 (base20a/b/c, T5, T5b) | tuning | 936–939 | 9.749e7–9.855e7 (mean 9.789e7) | 919 | 3.70 % |
| `startSort=1` | tuning | 938 | 9.758e7 | 919 | 3.70 % |
| `--variants 32` | tuning | 935 | 9.877e7 | 921 | 3.67 % |
| `--variants 32 --param startSort=1` ×2 | tuning | 939 / 939 | 9.708e7 / 9.709e7 | 921 | 3.67 % |
| defaults | seed 12 | 964 | 9.440e7 | — | — |
| `--variants 32 --param startSort=1` | seed 12 | 964 | 9.428e7 | — | — |
| defaults ×2 (stall60, full1000), 60 s | tuning | 945 / 942 | 9.474e7 / 9.549e7 | 919 | 3.70 % |
| `--variants 32 --param startSort=1`, 60 s | tuning | 945 | 9.439e7 | 921 | 3.67 % |
| defaults | seed 13 | 925 | 9.709e7 | — | — |
| `--variants 32 --param startSort=1` | seed 13 | 925 | 9.698e7 | — | — |

* 32 variants raise n0 on only 2 files (541, 551), which phase 2 reaches from 16 variants anyway,
  and lower next0 by 0.03 pp: at best-of-16 the portfolio is saturated for n0. Phase 1 costs 1.4 s
  more (median 2.4 → 3.8 s at 4 threads) and hits the 12 s cap on the largest files. Without
  `startSort` the extra strips are never used and the run is simply shorter (935 sets).
* With `startSort`, the larger pool feeds phase 2 different starts: both tuning-sample runs are
  below all five default runs (p ≈ 1/21 that two runs are the two lowest of seven by chance),
  driven by set_000463 (+1, A_set 674 k) and set_000194 (+1) in both runs. On the fresh seed-12
  sample the same configuration is neutral (964 = 964 sets, WA −1.2e5). At 60 s on the tuning
  sample it is again the lowest WA (945 sets, −3.5e5 / −1.1e6 vs the two default runs), again with
  463 = 11 and 194 = 30. On the fresh seed-13 sample: neutral (925 = 925, WA −1.1e5).
* Verdict: **needs a full-dataset A/B.** The tuning-sample gain (−4e5 to −8e5 WA per 50 files)
  comes from two files that only ever gain from a non-default start; two fresh samples show
  −1.2e5 and −1.1e5 (same sets), inside the noise. If real, the effect is ~−1e6 per 150 files,
  i.e. up to ~−7e6 per 1000 (0.4 %), with no sign of a loss anywhere (no file lost a set that
  every default run keeps). The switch itself is cheap (two defaults) and low risk; the A/B is
  the expensive part (§14.10).

### 14.8 Recommendation

| rank | candidate | verdict | expected total-WA gain (per 1000 files) | effort | risk |
|---|---|---|---|---|---|
| 1 | D: `--time 100` default | **do** | −0.6e7 to −2e7 (0.3–1.1 %; 12–40 sets) | Light: one constant + docs | low: 20 s margin under 120 s; only a judge clock that differs from the process wall clock can bite |
| 2 | E: start diversity (`--variants 32` + `startSort=1`) | needs a full-dataset A/B (default vs E, 1000 files at 20 s, ≈ 75 min each at 4 jobs) | 0 to −7e6 (0 to 0.4 %) | Light: two defaults + one seed rule | low: phase 1 +1.4 s median, capped at 12 s |
| 3 | B: restart rule limited to large-excess files | needs a 1000-file A/B (≈ 2 × 4 h at 4 jobs) to resolve | ≤ ~1 set per 50 files if real (sign unknown: −3 to +1 sets in the four restart runs here) | Medium (prototype exists) | medium: restarts forfeit late gains after plateaus (24 % of gains) |
| — | A: pair / row blocks | don't | ≤ 0 (single runs worse; as a variant ≡ a random perturbation) | Heavy (composites in NFP/BLF/set assignment) | high (new geometry paths) |
| — | C: insert the next set into holes (incl. ruin-and-recreate) | don't | ≈ 0 (start length unchanged) | Medium | low |

Recommended order: (1) implement D now (brief §14.9); (2) run the E A/B when a ~2.5 h bench
slot is free and switch the two defaults if it is not worse in total WA (brief §14.10); (3) do not
spend effort on A or C; keep B's restart prototype off (E captures the same start-diversity wins
without forfeiting plateau gains).

What the measurements point to beyond A–E: the binding constraint is phase 2's compression
plateau (~2–2.5 % below the start, reached within ~20 s) on files whose next0 is 3–10 % over L —
mostly large-A_set files, which carry 53 % of the WA. Starts (A, B, E) and insertion (C) do not move
that plateau; a stronger compressor would.

### 14.9 Implementation brief — D: default `--time 100` (Light)

**Goal.** Use 100 of the 120 s per file. Expected gain: 12–40 sets per 1000 files, total WA −0.6e7
to −2e7 (0.3–1.1 %), concentrated on mid/large-A_set files; never a loss by construction (the
first 57.5 s are unchanged).

**Files.**
* `solver/src/main.cpp`: `double timeLimit = 60.0;` → `100.0`; header comment `[--time S=60]` →
  `S=100`. Nothing else: the reserve (`min(2.5, max(0.3, 0.15·time))` = 2.5 s), the phase-1 cap
  (12 s) and the watchdog margin (`min(0.25, 0.1·time)` = 0.25 s) already scale.
* `README.md` (`--time` default 60 s → 100 s; the "≤ 58 s per file" headline stays true for the
  stored results, add the new figure after a rerun), `docs/SPEC.md` §2 (goal line) and §8 DoD line
  ("≤ 60 s (mặc định) … không bao giờ > 110 s" → ≤ 100 s mặc định, still never > 110 s),
  `docs/ALGO.md` §3 heading and budget table ("default `--time 60`"), §8 risk row ("default 60 s
  ≪ 120 s" → "default 100 s, 20 s under the limit").
* `tools/bench.py` needs no change (its default `--timeout` is 130 s > 100 s + start-up). The UI
  (`tools/ui`) passes `--time` explicitly; no change.

**Do not change.** `--time S` stays the override, so the 20 s tuning runs and `--time 60`
comparisons keep working. No per-file or per-A_set time rule.

**Verify.**
1. `powershell -File scripts/build.ps1`; `build/nest_tests.exe`; `python -m pytest tools/tests`.
2. `python tools/bench.py --sample 50 --sample-seed 11 --jobs 4 --label t100default -- --threads 4`
   (no `--time`): 100 % valid, 0 timeouts, max wall time ≤ 98.5 s; total sets ≥ the 60 s
   references (945 / 942) minus noise, i.e. ≥ 942. Optionally `research/imp_time.py
   runs/<t100default> 57.5` to count the sets published after 57.5 s (expected 0–4).
3. One run with `--threads 16` (the production default on the 16-thread dev box) on 3 large files
   (set_000115, set_000563, set_000987) to confirm max wall ≤ 98.5 s when every core is busy.

### 14.10 Brief — E: A/B, then switch on start diversity (Light, after the A/B)

**A/B first (no code).** `python tools/bench.py --all --jobs 4 --label abE0 --solver <binary with
the prototype> -- --threads 4 --time 20` and the same with `--label abE1 ... --variants 32 --param
startSort=1`; compare total WA (`bench.py --compare` or `research/imp_compare.py`). Switch only if
abE1's total WA is lower and no more than ~5 files lose a set that abE0 has. ≈ 75 min per run.

**Switch (if the A/B says so).**
* `solver/src/place/portfolio.{hpp,cpp}`: keep the prototype's seed rule in `variantConfig` (k ≥ 16:
  perturbed copy of variant k mod 8 with seed `mix64(seed·0x100000001B3 + k + 1)`; k < 16
  unchanged); add `constexpr int kDefaultVariants = 32;` and use it as `runPortfolio`'s default.
  `kNumVariants` (16) stays the worker → variant mapping in `opt::improve`.
* `solver/src/main.cpp`: `int variants = place::kDefaultVariants;` (keep `--variants V`).
* `solver/src/opt/state.hpp`: `int startSort = 1;` (keep `startTop = 0`: worker k takes the k-th
  shortest n0 + 1 strip; workers beyond the strips append, as now).
* Phase-1 budget unchanged (12 s cap; the work queue runs variants in index order, so a cut only
  drops the extra variants). Update ALGO §4 (variant table: 16–31) and §5.6/§5.7 (start choice).
* Verify: unit tests; `--threads 1 --iters` determinism (outputs change, but must be identical
  between two runs); bench on the tuning sample at 20 s and 60 s: total WA ≤ the default band
  (20 s: ≤ 9.79e7; 60 s: ≤ 9.47e7), 0 invalid; phase-1 time median ≤ 4 s at 4 threads.

### 14.11 Prototype code left in the tree (all default off)

| knob | where | default | effect when on |
|---|---|---|---|
| `--param restartStall=S` | `opt::Params`, `opt::improve` (epoch counter, `restartCheck`) | 0 (off) | restart every worker on N after S s without ≥ 0.05 % progress |
| `--param restartMode=0\|1` | same | 0 | restart start: next phase-1 strips / re-append (0), fresh BLF of N sets (1) |
| `--param appendStart=K` | `opt::improve` start selection | 0 | the last K workers start N = n0 + 1 from the incumbent + appended set |
| `--variants V` | `main.cpp` → `runPortfolio`; `place::variantConfig` seeds k ≥ 16 | 16 | phase-1 portfolio of V variants |
| `--param faMode=B` (+ `fa*` knobs, §14.13) | `opt::Params`; `explore.cpp` `faRepair` / `faKick` / `Inserter`; `gls.cpp` `Control::repair` | 0 (off) | GeoNest-style failure-aware release-and-repack of the items GLS cannot separate |

With defaults the outputs are byte-identical to HEAD (§14.1). They can be kept as tuning knobs or
reverted (`git checkout -- solver/src/opt solver/src/main.cpp solver/src/place/portfolio.cpp`)
before submission; nothing depends on them.

### 14.12 E — 1000-file A/B result (2026-12-12): **don't switch**

`bench.py --all --jobs 4 -- --threads 4 --time 20`, run one after the other:
`abE0` (defaults, `runs/20261212-192544_abE0`) vs `abE1` (`--variants 32 --param startSort=1`,
`runs/20261212-204048_abE1`). Both 100 % valid, 0 timeouts.

| | total WA | sets | files better / worse / same | median phase 1 |
|---|---|---|---|---|
| abE0 | 1.92292e9 | 18 261 | — | 3.15 s |
| abE1 | 1.91961e9 (−3.31e6, −0.17 %) | 18 265 (+4) | 60 / 56 / 884 | 4.36 s |

The gain is +4 sets out of 116 files that changed n in either direction, i.e. run-to-run churn
(§13.2: about 5 of 50 files flip between identical runs; scaled to 1000 files the WA spread of
default runs is several 1e6). It is not distinguishable from noise and costs 1.2 s of phase 1,
so the defaults stay `--variants 16`, `startSort=0`. The prototype flags stay available (off).

### 14.13 GeoNest-style failure-aware repair (2026-12-14)

Question: does a failure-aware release-and-repack move, as in GeoNest (Du et al. 2026,
[arXiv:2609.38863](https://arxiv.org/abs/2609.38863)), help phase 2 get past its compression
plateau (§14.8)? Prototype behind `--param faMode` (default 0); raw numbers in
`research/results.md` §10.

**What the paper does.** Setting: 2D irregular *knapsack* in a fixed circle (continuous rotation,
overloaded instances: offered area 1.2–2.5× the disk), score = packed area. PackingSolver builds the
first layout (350 of 650 s), then an LNS takes over for 300 s. Each LNS step compiles candidate
neighbourhoods from failures: *failed targets* are the unpacked items; *residual pockets* are the
connected components of the free space (disk minus placed items) cut by fixed multiscale windows; a
target–pocket pair gets a fixed score ρ (area ratio and best axis-aligned box fit, original or 90°
swapped); an *explanatory pose* of the target in the pocket is chosen from a finite set of angles ×
anchors by a fixed score (pocket coverage minus blocked area and blocker count); its *blockers*
(placed items it overlaps) form the release set (modes core / local / connected / deep-connected),
plus a few unpacked items that fit the pocket. The repair subproblem keeps every other item fixed and
re-solves the released items + target with PackingSolver under a time cap; a candidate is accepted on
a strict utilisation gain (equal utilisation with new geometry under a bounded plateau rule). A GNN
trained by PPO picks which neighbourhood to run. Their Table 4 (mean utilisation, three test sets):
PackingSolver 78.37 %, generic (failure-blind) LNS +0.37 pp, failure-aware LNS with random selection
+0.66, with the fixed score +0.73, MLP selector +0.77, GNN +0.87. Most of the gain comes from the
failure-aware neighbourhoods, not from the learned selector. Gains grow with the load and shrink with
the item count (n = 48: +1.00, 96: +0.67, held-out n = 128: +0.22), and on the Gardeyn instances
(concave, intricate shapes, closest to ours) at 1200 s the gain is +0.07 with a CI over zero
([−0.17, 0.30]); the paper attributes this to complex pockets and blocker relations.

**Mapping to phase 2.** `explore(N)` is a sequence of feasibility problems: at a trial length ℓtry the
container is [0, ℓtry] × [0, W] and GLS (`separate`) removes the overlaps of the clamped layout. A
set is gained only when one of these becomes feasible at ℓtry ≤ L, so the knapsack's "unpacked item"
becomes the item GLS cannot separate:

| GeoNest | phase 2 (prototype) |
|---|---|
| container (disk) | [0, ℓtry] × [0, W] of the current shrink step |
| failed targets (unpacked items) | the items still colliding when GLS fails at ℓtry (or, `bit 8`, whenever GLS reaches a new lowest number of colliding pairs ≤ `faMaxPairs` inside `separate`); smallest first |
| residual pockets | [0, ℓtry] × [0, W] minus the union of all `colShape`s, closed by `faDelta` = 2 mm (cuts channels < 4 mm), split into connected components; pockets below `faMinPocket` = 0.3 × the target's area are ignored |
| ρ(f, p) | min(1, area ratio) × best box fit (original or 90° swapped); the `faPockets` = 4 best pockets per target (`faRandom=1`: random, their FA-LNS-Random) |
| explanatory pose | per policy angle, the target's rotated box anchored at the pocket box's centre and four corners, the least unweighted overlap proxy (§5.2) wins, refined by ≤ 40 coordinate-descent steps |
| blockers / release set | items whose `colShape` collides with the target at that pose, ≤ `faMaxRelease` = 4 (core); `faLocal` > 0 adds items within that distance (local) |
| repair subproblem | target fixed at the pose; the released items (area descending) re-placed by NFP bottom-left insertion (same rule and `colShape` verification as phase-1 BLF) inside the pose's and blockers' boxes ± `faWin` = 300 mm, every other item fixed; ≤ `faTries` = 4 poses per target |
| acceptance | all moved items collision-free (so the total overlap strictly drops); if no pair is left, the shrink step succeeds |
| (none: knapsack items are only added) | step 0: NFP insertion of the target itself into any hole of the container, nothing released |
| plateau perturbation | `bit 4`: instead of `disrupt()` (§5.6), move one random failed target to its explanatory pose in the best pocket, overlaps allowed |

**Prototype.** `solver/src/opt/explore.cpp`: `faRepair`, `faKick`, the NFP `Inserter` and the pocket
search (Clipper2 union / offset / difference); `gls.cpp`: `Control::repair` hook (called after a GLS
iteration that reaches a new lowest pair count ≤ `Control::repairPairs`); `state.*`:
`State::collidersAt` and the knobs below; `place/` untouched. `faMode` bits: 1 = after a failed
`separate`, 2 = on the clamped tail before `separate`, 4 = kick instead of `disrupt`, 8 = inside
`separate`. Other knobs: `faMaxPairs` (6), `faPockets` (4), `faMaxRelease` (4), `faTries` (4),
`faRandom` (0), `faRelease` (1; 0 = step 0 only), `faDelta` (2 mm), `faMinPocket` (0.3), `faWin`
(300 mm), `faLocal` (0), `faBudget` (1 s per call). With `faMode=0` the outputs are byte-identical
to HEAD (`--threads 1 --iters 400 --seed 7` on set_000119 and `--iters 3000 --seed 3` on set_000987,
`cmp`); unit group `opt_fa_repair` (overlap never grows, pair bookkeeping exact, items stay in the
container, `improve()` with `faMode=9` reproducible and every publish valid). Every bench output
below passed `tools/checker.py`.

**Measurements** (`bench.py ... --jobs 4 -- --threads 4 --time 20`; raw tables, run directories and
the solver's repair counters in `research/results.md` §10). Total WA is over all files of the
sample; ΔWA against the fresh default run of the same sample; excess = best length of the first
unsolved N / L − 1. Configurations: `fa9` = bits 1 + 8 with `faMaxPairs` 6 (the full move),
`fa9r0` = same with `faRelease=0` (step 0 only), `p2` = `faMaxPairs=2`, `fa1` = bit 1 only,
`fa4` = kick only. "share" = repair time / phase-2 worker time.

| sample | config | sets | total WA | ΔWA | excess | share |
|---|---|---|---|---|---|---|
| tuning (seed 11) | defaults ×7 (5 earlier + 2 today) | 934–939 | 9.749e7–9.894e7 | — | 3.50–3.75 % | — |
| tuning | fa9 | **929** | 1.0054e8 | **+2.07e6** | 3.99 % | 36 % |
| tuning | fa9r0 | 933 | 9.942e7 | +9.5e5 | 3.74 % | 28 % |
| tuning | fa9 p2 ×2 | 933 / 935 | 9.945e7 / 9.874e7 | +9.9e5 / +2.8e5 | 3.63 / 3.82 % | 12 % |
| tuning | fa9r0 p2 ×2 | 935 / 935 | 9.877e7 / 9.874e7 | +3.1e5 / +2.8e5 | 3.70 / 3.83 % | 6 % |
| tuning | fa1 | 937 | 9.800e7 | −4.6e5 | 3.82 % | 1.5 % |
| tuning | fa4 | 936 | 9.831e7 | −1.5e5 | 3.59 % | — |
| fresh (seed 14) | defaults / fa9 p2 | 1009 / 1008 | 9.469e7 / 9.515e7 | +4.6e5 | 3.52 / 3.67 % | 13 % |
| synthetic, 41 files with n ≥ 1 | defaults ×2 / fa9 p2 / fa9r0 p2 | 161, 162 / 154 / 160 | 1.356e8, 1.354e8 / 1.443e8 / 1.421e8 | — / +8.7e6 / +6.5e6 | 15.4, 18.0 / 16.4 / 16.3 % | — / 8 % / 4 % |
| synthetic, 39 files with equal phase-1 n | same four runs | 151, 155 / 149 / 155 | — | — / +1.9e6 / −3.5e5 | — | — |

* No configuration beats the default band on any sample. The full move (`fa9`) is clearly worse:
  −7 sets on the tuning sample, each a base gain at 4–17 s that the run reached too late, because
  the repair takes 36 % of phase-2 time. Cheaper triggers sit inside the band or at its lower edge;
  the fresh sample and the synthetic set agree (the two synthetic losses outside the equal-phase-1
  subset are phase-1 losses on high-vertex files under a concurrent bench, not the repair's doing;
  two default synthetic runs already differ by 4 sets on the equal subset).
* The continuous signal does not move either: the excess of the first unsolved N stays inside the
  default range (3.50–3.75 %) or above it.
* Yield: step 0 (NFP insertion of the failed target itself) re-places 9–13 % of the targets;
  release-and-repack succeeds in 0.5–0.8 % of the tries on training files and 0.13 % on the synthetic
  set. Pockets are plentiful (60–80 per target above 0.3 × its area); what fails is re-placing the
  released blockers, which need holes as large as themselves — the same reason insertion (C, §14.5)
  did not shorten starts.
* The repairs complete 33–53 separations per 50-file run, yet the number of successful shrink steps
  per run does not rise (tuning sample: defaults 122–125; fa9 p2 128 / 133, fa9r0 p2 123 / 123,
  fa9r0 116, fa9 85; seed 14: 120 vs 114): they replace GLS successes that would have come a few
  iterations later instead of adding new ones, and their cost (0.08 s per step-0 target, a full NFP
  scan per angle; 0.1–0.3 s per pocket extraction) cancels the GLS time they save.

**Why it does not transfer.** (1) GeoNest's failed target is an unpacked item that a pocket plus a
few released neighbours can absorb; ours is the overlap left when the strip is 0.5–1 % too short,
and a failed `separate` usually ends with 7–20 colliding pairs spread along the strip, so the
missing area is not local. (2) GLS already relocates every colliding item anywhere in the container
(32 diverse samples per move plus descent on the overlap proxy); an explanatory pose is the same
search without pair weights, so the only new ingredient is exact NFP placement, and it is too slow to
run often. (3) The paper's own trend points the same way: its gain shrinks with the item count
(+1.00 pp at 48 items, +0.22 at 128) and vanishes on the Gardeyn instances, whose concave pieces are
closest to ours (+0.07 pp, CI over zero); our layouts have 180–1428 pieces.

**Verdict: don't.** Keep `faMode=0` (default). No follow-up is recommended: the most it could buy is
the GLS time it saves on the ~40 separations per 50 files it completes, and the exact-insertion step
would first need an incremental NFP region cache per state (like BLF's strips) to get from 0.08 s to
a few ms per target; even then the measured shrink-step counts give no sign of extra sets. The
prototype stays in the tree as tuning knobs (table below); it can be reverted with the other §14.11
prototypes.

| knob | default | effect when set |
|---|---|---|
| `--param faMode=B` | 0 | bit 1: repair after a failed `separate`; 2: repair the clamped tail before `separate`; 4: pocket kick instead of `disrupt`; 8: repair inside `separate` at each new lowest pair count ≤ `faMaxPairs` |
| `faMaxPairs`, `faBudget` | 6, 1 s | trigger (colliding pairs) and time cap per repair call |
| `faRelease`, `faPockets`, `faMaxRelease`, `faTries`, `faRandom` | 1, 4, 4, 4, 0 | step 0 only (0); pockets per target; blockers per pose; release attempts per target; random pocket order (FA-LNS-Random) |
| `faDelta`, `faMinPocket`, `faWin`, `faLocal` | 2 mm, 0.3, 300 mm, 0 | pocket closing radius; minimum pocket area (× target); re-placement window margin; local release radius |

`NEST_FADEBUG=1` prints each target's pockets and release attempts (with `NEST_DEBUG=1`, one line per
repair call).

### 14.14 Robustness on statement-only instances (2026-12-14)

**Problem.** The training files are one narrow distribution (colShape ≤ 43 vertices, 6000 × 1500,
every piece fits at an `in4` angle). On the held-out synthetic set built only from the statement
(`tools/gen_instances.py --seed 2026 --count 60`, families a–i), the HEAD solver left **13 of 54
packable files at n = 0** (`runs/20261214-123427_synth_base`, 20 s, 4 threads), each costing the
whole sheet. Causes, from the logs and a per-type NFP timer:

1. *NFP cost explosion* (d high-vertex, e many types, h043): colShapes of 250–370 vertices (stars,
   wavy and subdivided outlines of up to 256 input vertices, plus miter corners) make one NFP take
   0.1–6 s (a 256-vertex star self-NFP: 4.5 s). Phase 1 hits its 12 s cap with every variant cut
   before any N is feasible.
2. *No policy angle fits* (h025 on 2500², f023): `in4`/`in2` angles come from the input orientation;
   a piece whose bbox at those angles is taller than W is never placed, while a diagonal or
   other angle fits.
3. *No-fit inputs not detected* (i044): a piece that fits in no orientation ran the full 20 s.

**Fixes** (all statement-driven, no per-file tuning; the strict validator gate before every
publish is unchanged):

| fix | where | what |
|---|---|---|
| NFP vertex cap | `io::buildPolygonShapes`, `geom::simplifyOutward(ring, 0, maxVerts)` | when colShape has > `kNfpMaxVerts` = 48 vertices, nfpShape = inflateMiter(simplifyOutward(colShape, 0, 48), 0.001). Outward simplification only removes vertices by extending edges (a superset), so nfpShape ⊇ colShape ⊕ 0.001 still holds; colShape (phase 2, BLF verification) stays exact. Never binds on training data (max 43). |
| fallback angle | `geom::scanFit`, `io::addFallbackAngles` | per type, if no angle of a policy has fit slack > 1e-3 mm, scan θ ∈ [0, π) on the convex hull (3600 cells, refine ±1 cell); pick the flattest pose with L − w ≥ 0.01 L, else the largest slack; append θ and θ + π to each missing policy (logged as `nest: note:`). |
| no-fit proof | `geom::scanFit` → `PieceType::noFit` | the bbox extents are Lipschitz in θ with constant 2R (R = max radius about the bbox centre), so a cell where w − 2R·hw > L or h − 2R·hw > W everywhere has no fitting angle; cells are bisected to depth 24. When every cell is excluded (or a circle has 2r > min(L, W)), ub_gap = 0 and the solver writes n = 0 at once. |
| floors first | `place::runPortfolio` work items 0, 1 | before the 16 variants: (0) a one-set BLF on `io::coarseCopy` (each colShape replaced by its convex hull outward-simplified to ≤ 12 vertices, own NFP cache), (1) a one-set BLF on the exact shapes (variant 2's config, `in2`, whose NFPs the in4 variants reuse). Each floor with length ≤ L is published at once through a callback and is the result when no variant finds a feasible N. |
| coarse N-search | same, after the coarse floor | only when some colShape is over the cap (never on training data): the §4 N-search on the coarse copy; its layout replaces the result when its n is larger. |

Coarse shapes are supersets of colShape, so any layout that keeps them apart is valid for the
original problem (and is validated before publish anyway). Unit tests (`robustness` group in
`nest_tests`): cap containment on stars, jittered circles and wavy rings (simple, area ≥, 0.501 mm
offset samples inside); 20 training files unchanged (angles, nfpShape, no `noFit`); `scanFit`
against a dense 0.01° scan on 150 random cases and at the diagonal limit ± 0.01 mm; portfolio
floors, coarse search and no-fit end to end.

**Cap choice** (phase 1 only, `--threads 4 --time 20`, 13 d/f/h files; n0 = best phase-1 n):

| cap | 24 | 32 | 48 | 64 | 96 | none |
|---|---|---|---|---|---|---|
| n0 lower than cap 48 | 003, 005, 034 | 003, 005, 034 | — | — | 052 (10 → 0), 057 (1 → 0) | 021, 032, 039, 043, 052, 057 |
| n0 higher than cap 48 | — | — | — | — | — | 003 (5 → 6) |
| phase-1 s, sum over the 11 files run at every cap | 18.3 | 32.7 | 70.3 | 96.7 | 127.0 | 146.9 |

48 keeps every n0 of 64 and is the cheapest that does; only `set_003` (stars, 4 of 7 uncapped
variants finished at 12.4 s with n0 = 6) loses a set to the cap's density cost.

**Synthetic set** (`runs/20261214-132403_synth_fix`, same flags as the base run; another worker's
benches ran at the same time, so phase-2 timing is noisy):

| family | files | sets base → fix | files at n = 0 | ΔWA (1e6) |
|---|---|---|---|---|
| a circles | 7 | 44 → 43 | 0 → 0 | +0.67 |
| b mixed | 7 | 19 → 19 | 0 → 0 | 0 |
| c concave | 7 | 24 → 24 | 0 → 0 | 0 |
| d high-vertex | 7 | 13 → 21 | 3 → 0 | −17.76 |
| e many types | 7 | 3 → 20 | 6 → 0 | −31.65 |
| f few large | 7 | 8 → 10 | 2 → 1 | −4.94 |
| g strips | 6 | 27 → 27 | 0 → 0 | 0 |
| h other sheets | 6 | 24 → 42 | 2 → 0 | −4.58 |
| i no-fit | 6 | 0 → 0 | 6 → 6 | 0 |
| **all** | 60 | **162 → 206** | **19 → 7** | **−58.26** |

100 % valid, 0 timeouts, max 17.85 s. Gains: 14 files 0 → n ≥ 1 or more sets (e 0 → 1–5, d 0 →
1–3 and 1 → 4, h025 0 → 4, h043 0 → 5, h052 2 → 11, f032 0 → 2). Losses: `set_000` 11 → 10 (phase 1
identical, a phase-2 gain at 8 s in the base run did not recur: noise) and `set_003` 6 → 5 (the cap).
No-fit files now stop in 0.02–0.3 s (i044: 17.5 s → 0.28 s). Phase 1 of the d/h files drops from
12–17 s (4 variants cut) to 4–9 s (none cut); e files still reach the 12 s cap, but the floors are
there after 0.3–0.6 s (coarse) and 2–6 s (exact).

**Still at n = 0:** the six i files (proven: a piece fits in no orientation) and `set_023_f_large`:
three convex 1727 × 1227 pieces (only flat fits under W = 1500) take 5181 mm of the 6000 mm length
and the 1104 mm-wide star plus two 458 mm stars do not fit in the remaining 819 mm or the 273 mm band
above; best one-set strip 6363 mm (exact floor), 6307.6 mm after 96 s of phase 2 in a production run
(`--threads 4`, default 100 s). Most likely infeasible.

**Stress** (three files of 30 types × 256-vertex random stars / 128-point gears / wavy outlines,
40 pieces per set, 6000 × 1500; scratch files, not in the repo): HEAD and the fix without the coarse
floor end at n = 0 at 20 s (phase 1 cut, the exact floor not finished after 10 s); with the coarse
floor and search n = 2 / 1 / 1 at 20 s, coarse floor after 1.0–1.8 s. stress_rstar at 100 s,
8 threads: n = 2 (phase 2 reached N = 2 only at 38 s from the coarse floor alone).

**Training regression** (`--sample 50 --sample-seed 11 --jobs 2 -- --threads 4 --time 20`,
`runs/20261214-133409_train_rob4`): 100 % valid, 0 timeouts, total WA 9.877e7, 935 sets. Phase-1
`n per variant` is identical to `runs/20261212-165327_s14_base20a` on 50 of 50 files (the cap and the
fallback never bind on training data; the coarse search never runs). Against base20a (9.749e7, 939
sets) it is +1.28e6, but another worker's 16-thread benches ran at the same time: phase-2 evals/s per
worker fell from 214 k to 142 k. HEAD under the same load (`runs/20261214-133953_fa_base_s11b`,
same 50 files, jobs 4) gave 9.894e7 and 934 sets, i.e. the fix is −1.65e5 against it. Floor
overhead, measured directly: phase-1-only runs of HEAD and the fix alternated file by file on the
same 50 files (`--threads 4`): median phase 1 3.48 s vs 3.40 s, per-file delta median −0.02 s, mean
+0.03 s, n per variant identical on 50 of 50.

New constants (`io/problem.hpp`): `kNfpMaxVerts = 48`, `kCoarseMaxVerts = 12`, `kFitMargin = 1e-3`,
`kFitFlatMargin = 0.01`; `place::kFloorVariant = 2`. No new CLI flags; defaults unchanged otherwise.
New log lines: `nest: note: ...` (fallback angle or no-fit proof), `nest: piece ... fits the sheet in
no orientation`, `nest: floors (1 set): ...`.

### 14.15 Headroom and ML verdict (2026-12-15)

Question: would a model trained offline on generic statement features (allowed if shipped with the
solver) raise the score, and where is the remaining score? Analysis only: existing bench runs
(`runs/*/results.csv`, per-file logs) plus one small seed experiment (10 files × `--seed 1/2/3`,
`--threads 4 --time 20`, runs `*_headroom_seed1..3`). No solver change. Scripts and raw output:
`research/headroom_features.py` (features, offset areas), `headroom_oracle.py` (item 1),
`headroom_variants.py` (2), `headroom_bound.py` (3, 4); `research/headroom_*.out`. WA in 1e6 mm².
Every earlier bench run used `--seed 1`, so two runs with the same flags differ only by thread
timing and machine load.

**1. Oracle ceiling of a per-file choice.** Oracle = best run per file; gap = mean single run − oracle,
the most any per-file selector among those runs could win.

| group (same files, same `--time`, 4 threads) | runs (configs) | mean run | oracle | gap | oracle sets | 2-run gap: same flags / different flags |
|---|---|---|---|---|---|---|
| tuning 50, 20 s | 38 (22) | 98.28 | 94.50 | 3.78 (3.85 %) | +8.8 | 0.54 / 0.74 |
| tuning 50, 60 s | 4 (3) | 94.89 | 93.11 | 1.79 (1.88 %) | +5.2 | 0.88 / 0.92 |
| tuning 50, 100 s | 2 (1) | 94.77 | 93.90 | 0.87 (0.91 %) | +2.0 | 0.87 / — |
| seed-14 50, 20 s | 4 (2) | 94.45 | 93.83 | 0.62 (0.65 %) | +1.5 | 0.28 / 0.47 |
| seed-12 / seed-13 50, 20 s (def vs E) | 2 (2) each | 94.34 / 97.03 | 93.78 / 96.70 | 0.56 / 0.33 | +2.0 / +1.0 | — / 0.56, 0.33 |
| **1000 files, 20 s (abE0 vs abE1)** | 2 (2) | 1921.26 | 1897.31 | **23.95 (1.25 %)** | +58 | — / 23.95 |
| synthetic 60, pre-§14.14 binary, 20 s | 4 (3) | 291.23 | 282.54 | 8.69 (2.98 %) | +8.8 | 4.56 / 3.44 |

* The gap grows with the number of runs, mostly as noise does. Tuning sample, k runs with the same
  flags vs k runs of k distinct configurations: k = 2: 0.54 / 0.74, 4: 1.04 / 1.57, 8: 1.43 / 2.41,
  13: 1.64 / 3.69. The mixed column also contains configurations that are worse everywhere (fa9, t1,
  t2); "always the best configuration" already removes that part without any per-file choice.
* Per-file signal, from per-configuration means (def, E = `--variants 32 --param startSort=1` ×3,
  fa9p2 ×2, fa9r0p2 ×2): choosing the best configuration per file gains 0.28 over the best single
  configuration; pseudo-configurations of the same sizes drawn only from default runs gain
  0.39 ± 0.20. **No per-file structure above noise.** Only set_000194 and set_000463 are better with E
  in all 3 repeats than in all 13 default runs (start diversity at 4 threads, §14.4); on 1000 files E
  wins 60 and loses 56 (§14.12), so it does not generalise.
* Which part is noise. Same-seed pairs churn less (2.9 of 50 files change n on the tuning sample,
  1.3 on seed 14) than pairs with different starts (5.5 of 50 for def vs E; 116 of 1000 for
  abE0/abE1), so same-seed pairs scaled to 1000 files (8.2) are only a lower bound on the noise in
  the 23.95. Different seeds, on the 10 tuning files that hold 97 % of the tuning oracle gap
  (`--jobs 1`, so ~1.9× the CPU per worker of the `--jobs 4` runs: 385 k vs ~200 k evals/s):

| run | 042 | 092 | 194 | 405 | 463 | 630 | 669 | 799 | 823 | 875 | oracle gap of 3 runs |
|---|---|---|---|---|---|---|---|---|---|---|---|
| seed 1 / 2 / 3 | 35 | 15 | 29 | 13 | 10 | 16 | 7 / 7 / **8** | 34 / 34 / 33 | 32 | 16 | 0.69 |
| 13 default runs (seed 1): range | 34–35 | 14–15 | 29 | 12–13 | 10 | 15–16 | 7 | 33–34 | 32 | 15–16 | 0.72 (3 drawn) |
| 25 other-config runs: range | 34–35 | 14–15 | 28–30 | 12–13 | 10–11 | 15–16 | 7–8 | 32–34 | 32–33 | 15–16 | 0.99 (3 distinct) |

  At the same CPU, seed 3 reaches set_000669 = 8 (0.92 of WA) and seeds 1–2 do not; among the 20 s
  runs only E (abE1) had it. A configuration's per-file win is reproduced by a seed. ~70 % of the
  3-run gap on these files is seed/thread noise; the rest is set_000194 / set_000463 (E only), the
  non-generalising pair above. **Realisable by a feature model:
  ≈ 0** of the 23.95 per 1000 files.

**2. Phase-1 variant** (`headroom_variants.py abE0`; the log line `n per variant` and `variant` =
highest n, then shortest strip; phase 1 is deterministic: full1000 gives the same counts up to
4 sets on variants 14/15, which the 12 s cap cut on 2 abE0 files).

| variant k / k + 8 (perturbed copy) | reaches n0 (of 1000), k / k+8 | bestVariant, k / k+8 | phase-1 sets lost if run alone, k / k+8 |
|---|---|---|---|
| 0 / 8 in4 · area · right | 847 / 839 | 417 / 61 | 166 / 176 |
| 1 / 9 in4 · length · right | 785 / 758 | 188 / 83 | 228 / 257 |
| 2 / 10 in2 · area · right | 169 / 172 | 4 / 3 | 1157 / 1153 |
| 3 / 11 in4 · area · left | 453 / 464 | 75 / 18 | 671 / 659 |
| 4 / 12 in2 · length · right | 210 / 206 | 5 / 0 | 1071 / 1071 |
| 5 / 13 hull4 · area · right | 161 / 163 | 3 / 0 | 1283 / 1285 |
| 6 / 14 mbr4 · area · right | 170 / 166 | 9 / 0 | 1312 / 1324 |
| 7 / 15 in4 · area perturbed · right | 842 / 854 | 95 / 39 | 173 / 159 |

A median of 6 variants tie at n0; all 16 tie on 53 files, exactly one reaches n0 on 43. Selectors on
the 12 generic features (types, pieces, max / mean vertices, A_set/(L·W), max / mean piece area over
L·W, mean MBR aspect, area-weighted convexity, longest MBR side / W, near-rectangle area share,
axis-aligned share), 5-fold CV, phase-1 WA lost against running all 16 (abE0 total WA 1922.9):

| selector | run 1 variant: WA lost / sets / files | run 4 variants |
|---|---|---|
| best fixed subset (CV) | 65.5 / 159 / 146 (3.4 %) | 10.1 / 26 / 26 (0.5 %) |
| cost-sensitive tree (leaf = least-loss variant set), depth 2 / 3 | 72.9 / 174 / 160 | 14.1 / 38 / 37 and 18.1 / 46 / 45 |
| logistic regression on the bestVariant label | 69.4 / 171 / 158; accuracy 0.408 vs majority class 0.417 | — |

The selectors are no better than the fixed choice: the winning variant is not predictable from
these features (variants differ by BLF chaos, §4). A selector can only save time: phase 1 takes a
median 2.87 s at 4 threads (p90 5.4 s; 10.7 thread-s, 0.67 s per variant), so running 1–4 variants
saves ~2.2 s = 2.2 % of a 100 s run (less at 16 threads, where the variants already run in
parallel). Late phase-2 time yields ≤ ~0.8 sets/s per 1000 files at 50–57 s (§14.2) and less at
95 s: ≤ ~1.5 sets ≈ ≤ 0.8 WA, against ≥ 26 phase-1 sets lost (before phase 2 wins some back). The in2/hull4/mbr4 variants almost
never win on training data (unique winner on 2 files) but are the insurance for rotated hidden
outlines (§0); a model trained on the training set would drop exactly them.

**3. Distance to the bound** (`headroom_bound.py full1000`, 60 s, 4 threads; abE0 at 20 s gives the
same picture: headroom 80.4 % of WA, median excess by quartile 2.4 / 3.0 / 4.0 / 5.4 %). n_area = ⌊L·W / A_inf⌋ with A_inf = Σ q · area(round 0.5 mm offset) (= solver
ub_gap on 978 files). For the first unsolved N = n + 1: excess = best strip length / L − 1 (last
phase-2 progress line); δ = (n + 1)(1 − L/len) = the part of set n + 1 still outside the sheet at
the density reached.

| part of total WA (1871.4) | WA | share |
|---|---|---|
| floor remainder L·W − ⌊L·W/A_set⌋·A_set (no layout can use it) | 233.8 | 12.5 % |
| the 1 mm gap: (⌊L·W/A_set⌋ − n_area)·A_set | 143.3 | 7.7 % |
| packing headroom against a 100 %-dense inflated bound: (n_area − n)·A_set; mean 3.75 sets, n/n_area 0.827 | 1494.3 | 79.8 % |

| A_set quartile | mean n | n_area − n | excess of N = n + 1, p25 / median / p75 | δ (sets), p25 / median / p75 | files δ < 0.25 / 0.25–0.5 / 0.5–1 / ≥ 1 | WA of +1 set where δ < 0.5 |
|---|---|---|---|---|---|---|
| Q1 0.20–0.30 M | 29.2 | 5.55 | 1.5 / 2.2 / 3.0 % | 0.41 / 0.64 / 0.88 | 24 / 58 / 141 / 27 | 20.8 |
| Q2 0.30–0.42 M | 20.0 | 4.15 | 1.6 / 2.9 / 4.2 % | 0.34 / 0.59 / 0.89 | 39 / 61 / 124 / 26 | 36.4 |
| Q3 0.42–0.57 M | 14.7 | 3.10 | 2.5 / 4.3 / 6.0 % | 0.39 / 0.64 / 0.91 | 34 / 62 / 117 / 37 | 47.1 |
| Q4 0.57–1.35 M | 9.6 | 2.20 | 3.1 / 5.5 / 8.4 % | 0.32 / 0.57 / 0.81 | 49 / 56 / 124 / 21 | 76.7 |

| if every N = n + 1 strip were a further x % of L shorter | 0.5 % | 1 % | 2 % | 3 % | 5 % |
|---|---|---|---|---|---|
| files gaining a set | 27 | 92 | 279 | 461 | 725 |
| WA gain (share of total) | 10.6 (0.6 %) | 35.3 (1.9 %) | 106.2 (5.7 %) | 174.6 (9.3 %) | 290.7 (15.5 %) |

The next set is a median 0.6 of a set away in every quartile; in length it is 2.2 % of L for small
sets and 5.5 % for large ones. Inflated-area density of the best N = n + 1 strip: mean 0.826, p90
0.854, max 0.918. The remaining score is in **packing quality (phase-2 compression)**, not in choice:
each further 1 % of compression is worth ~2–4 % of total WA, half of it on top-half A_set files.

**4. Free geometric waste.** *Border: none.* Containment already uses the original shape: BLF's IFP
comes from `origBox` (`place/blf.cpp`), phase 2's from `obox` = bounds of the rotated `orig`
(`opt/state.cpp` `makeRot`, `ifp`), and `usedLength` takes max x of `orig`; margins are 1 Clipper
unit = 1e-4 mm (BLF) and 1e-7 mm (phase 2) per side, the validator ±1e-9 (checker ±1e-6). The
0.501 mm colShape never meets the border. Other systematic slack of colShape against the exact
0.5 mm offset (per set; strip length = slack area × (n + 1) / W, an upper bound that assumes every
mm² of slack sits in a contact):

| slack | % of A_set | mm² per set (median) | strip length at N = n + 1 (median / p90) |
|---|---|---|---|
| miter corners (limit 2) vs round | 0.001 % | 6 | 0.1 / 0.1 mm |
| 0.501 vs 0.5 mm (gap ≥ 1.002) | 0.003 % | 13 | 0.2 / 0.2 mm |
| outward simplification, 0.25 % budget (mean 0.162 % of the offset area, research/results.md §2) | 0.165 % | 691 | 8.3 / 8.7 mm |
| all | 0.169 % | 711 | 8.6 / 8.9 mm = 0.14 % of L |

Only 1 file (full1000; 2 in abE0) ends with its N = n + 1 strip within that bound of L (WA 0.2–0.6);
if the whole excess distribution moved by 0.14 % of L, ≲ 8 files (~3). Removing the simplification
would cost its speed-up (collision 3.2×, NFP 17×, §0). The nfpShape +0.001 mm acts in phase 1 only;
the validator's 1.0001 never binds (colShapes keep ≥ 1.002). For scale, the statement's 1 mm gap
itself costs 1.61 % of A_set, 78 mm of strip at N = n + 1.

**Verdict on training a model: don't.**
1. No per-file choice (configuration, seed, phase-1 variant) beats noise: CV selectors lose to the best fixed choice, and per-config means gain less than pseudo-configs of identical runs.
2. The 1.25 % oracle gap on 1000 files (23.95e6) is run-to-run noise that a new seed reproduces; a selector can realise ≈ 0 of it, and a variant selector only saves ~2 s.
3. 80 % of WA is packing headroom and the next set is a median 0.6 set (2–5.5 % of L) away: the score is in phase-2 compression, where a model does not help.

**Levers, ranked by estimated total-WA gain per 1000 files** (WA in 1e6 mm²; total ≈ 1871 at 60 s):

| rank | lever | estimated gain | basis |
|---|---|---|---|
| 1 | stronger phase-2 compression of the N = n + 1 strip | −35 per +1 % of L, −106 per +2 %, −175 per +3 % | item 3 table; phase 2 now plateaus ~2–2.5 % below its start (§14.8) |
| 2 | more phase-2 CPU time | 20 → 60 s measured −51.5 (abE0 1922.9 → full1000 1871.4); 60 → 100 s −6 to −20 (done, §14.6); 4 → 16 threads not measured on 1000 files | §14.2, §14.6 |
| 3 | colShape slack (simplification budget 0.25 % → less) | ≤ −0.6 at the end state, ≲ −3 if the excess distribution shifts by 0.14 % of L; costs collision/NFP speed | item 4 |
| 4 | per-file choice of seed / configuration by a model | ≈ 0 (ceiling 23.95 for two runs, all noise) | item 1 |
| 5 | phase-1 variant selector | net loss: ≤ −0.8 from time, +10 (4 variants) to +65 (1 variant) from lost phase-1 n0 | item 2 |
| — | border containment | 0 (already the original shape) | item 4 |

Not measured: seed noise on all 1000 files (only 10 files × 3 seeds, at `--jobs 1`); any effect at
16 threads (every run here used 4); the exact colShape simplification area per type (taken from the
task-3 measurement at 0.505 mm, mean 0.162 %); the hidden data's distribution (the synthetic set's
oracle gap, 2.98 %, is dominated by phase-1 timing on high-vertex files under load).

### 14.16 Phase-2 speed profile (2026-12-15)

Question: where does the time go, and what makes the solver faster **without changing what it
computes**? A pure speed-up of phase 2 is worth about as much as extra time (§14.2, §14.6).

**Method.** Files: training `set_000376` (A_set 0.20 M mm², the smallest), `set_000046` (0.42 M,
median), `set_000563` (1.35 M, the largest); synthetic (`data/synth`, seed 2026) `set_004_e_many`
(30 types, 3 circles, up to 254 vertices), `set_013_e_many` (22 types, up to 256),
`set_039_d_hivert` (8 types, 3843 vertices per set). Throughput: `--threads 4 --time 20`, one
solver process at a time on a quiet machine. Function split: gprof (`-pg`, linked with
`-Wl,--disable-dynamicbase`, otherwise the profile is empty). MinGW gprof samples only the main
thread and its `mcount` is not thread-safe (a `-pg` build with a 4-thread phase 1 hung), so each
profile is a `--threads 1 --time 30` run minus a `--phase1-only` run of the same file. CRT functions
(`fmin`, `fmax`, `__isnan`, `nearbyint`) have no call counts, so the split is by self time. Per-stage
counters come from a scratch build with counters in `collide`, `Grid::query` and `State::eval`
(`--threads 1 --time 30`, phase-2 delta). The scratch builds and scripts are not in the repo.

**Per phase, before** (`--threads 4 --time 20`; µs/eval from the fixed-work runs below, 1 worker):

| file | colShape vertices of the moved item (mean) | phase 1 | phase-2 evals/s per worker | µs per eval |
|---|---|---|---|---|
| set_000376 | 11.7 | 0.98 s | 470 k | 2.2 |
| set_000046 | 21.6 | 3.04 s | 351 k | 2.8 |
| set_000563 | 14.3 | 1.82 s | 459 k | 2.0 |
| set_004_e_many | 135.9 | 8.04 s | 142 k | 10.8 |
| set_013_e_many | 54.0 | 11.87 s (cap 12 s, variants cut) | 57 k | 15.8 |
| set_039_d_hivert | 75.3 | 3.74 s | 212 k | 4.6 |

**Phase-2 hotspots, before** (share of phase-2 self time):

| function group | 376 | 046 | 563 | e004 | e013 | d039 |
|---|---|---|---|---|---|---|
| CRT `fmin`/`fmax` + `__isnan` (called from `collide` edge boxes, `overlapProxy`, `clampIfp`) | 30.1 % | 30.5 % | 27.2 % | 46.1 % | 45.0 % | 54.5 % |
| `collide::overlapProxy` | 43.5 % | 38.7 % | 43.2 % | 4.2 % | 8.1 % | 12.6 % |
| `collide::collide` self (pole fail-fast, edge boxes) | 16.1 % | 16.7 % | 13.8 % | 18.7 % | 21.1 % | 18.2 % |
| `geom::segmentsIntersect` | 0.8 % | 1.2 % | 0.9 % | 22.2 % | 18.9 % | 2.8 % |
| `Grid::query` | 3.8 % | 6.5 % | 4.3 % | 1.2 % | 1.9 % | 1.8 % |
| `geom::pointInPolygon` | 1.5 % | 2.0 % | 1.4 % | 3.6 % | 2.2 % | 3.2 % |
| append BLF (Clipper, NFPs) when N advances | 0.9 % | 0.0 % | 3.9 % | 2.5 % | 0.0 % | 3.4 % |
| sampling, coordinate descent, `eval` self, `translateInto` | 2.5 % | 2.4 % | 3.9 % | 0.6 % | 1.2 % | 3.2 % |
| allocation, state copies (`poses`/`restore`), weights, validator | ≤ 0.5 % | ≤ 0.5 % | ≤ 0.3 % | ≤ 0.7 % | ≤ 0.8 % | ≤ 0.1 % |

GCC inlines `std::fmin`/`std::fmax` (as `minsd`/`maxsd`) only under `-ffinite-math-only
-fno-signed-zeros`. Without those flags every call goes to the MinGW CRT, which calls `__isnan`
again. The proxy loop makes one such call per pole pair (100 per proxy on training pieces) and the
edge stage of `collide` makes 4 per edge. NFP generation, the validator and allocation are not
phase-2 hotspots. Phase 1 is a different story: the CRT `nearbyint` (x87 `fldcw`/`frndint`/`fclex`,
called by Clipper's sweep line) is **48–75 % of phase-1 time** on these files.

**Work per evaluation** (counters, phase 2; the speed-ups below do not change them):

| | 376 | 046 | 563 | e004 | e013 | d039 |
|---|---|---|---|---|---|---|
| narrow tests (grid neighbours) per eval | 3.0 | 3.4 | 2.7 | 4.4 | 6.7 | 3.2 |
| decided by a pole overlap | 46 % | 49 % | 48 % | 18 % | 14 % | 28 % |
| reaching the edge stage | 54 % | 51 % | 52 % | 82 % | 86 % | 73 % |
| edges scanned per edge stage (B + A) | 28 | 39 | 33 | 172 | 68 | 138 |
| segment tests per edge stage | 1.5 | 1.7 | 1.3 | 81 | 33 | 6.9 |
| proxy calls per eval / pole pairs per proxy | 2.1 / 100 | 2.3 / 100 | 1.9 / 100 | 2.1 / 49 | 2.5 / 66 | 2.1 / 68 |
| evals that stop early at their bound | 86 % | 86 % | 86 % | 87 % | 86 % | 86 % |

The containment step (`pointInPolygon`) never decided a collision. The grid query returns only
boxes that overlap, so the AABB step of `collide` never rejects.

**Heavy-synth diagnosis.** *0 evaluations* was a property of the code before §14.14. In
`runs/20261214-123427_synth_base` (20 s, 4 threads), 15 of the 54 packable files made 0 phase-2
evaluations. The logs show four causes, and none of them is the per-evaluation cost:
(a) phase 1 overran its cap: `set_004` spent 19.2 s and `set_021` 17.2 s in phase 1, because single
NFPs of 250-vertex shapes take seconds and the deadline is only checked between NFPs; phase 2 then
had ≤ 0.01 s;
(b) every variant was cut with n0 = 0, so each worker first had to build a one-set BLF on the
exact shapes, and that BLF did not finish: `set_039` spent all 5.1 s of phase 2 there (NFPs of
182 vertices, 152 ms each), and so did 012, 022, 031, 032, 040, 043, 052 and 057 (3.9–6.5 s
each; 012 and 052 still got n = 1–2 from those BLFs alone);
(c) a piece fits at no policy angle (013, 023, 058), so the append BLF fails and the worker exits
at once (≤ 0.003 s);
(d) `set_025_h` made 104 M `separate()` calls and 0 evaluations. The piece h25_strip0 is longer than
L at its angle, so its IFP is empty and `clampIfp` leaves it in place. `separate()` then sees no
collision and reports success, the length never drops, and `explore()` spins until the deadline.
The §14.14 fixes (floors, fallback angles, NFP cap) removed (a)–(d) on this set. No current run
shows 0 evaluations (`runs/20261214-132403_synth_fix`: every file that runs phase 2 is above 16 k
evaluations/s per worker).

Today the heavy files lose time in two ways. **Phase 1** takes 8.0 / 11.9 / 3.7 s of the 17.5 s at
`--time 20` (≤ 12 % of the default 100 s), and 73–75 % of that is `nearbyint`. **An evaluation**
costs 4.6–15.8 µs against 2.0–2.8 µs on training, and the cost follows the vertex count. The moved
item has 54–136 colShape vertices against 12–22. The edge stage scans 68–172 edges and runs 7–81
segment tests against 28–39 and 1.3–1.7. 73–86 % of the narrow tests reach the edge stage, because
10 poles cover a star or a wavy outline poorly. Collide, segment tests and the CRT calls are
75–87 % of phase 2. Cause (d) is still possible in principle: nothing stops `explore()` when an
item's IFP is empty at `Lc`. It was not seen after §14.14 (open).

**Speed-ups ranked by gain / effort** (estimates from the profile; measured where marked):

| # | change | same result? | expected | measured | effort | status |
|---|---|---|---|---|---|---|
| 1 | inline `fmin`/`fmax` with the CRT's exact semantics in `collide`, `State`, `refine` | yes | removes the 27–55 % CRT share: 1.4–2.2× | **1.35–1.67×** | trivial | **done** |
| 2 | phase 1: let GCC inline `nearbyint` as SSE4.1 `roundsd` (`-msse4.1`; the same round-to-nearest-even result) | yes | phase 1 2–4× | scratch build, phase 1 uncapped, 4 threads: 0.94→0.57, 2.99→1.43, 1.84→0.91, 8.0→2.9, 15.0→4.5 (cut at 12 s today), 3.8→1.2 s; phase-1 outputs byte-identical on 6 files, full fixed-work runs identical on 4, phase 2 unchanged | one compile flag, but the binary then needs an SSE4.1 CPU (every x86-64 since 2008–2011) | rejected (2026-12-16): keep the baseline x86-64 target; a judge CPU without SSE4.1 would crash on every file |
| 3 | early exit inside the proxy: return once `sum + w·sqrt(alpha_partial)·sqrt(lamA·lamB)` reaches the eval bound | yes | 86 % of evals stop at the bound: 5–15 % on training | **+4–9 % training, 0–4 % synth** | small | **done** |
| 4 | edge-chunk boxes (one box per 8 consecutive edges, local frame + offset) to skip whole chunks against the AABB-intersection box | yes (same edge pairs tested) | edge scan 68–172 → ~30 per edge stage: 1.2–1.4× heavy, ~1.0× training | — | medium | no |
| 5 | one pass over the pole pairs for `collide`'s fail-fast and the proxy (same summation order) | yes | saves the fail-fast pass for the ~70 % of narrow tests that collide: 1.05–1.15× training | — | medium | no |
| 6 | exact coarse-superset filter before the edge stage (coarse shapes disjoint ⇒ colShapes disjoint) | yes | only for the 14–73 % of edge-stage tests that do not collide; uncertain for interlocking stars | — | medium | no |
| 7 | grid cells that hold the boxes (no `where_[]` indirection), order kept | yes | Grid 2–11 %: 1.02–1.05× | — | small | no |
| 8 | translate the candidate ring lazily (only when a neighbour reaches the edge stage) | yes | `translateInto` 0.3–1.6 %: ≤ 1.02× | — | small | no |
| 9 | coarser colShape for heavy types (`--param`) | no: fewer feasible poses | collide cost ∝ vertices: 3–5× on 250-vertex types; costs density like the NFP cap (§14.14) | — | small | no |
| 10 | time-capped phase 1 on heavy files (`--param`) | no | frees 4–9 s at `--time 20`, ≤ 9 % of the 100 s budget; #2 gives most of it for free | — | small | no |
| 11 | better thread use | no | 16 workers on 8 cores already give ~200 k vs ~400 k evals/s per worker (§13.2): SMT adds no evaluations; only overlapping phase 1 and 2 would help, and that changes the search | — | medium | no |
| 12 | fewer allocations / state copies in the inner loop | yes | ≤ 0.8 % of phase 2 (`eval` reuses member buffers): nothing to gain | — | — | no |

**Implemented (pure speed-ups, in the tree, no flag).**

1. `geom::fastMin` / `geom::fastMax` (`geom/vec.hpp`): `(x <= y || y != y) ? x : y` and
   `(x >= y || y != y) ? x : y`. These are the MinGW CRT's `fmin`/`fmax`, read from its
   disassembly: x on ties, x when y is NaN, otherwise y. They give the same bits for every input,
   ±0 and NaN included. They replace `std::fmin`/`std::fmax` in `collide/collide.cpp`,
   `opt/state.cpp` and `opt/gls.cpp`. The validator (`geom/polygon.cpp`, `validate/`) is untouched.
2. `collide::addOverlapBelow(A, B, w, sum, ub)` (`collide/collide.cpp`), called by `State::eval` in
   place of `sum += w * overlapProxy(A, B)`. Both functions share the pole-pair term `poleTerm`.
   After each outer pole it checks whether `sum + w·(sqrt(alpha)·sqrt(lamA·lamB))` has reached the
   bound. Every term is > 0 and every rounded step is monotone, so a partial value ≥ ub proves the
   full one is ≥ ub. Below the bound the value is the old expression bit for bit. Every caller of
   `eval` only tests `v < bound`, so it gets the same answer. `addPairs`/`load` keep the exact
   `overlapProxy`.

Collision shapes, the tests that decide feasibility and the validator are unchanged.

**Proof: identical output at fixed work.** §13.4's `--threads 1 --iters N` reproduces only when
phase 1 finishes inside its cap. With one thread, phase 1 of set_000046 and of all three synth
files is cut at 12 s. Two test knobs fix that: `--p1-threads T` (phase-1 threads) and `--p1-cap S`
(phase-1 cap). Both default to today's behaviour (`main.cpp`). The knobs change nothing:
set_000376 `--threads 1 --iters 300` on the old binary and `--threads 1 --p1-threads 4 --p1-cap 300
--iters 300` give byte-identical files. Protocol: `--threads 1 --p1-threads 4 --p1-cap 300 --time
3000 --seed 1 --iters K`, base = the tree before this section, new = both speed-ups. Phase 1 was
never cut. The outputs were compared with a byte compare, and every new output passes
`tools/checker.py`.

| file | K | n | evals (both) | phase 2 base → new | evals/s base → new | speed-up (#1 alone) | output |
|---|---|---|---|---|---|---|---|
| set_000376 | 1500 | 36 | 10 066 351 | 22.48 → 15.14 s | 448 k → 665 k | 1.49× (1.35×) | identical |
| set_000046 | 1500 | 17 | 4 296 659 | 12.18 → 8.28 s | 353 k → 519 k | 1.47× (1.37×) | identical |
| set_000563 | 1500 | 5 | 3 344 522 | 6.68 → 4.38 s | 501 k → 763 k | 1.52× (1.42×) | identical |
| set_004_e_many | 600 | 1 | 857 014 | 9.29 → 5.84 s | 92 k → 147 k | 1.59× (1.58×) | identical |
| set_013_e_many | 600 | 3 | 1 866 124 | 29.53 → 18.73 s | 63 k → 100 k | 1.58× (1.54×) | identical |
| set_039_d_hivert | 600 | 2 | 1 114 502 | 5.09 → 2.92 s | 219 k → 381 k | 1.74× (1.67×) | identical |

**Evaluations/s at `--threads 4 --time 20`** (before = the same tree without the two speed-ups;
one process at a time). The runs are time-limited, so they follow different trajectories (e004:
1.26× here against 1.59× at fixed work). n is unchanged, and every output passes `checker.py`.

| file | phase 1 before / after | evals/s per worker before → after | ratio | GLS iterations before → after | n |
|---|---|---|---|---|---|
| set_000376 | 0.98 / 0.92 s | 470 k → 733 k | 1.56× | 6 417 → 10 726 | 36 / 36 |
| set_000046 | 3.04 / 3.00 s | 351 k → 515 k | 1.47× | 6 458 → 8 316 | 17 / 17 |
| set_000563 | 1.82 / 1.86 s | 459 k → 719 k | 1.57× | 8 763 → 11 759 | 5 / 5 |
| set_004_e_many | 8.04 / 7.97 s | 142 k → 180 k | 1.26× | 2 710 → 2 655 | 1 / 1 |
| set_013_e_many | 11.87 / 11.88 s | 57 k → 95 k | 1.67× | 338 → 603 | 3 / 3 |
| set_039_d_hivert | 3.74 / 3.74 s | 212 k → 372 k | 1.76× | 4 939 → 7 186 | 2 / 2 |

Tests after the change: `nest_tests` 54 825 checks, 0 failed (the `opt_explore` group runs
`improve()` twice and requires identical results); `python -m pytest tools/tests` 104 passed.

Not measured: a bench of the WA effect (the change is a pure speed-up, worth roughly
+50 % phase-2 time, cf. §14.6); 16-thread rates; Linux builds (glibc's `fmin` may pick the other
zero on ties, where the inline helpers keep the MinGW choice).

### 14.17 Phase-2 compression (2026-12-15)

Question: can phase 2 compress the N = n + 1 strip further (§14.15: 80 % of WA is packing headroom;
1 % of L more compression ≈ +92 sets per 1000 files)? Prototypes behind `--param` knobs (default off),
A/B by total WA. Script: `research/p2c_compare.py` (total WA, sets, mean excess of the first unsolved N,
and the continuous score WAc below). Binaries: `runs/bin/p2c_base` (tree before this section),
`runs/bin/p2c_proto1` (step 0 + knobs; with default flags byte-identical to p2c_base: `--threads 1
--iters 400 --seed 7` on set_000119, `cmp`).

**Step 0: no-op `separate()` spin (§14.16 cause (d)).** An item whose current angle is longer than the
shrunk container (empty IFP) was left outside it by `clampIfp`; `separate()` saw no collision and
returned Feasible at once, `usedLength()` never dropped, and `explore()` looped until the deadline
(with `--iters` and no deadline it would never stop: no GLS iteration is counted). Fix
(`opt/explore.cpp`): `fitContainer(State&)` runs after every shrink and moves each item whose angle no
longer fits to the fitting policy angle of least weighted overlap (clamped into its IFP);
`minFitLength(State&)` is checked once per `explore()`: when some type fits [0, L] × [0, W] at no
policy angle, `explore()` returns at once and counts `ExploreStats::unreachable`, and the worker
stops (`nest: phase2 worker k: N=… unreachable`). On training data neither ever fires (outputs
byte-identical). Test group `opt_step0`: a 110 × 20 strip placed flat in a 100 × 120 sheet (explore
reaches L in 20 `separate()` calls, < 1 ms; with the fix disabled: 34.8 M no-op calls until the 5 s guard, no layout), and a 120 × 60
piece in a 100 × 50 sheet (returns at once, `unreachable` = 1, 0 `separate()` calls).

**Where phase-2 time goes at the plateau** (`NEST_DEBUG=1`, `--threads 4 --time 40`, set_000145 /
463 / 030). The plateau time of §14.2 is spent in a few long failed separations. A failed
`separate()` lasts 1.2–9.6 s (200–1200 GLS iterations: 3 strikes of ≥ 50 non-improving
iterations; 1–26 colliding pairs left); a successful one 0.04–5 s. With the defaults (r0 = 1 %,
×1.5 on success up to 2 %, `failMode 1` = 4 disrupt-and-retry attempts at the same length, then
r / 2 down to 0.1 %) one length gets five attempts before r halves. set_000463: lbest 6058.1 at
6.3 s, 0.97 % above L = 6000, so every worker tried ltry = L, four or five times each, until the
end (35 s: 14 failures of 4.2–9.6 s, 4 attempts cut by the deadline), no success. set_000145:
plateau from 5.8 s to 24.4 s; the one success came at r = 0.5 %, and the workers that adopted
it went back to r0 = 1 % (share mode) and failed again.

**Sparrow** (Gardeyn & Wauters 2025, github.com/JeroenGar/sparrow, `src/optimizer/{explore,compress,
separator}.rs`, `src/config.rs`; read for ideas, no code copied) against phase 2:

| | sparrow | phase 2 (before) |
|---|---|---|
| exploration step | fixed 0.1 % of the width per success | r0 1 %, ×1.5 per success up to 2 %, /2 per failure down to 0.1 % |
| split of a shrink | exploration: items right of the strip centre shift; compression: random x | items beyond the new length are clamped at the right end (`shrinkMode 0`) |
| failure | never backs off: pool of failed (infeasible) layouts sorted by loss, pick a rank by the absolute value of N(0, 0.25) × pool size, disrupt, separate again at the same width | 4 retries (disrupt the last failed state) at the same length, then back to the best feasible layout with r / 2 |
| disruption | swap two large items (the largest types that together hold 75 % of the total convex-hull area) of different area and diameter, and move the items whose pole of inaccessibility lies inside one of them along with it | swap two items of different types from the largest quarter (by area) whose rotated boxes are similar |
| compression phase | last 20 % of the time: from the best feasible layout, shrink by a step decaying linearly in time from 0.05 % to 0.001 % at a random split, separate (100 iterations / 5 strikes), keep on success, revert on failure | none (the exploration loop runs to the deadline) |
| separator | 200 non-improving iterations (100 in compression), strikes counted when the strike's best loss is not 2 % below its start, 3 workers move the items in their own order and the best is kept | 50 non-improving iterations (an improvement must be 1 %), 3 strikes, one worker per layout; workers share the best layout |
| GLS weights | ×(1.2 + 0.8·o/o_max) on colliding pairs, ×0.95 otherwise, clamp [1, 1e10] | same constants, no upper clamp |
| sample counts | 50 container + 25 focused, 3 descents | 32 + 32, 3 descents |

**Candidates** (all `--param` knobs in `opt::Params`, default off; `research/p2c_compare.py`):

| knob | default | effect when set |
|---|---|---|
| `r0`, `rMax`, `rMin`, `maxContFails` (existing) | 0.01, 0.02, 0.001, 4 | first step, cap after successes (×1.5), floor after failures (/2), disrupt-and-retry attempts at one length |
| `rCapFail` | 0 (off) | after the first failed separation of an N, steps are capped at this value |
| `adoptR` | 0 | share mode: 1 = a worker that adopts a shorter layout keeps its r instead of restarting at r0 |
| `stepDiv` | 1 (off) | worker k shrinks by r · stepDiv^−(k mod 4): a portfolio of step sizes over the workers |
| `splitMode`, `splitBelow`, `splitK` | 0, 1.0, 16 | steps with r ≤ splitBelow shift the items right of a split x left by the step instead of clamping at the right end: 1 = random x (sparrow compression); 2 = sparse split: the x of least created overlap among splitK random positions and the right-end clamp (`State::splitCost`, exact for interior x) |
| `nMaxSmall` | 0 (off) | nMax of `separate()` for steps r ≤ splitBelow (fail fast); not benched |
| `rJump` | 0 (off) | once lbest − L ≤ rJump · (first lbest), try L directly; the next direct try waits until the gap to L has halved |

WAc = Σ (L·W − n_c·A_set) with n_c = n + max(0, 1 − δ), δ = (n + 1)(1 − L/len) (§14.15): the
contest WA with the unfinished set n + 1 credited by the share of it that fits at the best length
reached. It moves with every shrink, not only when a set completes, so it separates candidates that
the set counts cannot (paired standard error over files given as ±). Every run below: 100 % valid,
0 timeouts, `--threads 4 --jobs 3` (12 threads), same binary `p2c_proto1`.

**Screen: 50-file tuning sample** (`--sample 50 --sample-seed 11 --time 20`, seed 1 unless noted;
differences against base seed 1, WA in 10⁶; "excess" = mean len/L − 1 of the first unsolved N):

| run | knobs | total WA | sets | dWA | sets gained / lost | dWAc ± se | excess |
|---|---|---|---|---|---|---|---|
| base | — | 96.555 | 941 | — | — | — | 3.61 % |
| base, seed 2 (noise) | — | 95.988 | 943 | −0.57 | 3 / 1 | +0.06 ± 0.34 | 3.75 % |
| cf1 | `maxContFails=1 rMin=0.0002` | 96.782 | 940 | +0.23 | 1 / 2 | −0.39 ± 0.36 | 3.35 % |
| **small** | `r0=0.002 rMax=0.005 rMin=0.0002 maxContFails=1` | 97.075 | 940 | +0.52 | 3 / 4 | **−1.59 ± 0.36** | 2.93 % |
| small, seed 2 | same | 96.591 | 941 | +0.04 | 2 / 2 | −1.23 ± 0.37 | 3.17 % |
| small3 | small, `rMax=0.003` | 96.710 | 941 | +0.16 | 2 / 2 | −1.03 ± 0.37 | 3.18 % |
| small10 | `r0=0.005 rMax=0.01 rCapFail=0.005 rMin=0.0002 maxContFails=1` | 96.638 | 940 | +0.08 | 1 / 2 | −0.75 ± 0.36 | 3.17 % |
| sparrow step | `r0=rMax=rMin=0.001 maxContFails=100000` | 97.274 | 939 | +0.72 | 1 / 3 | −1.07 ± 0.38 | 3.01 % |
| cap | `rCapFail=0.005 rMin=0.0002 maxContFails=1 adoptR=1` | 96.346 | 942 | −0.21 | 3 / 2 | −0.83 ± 0.30 | 3.39 % |
| div | `stepDiv=2 rMin=0.0002 maxContFails=1 adoptR=1` | 97.099 | 939 | +0.54 | 1 / 3 | −1.29 ± 0.30 | 3.01 % |
| cap + sparse split | cap, `splitMode=2 splitBelow=0.005` | 96.802 | 941 | +0.25 | 3 / 3 | −0.38 ± 0.38 | 3.36 % |
| cap + random split | cap, `splitMode=1 splitBelow=0.005` | 97.232 | 939 | +0.68 | 2 / 4 | −0.61 ± 0.41 | 3.17 % |
| adoptR | `adoptR=1` | 96.187 | 941 | −0.37 | 2 / 2 | +0.36 ± 0.34 | 3.76 % |
| small + mU 3 | small, `mU=3` | 99.497 | 933 | +2.94 | 0 / 8 | +2.33 ± 0.48 | 3.36 % |
| small + mD 0.9 | small, `mD=0.9` | 97.318 | 939 | +0.76 | 1 / 3 | −1.71 ± 0.38 | 2.82 % |
| small + jump | small, `rJump=0.015` | 97.571 | 939 | +1.02 | 1 / 3 | −0.41 ± 0.40 | 3.12 % |

Reading of the screen:

- **Smaller steps compress further, and that is the only strong effect.** Every run with steps
  ≤ 0.5 % and one retry (small, small3, sparrow step, div, small + mD 0.9) shortens the unsolved
  strip: WAc −1.0 to −1.7 × 10⁶ (3–5 se), mean excess 3.61 % → 2.8–3.2 %. A separation of a
  0.5 % step succeeds more often and is cheaper (200-file slice, below: 80.7 `separate()` calls
  per file instead of 23.5, 22 % feasible instead of 13 %, 11 255 GLS iterations per file instead
  of 6 048 in the same time). Steps that stay large first (cap, small10: 1 % until the first
  failure) give about half of it.
- **The shorter strip does not complete more sets at 20 s.** Sets: −1 / 0 (small seeds 1 / 2),
  −2 (sparrow step), 3–4 files gained and 3–4 lost per run, i.e. the same churn as the base seed
  pair (3 / 1). The lost files (set_000092, 609, 630, 665 for small) end 0.14–1.65 % short of the
  lost N. On set_000630 (debug log) small stalled 0.39 % above L, while the base got there with a
  1 % jump: the base tries ltry = L as soon as L is within r ≤ 2 % of lbest, small only within
  0.5 %.
- **Sparse split (splitMode 2) does not help.** Against cap alone: dWAc +0.45 ± 0.29 (worse),
  sets −1; random split (splitMode 1, sparrow's compression move): +0.22 ± 0.36, sets −3.
  The sparse split picks the split of least created overlap (`State::splitCost`, checked exact
  against `shrinkAt` in `opt_compress`), but the share of successful separations stays where it
  was (15 % against 14 % for cap; 3.8 against 3.7 successes per file), so a lower starting overlap
  does not make the shrink easier to resolve.
- **Adoption without the r reset** (adoptR alone): noise (+0.36 ± 0.34).
- **Direct tries at L on top of small steps** (rJump 0.015, written after the 200-file runs below
  to recover the lost files): worse than small alone (WAc +1.18 ± 0.41, sets −1; −2 against the
  base). A failed try at L costs a long separation and the time is missing from the small steps.
- **GLS constants:** mU 3 is clearly worse (+3.9 ± 0.4 WAc and −7 sets against small), mD 0.9
  is equal to small (−0.12 ± 0.30). The defaults stay (they are sparrow's).

**200-file slice** (`--range 200 399 --time 20`, training files set_000200–399; two of them,
set_000247 and 310, are also in the tuning sample). "se" is the paired standard error over files
of the total-WA difference against base seed 1.

| run | total WA | sets | dWA ± se | sets gained / lost | dWAc ± se | excess |
|---|---|---|---|---|---|---|
| base, seed 1 | 376.069 | 3677 | — | — | — | 4.03 % |
| base, seed 2 (noise) | 377.730 | 3674 | +1.66 ± 2.28 | 8 / 11 | −0.43 ± 0.72 | 3.89 % |
| small, seed 1 | 374.922 | 3679 | −1.15 ± 1.98 | 10 / 8 | −6.90 ± 0.68 | 3.57 % |
| small, seed 2 | 375.793 | 3677 | −0.28 | 10 / 10 | −6.57 ± 0.68 | 3.56 % |
| cap, seed 1 | 376.571 | 3676 | +0.50 ± 1.75 | 7 / 8 | −1.55 ± 0.62 | 3.88 % |

Two seeds each: base 376.90 × 10⁶ (3675.5 sets), small 375.36 × 10⁶ (3678 sets): small is
1.54 × 10⁶ (0.41 %) lower, less than the measured seed noise of the base (1.66 × 10⁶ between its two
seeds; 0.87 × 10⁶ between the two seeds of small). The compression itself is not in doubt
(WAc −6.6 to −6.9 × 10⁶ at 10 se, excess 4.0 % → 3.6 % in every quartile of A_set), but at 20 s it
does not turn into sets beyond noise. That is about what §14.15 predicts: a uniform 0.5 % shorter
strip gains 27 sets per 1000 files, ≈ 5 on 200 files (seen: +2.5), less than the 8–11 files that
gain or lose a set between two seeds of the same configuration. One or two seeds of a 200-file run at
20 s cannot resolve an effect of this size.

**Synthetic (60 files) and ESICUP held-out (24 files)**, `--all --time 20`, against base seed 1:

| set | run | total WA | sets | dWA | gained / lost | dWAc ± se | excess |
|---|---|---|---|---|---|---|---|
| synth | base, seed 1 | 226.850 | 208 | — | — | — | 14.97 % |
| synth | base, seed 2 (noise) | 227.126 | 209 | +0.28 | 2 / 1 | +0.31 ± 1.05 | 15.59 % |
| synth | small | 226.097 | 208 | −0.75 | 1 / 1 | −1.02 ± 0.63 | 14.66 % |
| synth | cap | 225.661 | 208 | −1.19 | 2 / 2 | −0.67 ± 0.59 | 15.81 % |
| ESICUP | base, seed 1 | 96.834 | 67 | — | — | — | 7.41 % |
| ESICUP | base, seed 2 (noise) | 96.834 | 67 | 0 | 0 / 0 | +0.01 ± 0.26 | 7.26 % |
| ESICUP | small | 96.834 | 67 | 0 | 0 / 0 | −0.56 ± 0.35 | 6.24 % |
| ESICUP | cap | 96.834 | 67 | 0 | 0 / 0 | −0.05 ± 0.13 | 7.26 % |

Neither loses on synth or ESICUP. On ESICUP the set counts do not move at all: 14 of the 24 files
already place the upper bound `ub_gap`, set_gardeyn9 logs no length for n + 1, and the other 9 end
6–7 % (mean) short of the next set, too far for any step schedule at 20 s.

**100 s confirmation** (50-file sample, `--time 100`, seed 1, `p2c_proto1`; ≈ 28 min per run):

| run | total WA | sets | dWA ± se | sets gained / lost | dWAc ± se | excess | `separate()` per file (feasible) |
|---|---|---|---|---|---|---|---|
| base | 94.544 | 946 | — | — | — | 3.31 % | 81.5 (6 %) |
| small | 92.968 | 950 | −1.58 ± 0.98 | 4 / 0 | −1.57 ± 0.27 | 3.25 % | 218.2 (18 %) |

At 100 s the compression does convert: small gains set_000194 (29 → 30), 573 (34 → 35), 644
(35 → 36) and 669 (7 → 8), where the base ended 0.2–1.3 % short, and loses none. One seed only:
the 20 s seed noise on these 50 files is 0.57 × 10⁶ (per-file se 0.64 × 10⁶), so −1.58 × 10⁶ is
1.6 se. (Base 100 s against base 20 s: +5 sets, −2.01 × 10⁶, in line with §14.6.)

**Decision: no default changes.** The only change in default behaviour is the step-0 fix, which
never fires on the training data (outputs byte-identical with `p2c_base`: set_000119 `--threads 1
--iters 400 --seed 7`, set_000987 `--threads 1 --iters 3000 --seed 3`). The best candidate, small
(`r0=0.002 rMax=0.005 rMin=0.0002 maxContFails=1`), compresses clearly (WAc −6.6 × 10⁶ ± 0.7 on
200 files, −1.2 to −1.6 × 10⁶ on 50, better on synth and ESICUP) and does not lose on synth or
ESICUP, but it misses the brief's gate: on the 200-file slice at 20 s its two-seed mean is
1.54 × 10⁶ below the base's, less than the base's own seed difference (1.66 × 10⁶). The 100 s run
suggests that the 20 s gate understates it: with 5× the time the extra compression completes sets
(4 / 0), but that is one seed on 50 files. Next step, if wanted: the same gate at 100 s on the 200-file slice, one
seed per arm first (≈ 1.8 h per run at `--jobs 3 --threads 4`):

```
python tools/bench.py --range 200 399 --jobs 3 --label p2c200x100_base_s1 --solver <abs>/runs/bin/p2c_proto2/nest.exe -- --threads 4 --seed 1
python tools/bench.py --range 200 399 --jobs 3 --label p2c200x100_small_s1 --solver <abs>/runs/bin/p2c_proto2/nest.exe -- --threads 4 --seed 1 --param r0=0.002 --param rMax=0.005 --param rMin=0.0002 --param maxContFails=1
python research/p2c_compare.py p2c200x100_small_s1 --ref p2c200x100_base_s1
```

Switching it on is then a four-number change of `opt::Params` (`r0`, `rMax`, `rMin`,
`maxContFails`), followed by `nest_tests`.

**100 s gate on the 200-file slice (2026-12-16, done).** Commands above, `p2c_proto2` (= commit
`02dbe1f`), runs `runs/20261216-072303_p2c200x100_base_s1` and `runs/20261216-091217_p2c200x100_small_s1`:

| run | total WA | sets | dWA | sets gained / lost | dWAc ± se | excess | invalid |
|---|---|---|---|---|---|---|---|
| base | 368.000 | 3696 | — | — | — | 3.66 % | 0 |
| small | 368.170 | 3696 | +0.17 | 6 / 6 | −5.41 ± 0.72 | 3.25 % | 0 |

Small compresses further again (WAc −5.4 × 10⁶, mean excess 3.66 → 3.25 %) but on 200 files at
100 s that extra length does not turn into sets: 6 gained, 6 lost, total WA +0.17 × 10⁶. The 4 / 0
of the 50-file run was noise. **Decision stands: defaults unchanged**; small stays a `--param`
option. Compressing a few tenths of a percent further does not reach the next set (mean excess
3.25 %); a gain would need a step of ≥ 3 % in packing density, not a different step schedule.

**Tests.** `nest_tests`: 55 040 checks, 0 failed (new groups `opt_step0`, 16 checks, and
`opt_compress`, 199 checks: `splitCost` equals the overlap after `shrinkAt` on 60 random splits
and its early exit holds; explore with splitMode 1 and 2 keeps every feasible state inside the
container and collision-free, lengths decreasing, and validates). With the two step-0 calls
disabled, `opt_step0` fails 6 checks (34.8 M no-op `separate()` calls in 5 s, no layout; the
unreachable case is not detected). `python -m pytest tools/tests`: 108 passed. Every bench output
of this section passed `tools/checker.py` (0 invalid in all runs).

**Code left in the tree** (all default off, reachable only through `--param`): `splitMode`,
`splitBelow`, `splitK`, `nMaxSmall`, `adoptR`, `stepDiv`, `rCapFail`, `rJump` in `opt::Params`;
`State::splitCost`, `State::maxHalfWidth`, `shrinkSparse` and `ExploreHooks::rScale`. Binaries:
`runs/bin/p2c_base` (before), `runs/bin/p2c_proto1` (all runs except small + jump),
`runs/bin/p2c_proto2` (+ `rJump`).

## QTest1 checkpoint history and R0 scope · 19 December 2026

The following two checkpoint entries describe QTest1 at `f228456`. Their verification scope predates the merge with main at `f8c0f3a`.

## S1 publication checkpoint · 18 December 2026

The [S1 implementation and fault matrix](S1-publication.md) supersede the old fixed temporary path and direct-write fallback. Under the same mutex, the CLI serializes to an exclusively created sibling, checks the complete write, flush and close, then requests one same-directory replacement. Only a successful replacement permits updated counts or a successful strict callback. Publication errors latch exit 2, including watchdog shutdown. The tested Windows sharing denial retained the incumbent. No change to acceptance rules or search. See the platform and packaging limitations before using any new reference.

## S2 capacity checkpoint · 18 December 2026

The [S2 proof and numerical inventory](S2-bounds.md) supersede earlier hard count formulas. The original-geometry area cap now encloses the tolerated sheet upward and the aggregate demand downward. A second cap applies the planar Brunn–Minkowski inequality independently to each required occurrence at a conservative half-gap. Search uses the smaller certified ceiling. The previous estimate only selects the initial target scale. Keep search limits, inset margins and sampled offsets separate from proofs of infeasibility. Exact-fit coverage and checker equivalence remain open.

### R0 reconciliation

The merged candidate keeps main's geometry, floors, coarse search, ordinary portfolio, bounded overlap evaluation and phase-two fit handling. It retains QTest1's checked writer, area enclosures, initial target hint and [local scoring correction](S2-Q.md). Two contracts remain open.

- R1 must verify publication errors across both floor callbacks and coarse N-search. The existing floor exception handler can classify a failed callback as floor infeasibility. The earlier S1 tests do not cover this combination.
- R2 must review main's additional `noFit` veto after the S2 ceilings. The scan uses one epsilon of total span while the tolerated sheet allows one per edge. A zero after this veto is not a certified S2 impossibility result. No fit tolerance or proof changed in R0.

The [research history](../research/Fabric_Nesting_Research_History_v1.0.md) and [motif record](../research/motif.md) retain the isolated D1, D2, L0 and M1 evidence. M and O remain closed, U1 rejected, and U3, M2 and D3-B deferred. U2 remains conditional. No research treatment is enabled by this reconciliation. No corrected reference or competition qualification follows.
