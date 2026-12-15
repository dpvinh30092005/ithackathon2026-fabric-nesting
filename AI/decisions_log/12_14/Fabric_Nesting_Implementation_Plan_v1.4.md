# IT Hackathon 2026 — Fabric Nesting Implementation Plan

**Version:** 1.4 — 2026-12-14 (competitive strategy reassessment; proposed for Technical Lead approval)  
**Direction:** B-Main C++ reference + differentiated coordinated placement optimization + evidence-gated geometry acceleration.  
**Status:** E0-A and B-Main-60 rebaseline completed as reported. New optimization slices are proposals, not permission to modify code or execute benchmarks.  
**Repository:** https://github.com/dpvinh30092005/ithackathon2026-fabric-nesting

## 1. Purpose, authority and decision change

The objective is to achieve a better competition result than the strongest available solver, not to reproduce that solver or complete a language-specific roadmap. C++ is the working integration substrate and comparison control; C# and Sparrow remain preserved research assets. No architecture or dependency is preferred independently of quality, validity, time and development cost.

The new primary contribution is **bounded coordinated multi-piece compaction (D1)**: compute coordinated translations using the constraints between pieces instead of relying exclusively on repeated sampled single-piece moves and strip shrink. A second direction **D2** investigates directional raster line-search acceleration and selective original-vector recovery, with their contributions isolated. A third direction **D3** studies cross-type complementary motifs only if a cheap screen defeats the existing negative pair/row-block results. These are research hypotheses, not proven wins or claims of novelty in the scientific literature.

Separate three kinds of value:

- Correctness: prevent invalid outputs, false hard pruning and loss of an already valid incumbent. These are necessary safeguards, not evidence of a more effective search algorithm.
- Solution quality: additional validated complete sets, evaluated by aggregate penalized waste area (WA).
- Efficiency: improved WA under matched computation, or equivalent WA in less official runtime; diagnose where work is spent before replacing geometry engines.

**Supersession:** v1.3's sequential C# → ALNS → Sparrow → raster → hybrid roadmap is retired as the governing sequence. Preserve its file, research citations, baseline artifacts, numerical requirements, independent validation and test protocols as historical/reference evidence. C2-G remains closed; Sparrow E0-A is accepted experimentally, E0-B deferred; no mandatory rewrite, foreign integration, extra runtime or generic parameter sweep. Earlier approved bounded work remains valid within its original authorization; do not assume new scope is authorized by this revision. Technical Lead owns implementation, dependencies, benchmark expansions, Git and submission approval. Follow both General-Coding-Skill-v1.0.md and General-Architecture-Reviewer-Skill-v1.0.md. No connector or personal storage searches without explicit request.

### 1.1 Evidence and limitations

- Authoritative development requirements: supplied `02 - Đề thi IT Hackathon 2026(1).docx`, applicable presentation clarifications and latest explicit lead decisions; official checker conflicts require organizer ruling.
- Previous normative plan: `Fabric_Nesting_Implementation_Plan_v1.3.md`, particularly §§2, 3, 7 and 9. The research reading guide is supplementary only.
- Source-backed E0 proposal: supplied `Pasted text(3).txt` (2026-12-13). Latest E0-A and B-Main checkpoint reports supplied in the conversation, including Dec 14 results. Local `runs/20261214-111009_b-main-reference/{REPORT.md,records.csv,freeze.json,inventory.txt,SHA256SUMS.txt}` and `experiments/sparrow-e0/README.md` are agent-reported paths, not independently accessible artifacts in this revision.
- Reviewer inspected selected public files pinned to [78ad7d6e1827f34822895ee46f78891b07893461](https://github.com/dpvinh30092005/ithackathon2026-fabric-nesting/tree/78ad7d6e1827f34822895ee46f78891b07893461): `docs/ALGO.md`, `solver/src/place/portfolio.cpp`, `solver/src/opt/explore.cpp`, `solver/src/opt/gls.cpp`. Latest local working tree and effective defaults must be verified by the agent. No new tests/benchmarks or code edits were executed by the reviewer.
- Upstream historical research results in ALGO §14 are repository-reported, not newly reproduced. They use differing cohorts/configurations, so do not mix their scores with the four-file rebaseline.
- Reported Git: QTest1 at `78ad7d6e1827f34822895ee46f78891b07893461`; integrated main `434f6bc5833145448ac225f3c35411438c35858e`; C++ tree matches integrated main; 22 E0-A files unstaged. Reverify actual current state. Preserve unrelated changes and raw evidence. No automatic staging/committing/merging/pushing.

## 2. Requirements and scoring contract

| Item | Contract |
|---|---|
| Fabric | 6000 × 1500 mm as specified; parse `L` and `W` from JSON rather than hardcode |
| Area | 9,000,000 mm² for the specified sheet |
| Shape | Simple polygons (including concave, no holes) or analytic circles |
| Polygon input | 3–256 CCW vertices; collinear edges allowed; adjacent vertices distinct |
| Set | Up to 30 types, 40 physical pieces per complete set |
| Rotation | Any angle in [0, 2π); no reflection, scaling, vertex reordering or deformation |
| Clearance | Minimum Euclidean distance 1 mm between all pieces, regardless of set |
| Fabric boundary | Touching allowed; no 1 mm clearance required at the outer fabric edge |
| Checker epsilon | 1e-6 mm, using double precision and fitted rigid copies |
| Runtime | Finish strictly before 120 s for every input; over-time cases are penalized |
| Output | JSON object containing `placements`; complete sets only |
| Offline | No network access during judged execution; no prebuilt layouts selected by input identity |

For type `i` with quantity `q[i]` and area `A[i]`:

```text
Af = L * W
As = sum(q[i] * A[i])
WA(n) = Af - n * As
U(n) = n * As / Af
```

Use original polygon area (shoelace formula, absolute value / 2) and analytic circle area (`π * r * r`), not inflated/simplified/raster area. For numerical stability, translate polygon coordinates to a local origin before the shoelace sum; use compensated summation if necessary.

### 2.1 Ranking and correct objective

For each test, `n` is the number of distinct valid complete `set_id` values. If the solution is invalid or exceeds the time limit, the scored result is `n=0` and `WA=Af`. `{"placements":[]}` is legal, but incurs full WA and should be the last resort if no nonempty verified incumbent exists.

Across the suite, minimize:

```text
TotalWA = sum(Af[t] - valid_completed_sets[t] * As[t])
```

On invalid/timeout cases use zero completed sets. If total WA differs by less than 0.01 mm², runtime breaks the tie according to the organizer's still-pending timing procedure. Do not substitute mean sets, mean utilization, per-test rank count, or a weighted WA/runtime score for official total WA. Extra sets on larger-set-area inputs may contribute more to aggregate improvement than extra sets on smaller-set-area inputs.

For a single input, more complete sets always improve mathematical WA; the official 0.01 mm² tolerance still applies when determining a score tie. Among same-`n` intermediate layouts, compactness, accessibility of free space and candidate insertion feasibility are useful search signals, not official score improvements. Validity is an acceptance gate for the incumbent. An invalid search state may exist internally but must never become output.

### 2.2 Bounds and stopping

- Nominal area bound: `floor(Af / As)`. Use as a diagnostic; do not prune or claim optimality if numerical rounding or checker boundary tolerance could change the result.
- A conservative mathematical bound under checker boundary tolerance uses `(L+2*eps)*(W+2*eps) / As` (floored with a justified upward numerical allowance). Shape areas must not be overestimated when using this to prune. If uncertain, keep a looser bound or skip pruning.
- Optional stronger bound: expand each piece by half the accepted minimum separation `(1-eps)/2`; expanded interiors cannot overlap, and they fit within the correspondingly expanded tolerated sheet. Use only a provably conservative lower bound on expanded piece area and upper bound on expanded sheet area. Do not use the convex Steiner formula as an exact concave-offset formula. Approximate bounds without proof may guide search, not certify optimality. Specifically, the existing `tools/bench.py` perimeter-based `ub_gap` is diagnostic only; do not use it for hard pruning, infeasibility claims or early optimality exit. An approximate outward offset area is not a safe lower bound merely because it is conservative for collision search.
- Stop immediately if a certified feasible upper bound is reached. Otherwise use a measured stall policy and deadline; neither establishes mathematical optimality.

### 2.3 Checker interpretation and numerical safety

Use the host's suggested initial internal values: `gap=1.0001 mm`, optional fabric boundary margin `0.0001 mm` for heuristic candidates, `epsilon=1e-6 mm` for official-rule emulation. Keep a configurable boundary margin: it is NOT a compulsory rule and may prevent exact-fit pieces. The zero-margin exact-fit fallback must be checked with the official tolerance. Do not add a full cutting gap at fabric boundaries.

Separate three numerical policies: (1) official acceptance `distance >= 1 - 1e-6`, (2) initial heuristic target `1.0001 mm`, and (3) proxy/quantization error budget. The historical audit reports NFP grid spacing `0.0001 mm`, equal to the entire suggested extra clearance; verify the selected C++ mode rather than assuming this grid applies to every representation. Derive a conservative error bound from both shapes, offsets, rounding and rotations before relying on a proxy; otherwise vector-check candidates directly. Make gap/scale/proxy policy part of cache identity. Do not treat the suggested margin as a proof of validity. Use zero fabric margin with original geometry for exact fits; include exact-clearance contacts where appropriate, without deliberately exploiting checker epsilon. Validate contacts with original vectors or analytic circles. Preserve original ordered coordinates for rigid refitting, but perform geometric calculations in a translated local frame; avoid cancellation from large local offsets. Use stable centering and compensated area summation where necessary.

Keep immutable original vertices in their original order. Internally store each polygon as type index + rotation + translation, not accumulated vertex edits. Reconstruct final points from the original local geometry with a single rigid transform in double precision. JSON output must preserve at least nine decimal places of precision (use a tested invariant-culture fixed-nine-or-more-decimal numeric writer, or round-trip doubles with equivalent absolute precision, never strings for coordinates). Validate the serialized/reparsed output; compare against the official checker's reconstructed rigid copies, not only the search proxy. Non-finite coordinates are invalid.

Presentation screenshot 91 and the written rules contain inconsistent wording about the consequence of a missing vertex. Adopt the stricter policy: any incomplete polygon or incomplete set makes a candidate ineligible for submission. Confirm actual checker behavior during audit.

## 3. Evidence ledger and current strongest reference

### 3.1 Historical 30-file audit and C# experiments

| Candidate | Sets | Aggregate WA (mm²) | Evidence / disposition |
|---|---:|---:|---|
| B0 historical C++ construction | 543 | 62,886,351.18 | Frozen; 30/30 repository valid; mean 10.65 s |
| B1 historical C++ full | 553 | 58,262,356.66 | Frozen; 30/30 repository valid; mean 57.58 s |
| C1 / C1-R C# construction | 531 | 67,001,015.78 | Frozen; repeated construction did not improve scores |
| C2-L basic LNS | 535 | 65,517,404.66 | Best historical C# quality; 24 external timings unknown |
| C2-A adaptive LNS | 534 | 65,851,192.68 | Not promoted |
| C2-F higher fidelity | 533 | 65,736,328.84 | Not promoted; do not confuse useful fixtures with end-to-end gain |

Historical 30-file source/binary/data/config provenance is recorded in v1.3 §§3,7 and Phase3-review.md. C2 variants used different binary hashes; do not present them as a same-build ablation. Preserve original outputs and the archived `fd5ae264` C++ reference. Historical 1,000-file numbers in v1.3 remain context only. C2-G on four inputs: fresh Off 67 sets / 8,779,976.52 WA; Uniform and Ranked 65 / 9,549,893.20 each; 12 locally valid runs; 66 tests; quality gate failed. No expansion or retuning. The narrow tested failure-conditioned mechanism was not a full GeoNest implementation.

E0-A: final 97/97 C# tests, 10/10 applicable Rust tests, real separation 1→2 sets, 1,000 reconstructed original rings valid despite >1e-6 pose drift. 3,635 extra conflicts in 11,000 sampled pairs, zero sampled missed conflicts; exact sheet fit rejected. Same-configuration offline build hash reproducible, path-independent reproducibility unverified. These demonstrate integration and search limitations, not competitive Sparrow performance. Preserve it opt-in. C# validator remains a separate correctness oracle, not a second production solver requirement.

### 3.2 B-Main-60 rebaseline (reported Dec 14)

| Input | B1-R construction→final | B-Main construction→final | B1-R wall s | B-Main wall s |
|---|---:|---:|---:|---:|
| 000048 | 7→8 | 7→8 | 57.544 | 57.534 |
| 000329 | 33→35 | 33→35 | 57.546 | 57.535 |
| 000071 | 25→25 | 25→25 | 57.567 | 57.560 |
| 000332 | 14→14 | 14→14 | 57.570 | 57.536 |
| Total sets / mean seconds | 82 | 82 | 57.557 | 57.541 |

Both total WA 7,956,953.31 mm², 0/4/0 wins/ties/losses for B-Main; 8/8 successful exits and all three local validators accepted. GCC 16.2.0, C++17, -O2, historical static Release recipe, 60 s requested, two workers, seed 1. Exact source/executable hash/config in freeze.json (agent to verify, no hash invented). These are four-case single-seed results, not universal superiority. B-Main-60 is frozen; new corrected builds receive new identifiers.

B-Main spent 83.3% aggregate process time in improvement; 45.78M evaluations vs 44.37M; 65 separation attempts vs 62; 18 feasible intermediate separations each; 15 perturbation requests each; both stopped at normal deadlines, not bounds. 329's final gain at 54.178 s. 071 next-target strip 92.8 mm too long. The current evidence does **not** identify the dominant C++ inner-loop cost. C# 91% Boolean repair cost does not transfer to C++.

## 4. Existing solver boundary: do not duplicate

Inspect actual enabled behavior, not merely source declarations. The following is scoped to the reviewed pinned paths and ALGO record, not a claim of exhaustive absence across all branches. The agent must check the relevant call path and historical prototypes for each proposed new mechanism before authorizing code.

| Mechanism | Existing C++ evidence | Consequence |
|---|---|---|
| Joint set packing / greedy multi-start | `place/portfolio.cpp::searchN`, `variantConfig`, `runPortfolio`; `place/blf.cpp`; ALGO §0 | Keep NFP/BLF; no C# rebuild |
| Strip target progression | `opt/explore.cpp::explore`, `improve` | Keep n+1 target and validated incumbent |
| Weighted overlap and coordinate refinement | `opt/gls.cpp::Searcher::refine`, `searchPosition`, `separate`; `opt/state.cpp` | Do not claim generic GLS or coordinate descent as new |
| Disruption / retained infeasible state | `opt/explore.cpp::disrupt`, `failMode`, shrink paths | Group swaps and strip shrink already exist; D1 must solve linked position variables rather than rename disruption |
| Diverse starts / worker sharing / restarts | `opt/explore.cpp`, `place/portfolio.cpp`, ALGO §14 | Avoid generic restart and start-count sweeps |
| Geometry | ALGO §0: outward simplified proxies, direct polygon collision, grid, pole checks; NFP primarily construction | Profile C++ before importing Jagua or raster |
| Pair blocks, same-set tiling, append into holes | ALGO §§0,14.3,14.5; research/imp_pairs.py and imp_blocks.py reported | Do not repeat these as novel |

**Critical additional evidence from ALGO §14:** the repository already tested the 100-second budget. Its 50-case tuning study reported two sets after 57.5 s and about 0.55% WA improvement from that extra time within trajectories; broader extrapolation is uncertain. It already made 100 s the default. Pair/row blocks were worse as ordinary construction, and their portfolio gain was comparable to order perturbation. Hole insertion and generic restart experiments were inconclusive or weak. Larger start pools showed limited transfer to fresh samples. These are historical observations in the repository's own documentation, not independent measurements in this review. They materially reduce the value of repeating those experiments. A four-case 100 s run can establish a same-budget control or verify current source behavior, not constitute the main research contribution. Do not claim a four-case null result disproves all benefit of 100 s.

Source links: [ALGO §14](https://github.com/dpvinh30092005/ithackathon2026-fabric-nesting/blob/78ad7d6e1827f34822895ee46f78891b07893461/docs/ALGO.md#L617-L752), [portfolio](https://github.com/dpvinh30092005/ithackathon2026-fabric-nesting/blob/78ad7d6e1827f34822895ee46f78891b07893461/solver/src/place/portfolio.cpp), [explore](https://github.com/dpvinh30092005/ithackathon2026-fabric-nesting/blob/78ad7d6e1827f34822895ee46f78891b07893461/solver/src/opt/explore.cpp), [gls](https://github.com/dpvinh30092005/ithackathon2026-fabric-nesting/blob/78ad7d6e1827f34822895ee46f78891b07893461/solver/src/opt/gls.cpp).

## 5. Workstream S — correctness independent of optimization

Do not claim these changes increase density. They protect achieved WA and make comparison fair. If a correction changes search decisions or results, freeze a new reference and do not attribute the difference to a new research algorithm.

### S1: failure-safe publication (previous C++-C1)

Confirm current `main.cpp` publication callers and watchdog synchronization. Remove direct destination truncation after failed temporary-file rename. Stage in same directory, close/check, use tested platform-appropriate atomic replacement; preserve previous bytes and metadata on failure. Keep actual publication success separate from search feasibility. Distinguish first publication failure, replacement failure, invalid candidate and unexpected error; test bounded watchdog interaction, competing writers and forced failures. Never claim power-loss durability without implementation evidence. Exact file inventory and approval per coding skill; if previous approval applies, complete that scope. No algorithm changes in S1.

### S2: tolerance-aware stopping and validation (previous C++-C2)

Trace all `ub`, `ubGap` consumers including `portfolio.cpp::searchN`, main and improve. Reuse the saved synthetic witness in which both local scoring checkers accepted a layout excluded by the nominal bound, while native C++ rejected it. Reconcile written rule, native safety margin and checker interpretations, not by deliberately exploiting epsilon. Prove a conservative integer bound per §2.2 or use a looser one; do not hard-prune on a diagnostic offset estimate. Keep original-area accounting and analytic circles. Verify output precision and independent serialized validation. Explicitly retain exact-fit, boundary, collinear, concavity and analytic-circle cases. Planning and implementation approval remain separate. Neither issue affected the four-case scores; correction is not a claim of measurable WA gain.

## 6. Workstream D — differentiated optimization portfolio

### 6.1 D1 — Coordinated constraint-graph compaction (primary contribution)

**Hypothesis:** near a target strip length, linked pieces can be repositioned more effectively by solving a small simultaneous placement subproblem than by repeatedly sampling independent moves. The existing solver already shrinks the strip and moves/sometimes swaps pieces. The new mechanism optimizes the joint positions subject to geometric relations, not another shrink schedule or ejection heuristic.

Generalization: constrained layout, configuration-space geometry, difference constraints, linear programming, active-set optimization and mathematical-programming neighborhoods. Research foundation: [Gomes & Oliveira, 2006, hybrid simulated annealing and LP compaction/separation](https://doi.org/10.1016/j.ejor.2004.09.008); [Imamichi et al., 2009, iterated local search based on nonlinear programming](https://doi.org/10.1016/j.disopt.2009.04.002); [Matheuristics for irregular bin packing with free rotations](https://www.sciencedirect.com/science/article/pii/S0377221716307950). Adapt the subproblem, not the full metaheuristics. The first method is explicitly cited in the existing repo bibliography; a citation is not evidence of implementation. Check for an existing LP/difference-constraint compactor before building it.

**D1-A (first implementation candidate, after source-backed plan approval): fixed-angle, fixed-y joint x compaction.**

- Begin from an actual geometrically feasible next-target strip produced during the current run, not the invalid penalized state or a cached historical answer. It contains exactly (n+1)q_i items and may exceed L; original geometry, clearances and strip height must pass independent checks under the temporary strip domain.
- Choose a bounded neighborhood of pieces near the rightmost frontier and linked through tight clearance / dependency relationships. Include pieces constraining the frontier; frozen items remain obstacles. If a frozen item already extends past the intended target, the subproblem cannot fit the entire strip; choose the affected frontier group or record a lower bound on the objective.
- Freeze orientation and y coordinate in the first slice. Let x_i be the anchor position. For each potentially interacting pair, use the horizontal slice of its forbidden relative-translation region at the fixed relative y to identify disjoint intervals of forbidden relative x. Use a verified NFP representation or direct geometry construction. Respect exact clearance; conservative proxies may exclude valid states and must never be used to prove global infeasibility.
- Select a connected allowed interval containing the known valid relative position, with verified endpoints. If selected interval is [a,b] for x_j−x_i, impose a ≤ x_j−x_i ≤ b. Unbounded endpoints may omit the constraint. Frozen pieces provide fixed constants. The selected interval is a restricted topology; it does not cover every possible relocation or rotation. If a search proxy cannot certify the current feasible pose, fall back safely rather than manufacture an interval.
- Include exact horizontal containment for each rotated item, fixed external obstacles and every potentially interacting selected/selected and selected/frozen pair within the allowed movement domain. Avoid missed constraints by using a conservative swept-AABB filter or checking all relevant pairs; verify against all-pairs fixtures. Vertical feasibility is unchanged but must still be checked.
- Minimize rightmost used length T: x_i + right_extent_i ≤ T, include frozen right edges and left containment. The inequalities are difference constraints for fixed-y and fixed-angle motion. Use a bounded graph feasibility/optimization procedure or bisection on T with a difference-constraint solver (e.g. Bellman-Ford on a super-source graph). Treat numerical uncertainties conservatively. A negative cycle only rules out this chosen restricted system, not the full packing target.
- Return the entire candidate as an isolated snapshot. Check all original polygons/analytic circles and quantities before adopting it. Commit to the working strip only if feasible and strictly shorter beyond a predeclared numerical improvement threshold; publish through existing validated incumbent machinery only if the whole sheet fits and all quantities are present. No half-applied group moves.

Illustrative fixture: three 2 mm wide rectangles at x=0.6, 3.6, 6.6, fixed y and unit gaps. Their right edge is 8.6 mm. The linked constraints require x2−x1≥3, x3−x2≥3, x1≥0. The simultaneous solution (0,3,6) reaches 8.0 mm with legal gaps. This is an independently known witness for the graph solver; sequential moves could also achieve it. A real advantage must be demonstrated against equal-budget existing vector search on complex strips, not inferred from this toy.

**Why it differs:** the current `Searcher::refine` tries candidate translations and optionally angular moves for one item, scoring each against the rest. D1 solves a linked set of anchors together, can enforce a fixed contact topology without repeatedly probing conflicting positions, and may remove accumulated horizontal slack in one mathematical operation. It will fail when the topology itself must change; GLS remains the complementary mechanism for that. No claim that D1 can always move where GLS cannot.

**D1-B (optional separate approval): two-dimensional local compaction.** If D1-A yields useful strip improvements but fixed-y restrictions dominate failures, choose convex safe cells of the relative free space or certified separating halfspaces for fixed rotations. Each pair constraint can then be linear in x_i,y_i,x_j,y_j. For concave geometries, a hull-based separating constraint may exclude useful interlocks; choose certified free-space cells or convex-component constraints, not arbitrary nearest-edge inequalities. Fixed-angle circle constraints can use conservative tangent halfspaces; final analytic validation remains mandatory. Use a small LP if approved, with trust-region bounds and capped alternate cells. Do not introduce an LP/MIP library before source/dependency approval. No global exact solver, no arbitrary claims of LP feasibility for the nonconvex original problem, no continuous-angle LP masquerading as exact rotation.

**D1 integration and isolation:** proposed opt-in compaction hook when `explore()` obtains a feasible strip and measurable near-fit excess/stagnation; reuse `State` snapshots, shape representations, NFP machinery, `Control` deadline and `ExploreHooks` as appropriate. `opt/explore.cpp`, `opt/state.*`, `opt/gls.cpp` and `place/nfp.*` are inspection points, not preapproved edits. New small module e.g. `opt/joint_compact.*` plus tests; actual source inventory requires lead approval. One bounded call per selected trigger initially; cap e.g. 8–24 movable pieces, at most two directional passes, per-call time/operation limits; tune nothing after observing results. Fixed-y first; optional y-pass only if approved as distinct controlled configuration. No global all-angle NFP cache or new persistent cache without approval.

**D1 component gate (proposed, freeze in detailed plan):** deterministic constraints and rollback fixtures plus four same-start snapshots from a pinned contrast cohort (near-fit and difficult cases; obtain real in-run snapshots from baseline under approved collection). Both arms get same validated starting strip, fixed target and 1 s local budget; control uses existing bounded improvement search, treatment includes compaction with all conversion/validation costs charged. Require no invalid adoption, all known-solvable graph fixtures correct, and at least two of four snapshots strictly shorter than the matched control (e.g. ≥1 mm each), or one independently valid full-target crossing that control fails, with lower aggregate residual excess. Report actual normalized excess, group size, constraint building time, solve time, candidate validity and rejected topology cases. This is a screen, not a scoring benchmark. If component gate fails, stop D1-A; only reconsider one bounded remedy if a particular observed implementation defect or fixed-y limitation makes the test inconclusive. Do not automatically proceed to full 2D LP.

**D1 end-to-end gate:** fresh same-budget control and D1 mode on four predeclared files (048,329,071,332 if suitable, or freeze stratified manifest before executing). Eight solves, no cached layouts, no per-ID branching. Require lower penalized total WA outside 0.01 mm² tie band and at least one directly attributable additional valid set, no invalid/timeouts, full provenance. Equal WA plus faster execution is a separate efficiency hypothesis requiring matched timing repeats, not a pass of this quality gate. If no additional set, do not expand merely because strip length improved; one specific bottleneck-driven corrective slice may be proposed. Full 30-file expansion requires approval.

### 6.2 D2 — Directional raster line search and selective geometric fidelity

Separate two research questions; do not implement both as one treatment.

**D2-R (throughput/search coverage):** Umetani & Murakami [double scanline representation and rasterized coordinate descent](https://arxiv.org/abs/2104.04525v2). C++ already evaluates vector coordinate moves, so generic coordinate descent is redundant. The different mechanism is row/column interval aggregation and searching a whole direction for low-conflict/contact positions rather than numerous incremental step evaluations. Derive overlap/clearance cost along a line from scanline intervals, propose several minima or contact jumps, and recheck original-vector candidates. Distinguish the raster objective from existing pole-weighted conflict loss; don't compare unlike penalty values as if identical.

First measure actual C++ `State::eval`/collision, pole penalty, candidate generation, `Searcher::refine`, rotation setup, grid/state updates and synchronization on matched workloads. Use existing counters and lightweight approved sampling; account for profiling overhead. If directional evaluation or conflict queries are material, build a small isolated horizontal/vertical scanline prototype. Test coarse 4/1 mm and selective 0.5/0.25 mm only where necessary, with explicit memory caps. At 1 mm a full-sheet bitset is ~1.125 MB before auxiliary masks; finer resolutions scale quadratically. Support disconnected runs, mask removal under overlaps (counts or dirty rows), original gap policy, analytic circles as exact validator, no false certification by raster. Compare equivalent traces and include mask creation, updates, memory and final exact checks. If exact evaluation is cheap or candidate choice rather than throughput dominates, defer D2-R.

Proposed gate: ≥1.5× median end-to-end component throughput including preparation/amortization on matched representative traces, no missed actual conflicts accepted, report missed feasible candidate coverage (including exact contacts). A faster backend that finds worse moves is not a win. Compare candidate coverage and best original-vector accepted move at equal local budgets. Require end-to-end lower WA or robust tied-WA runtime benefit before promotion. Do not import Jagua simply because it uses a different data structure; same-query Jagua evaluation remains a conditional competitor, no FFI by default.

**D2-F (geometric accuracy/search coverage):** search-proxy loss recovery, not weakening the validator. Existing outward simplification and inflated collision geometry can exclude legal narrow configurations. C2-F underperformed C2-L and Jagua diagnostics reveal conservatism, but neither measures this issue in B-Main. First sample current C++ proxy conflicts on near-feasible strips; compare to original vector/analytic-circle truth under identical accepted gap and boundary policy. Distinguish actual conflicts, proxy-only conflicts, and unsupported exact contacts. Select only frontier/contact candidates with documented proxy disagreement or narrowly missed fits. Propose original-vector recovery or selectively finer proxy policy using existing geometry; preserve broad-phase conservative filtering, exact final acceptance, cache identities and bounded checks. Never accept collisions because a simplified representation permits them. A real possible advantage is recovering legal configurations the fast solver never explores, not reducing tolerance artificially.

Proposed gate: a synthetic exact-gap/edge/concave witness recovered through the actual search path, plus evidence of proxy-only rejected opportunities in real C++ near-target traces. If no material real proxy loss, stop. If positive, compare equal-budget standard versus selective recovery (four matched cases, eight runs) with direct attributable valid extra-set gain and lower aggregate WA. No broad high-resolution replacement or reimplementation of C2-F.

### 6.3 D3 — Cross-type complementary motifs and bounded combinatorial construction (higher-risk alternative)

This is a refinement of the lead's suggestion to use one or two pieces from different sets and box complementary groups. It is **not** same-set packing or blind 180-degree same-type pairing. The physical set identity imposes quantities, not grouping; each group may use types from multiple product sets. Existing ALGO §14.3 explicitly reports negative pair/row block experiments and comparable gain from simple order perturbation. Therefore a composite-type production implementation is not justified unless a very cheap screen demonstrates a structural improvement beyond that prior work.

Generalization: repeated pattern/lattice packing, geometric clustering, cutting-stock pattern selection and small combinatorial search. References: [Elkeran 2013, pairwise clustering](https://www.sciencedirect.com/science/article/pii/S0377221713005080); [Bennell & Song 2010, beam search for irregular packing](https://researchportal.port.ac.uk/en/publications/a-beam-search-implementation-for-the-irregular-shape-packing-prob/); [PackingSolver periodic packing documentation and existing implementation](https://fontanf.github.io/packingsolver/internals/irregular/tree_search_periodic_packing.html) ([source](https://github.com/fontanf/packingsolver)). The latter describes repeated units and selected cross-type wrappers, giving a reusable design lead. Check actual pinned code/license/competition permissions before reuse. Documentation is not proof of performance here.

**D3-A cheap screen:** use a limited per-input subset of shape pairs selected by geometry (concavity/pocket compatibility, edge alignment, length/width complementarity) rather than all pairs and rotations. Generate at most a small bounded number of actual non-overlapping motifs from contact configurations. Initial motif size 2; a third type or repeated lattice only after positive evidence. Store component type counts and exact rigid transforms. Evaluate aggregate strip excess after actual placement and ordinary completion, not AABB fill rate alone. Bounding boxes may be convenient ranking proxies, never collision or acceptance truth. Compare against equal-budget joint BLF and existing randomized ordering variants, on the same target and inputs. Use a small construction-only harness or existing prototype infrastructure after approval; no new composite collision engine or solver dependency in this first screen.

**D3-B conditional flexible seeds:** use motifs as reusable starting arrangements, not irrevocable rigid production shapes. For target n, allocate counts with sum_j a_ij z_j + r_i = n q_i, z_j and r_i nonnegative integers. Reserve rare/difficult types; include singleton fallback. Geometry-derived candidates per run only, not dataset identity. Expand motifs into independent physical pieces before existing GLS/compaction so remaining gaps can be filled and the group can break apart. Existing validators enforce all pieces. An integer allocation equation is not a packing feasibility proof. No full-set boxing, no enforced adjacency, no global CP-SAT dependency without approval.

Proposed gate: at least two of four matched fixed-target construction comparisons yield a materially shorter original-vector-valid strip (or one additional complete set) and improved aggregate residual excess versus matched existing diversification, with total setup cost included. If blocks worsen other layouts or offer no benefit beyond random ordering, close D3. If the lightweight screen cannot be built without extensive composite geometry, defer rather than spend the whole development budget. A positive screen earns only an end-to-end ablation at equal total runtime.

### 6.4 Direction selection matrix

| Rank | Candidate | Distinct contribution | Main risk | Disposition |
|---|---|---|---|---|
| 1 | D1 coordinated constraints | Joint translations via restricted mathematical feasibility | Fixed topology; constraint construction cost | Primary research; planning next |
| 2 | D2-F selective vector recovery | Reclaim valid poses lost by conservative search proxies | Real C++ loss may be rare | Cheap diagnostic, conditional implementation |
| 3 | D2-R raster directional search | Evaluate line minima/jumps with compressed geometry | Discretization and overhead | Profile and component gate |
| 4 | D3 flexible cross-type motifs | Exploit repeated demand and complementarity before search | Prior blocks negative | Bounded screen only |
| 5 | Sparrow / Jagua full integration | Alternative backend and sampling | Existing overlap and proxy conservatism | Deferred; reuse E0-A evidence |

D1 and D2 can coexist if independent tests justify it. D3 may feed D1/GLS only after its separate ablation. No automatic hybrid. Research rank is a recommendation based on current evidence and development cost, not a predicted performance ranking. If a targeted audit finds D1 already implemented or unsuitable, choose D2-F or D2-R by measured bottleneck rather than porting D1 under a new name.

## 7. Execution roadmap and approval gates

| Checkpoint | Deliverable | Gate / next action |
|---|---|---|
| S1 | Safe publication | Targeted correctness regression, separate commit |
| S2 | Certified stopping and tolerance policy | Source/mathematical review, regression, freeze corrected working control |
| P0 | Minimal B-Main profiling and D1 source-backed plan | Identify active inner costs and check duplication; no solver edit in planning |
| D1-A | Joint x graph prototype | Component screen; stop on fail |
| D1-E | Matched end-to-end comparison | WA gate; stop on fail or request independent expansion |
| D1-B | Optional two-dimensional constraints | Only if fixed-y limitation is specifically demonstrated and remedy justified |
| D2-F/R | One approved precision or throughput slice | Separate matched component/end-to-end gates; do not bundle |
| D3 | Complementary-motif screen | Only if implementation cost is low and prior failures addressed |
| H | Portfolio selection | Beat strongest same-budget component with actual executed portfolio, never per-file oracle |
| Q | 30-file, then disjoint holdout and final evaluation | Separate lead approval, official checker and permissions |

Scheduling: S1/S2 are necessary promotion safeguards, not prerequisites to read-only D1 planning or isolated controlled research that cannot publish a competition submission. Continue an already authorized correction within scope; do not launch new tasks automatically. After S1/S2, use corrected reference with distinct ID, preserve original B-Main binary. The current 100 s option is a control at equal budget when relevant; avoid a separate repeat of historical budget-extension research unless current configuration/provenance requires it. First D1 screen uses tight local time caps and no full-solver sweep. Whole-process deadline remains 120 s; engineering maximum ≤110 s, use measured reserves. Compare new and control at same 60 s or same 100 s; do not credit new algorithm for more time. Neither 100 nor 110 s is compulsory. Reuse existing 100 s measurements only if truly matched and complete.

## 8. Testing, benchmarks and acceptance

### 8.1 Required validation regression suite

| Case | Expected |
|---|---|
| Empty placements | Valid, n=0, full WA |
| One/multiple complete sets; shuffled output order | Valid if geometry and counts match |
| Missing/extra piece, unknown type, partial set, missing vertex | Reject conservatively |
| Mirror, scaling, changed vertex order, NaN/Infinity | Reject unless coordinates genuinely satisfy an allowed rigid transform; non-finite always reject |
| Arbitrary rotation, large local offset, near-collinear polygon | Valid when rigid transform and geometry match |
| Distances 0, 0.999998, 0.999999, 0.9999995, 1.0, 1.0001 mm | Reject 0 and 0.999998; mathematically accept the remaining values under the written epsilon, subject to numerical representation at the exact threshold; avoid borderline generation in production |
| Containment and crossing polygons, concave pocket placement | Reject actual intersections/containment, allow genuinely separated pocket |
| Circle-circle, circle-polygon, tangency and thin gap | Analytic checks agree with checker |
| Exact fabric edge, just outside tolerance, circle near boundary | Honor no edge gap and checker tolerance |
| All pieces fit alone but no complete set fits | Valid fallback; prove optimal only with a valid bound |
| 256 vertices, 30 types, 40 pieces/set, >400 total placements | No artificial solver cap; benchmark time/memory; website limit pending |
| Tiny shapes with many repeated copies; large output; cancelled search | Deadline-safe validated output |
| Mixed-set interleaving and regrouping | Correct quantities in each exported set |
| JSON roundtrip and rigid refit | No precision-induced invalidity |
| Rectangle exactly L × W, circle exactly touching opposite sheet edges | Exact-fit branch retains feasible boundary contacts; rectangle witness n=1, WA=0 |
| 70 mm² triangle translated near 10^9 local coordinates | Stable area equals 70 mm²; report checker mismatch separately |
| 17° rigid triangle, >400 placements, reported `set_000048` gap case | Reproduce and classify public demo discrepancies; no solver cap or angle restriction under written rules |
| Forced rename/write failure, cancellation during validation | Previous validated checkpoint remains intact; no destination truncation |

Use deterministic geometric unit tests, randomized property checks (translation/rotation invariance within tolerance), checker differential tests and adversarial synthetic examples. Test degenerate edge contacts and overlapping masks under removal. Do not use approximate output as an acceptance oracle. The agent observed a 400-placement public-demo importer cap, not an established contest limit; do not impose it internally. Add separate analytic-circle-only and mixed circle/polygon fixtures, since the audited training corpus contained no circles.

### 8.2 Dataset and execution discipline

- Development: the exact pinned 30-file audit manifest, rather than a new sample when comparing with B0/B1; include known difficult reference cases only as regression inputs, not special-case solver branches.
- Evaluation: 200 stratified cases disjoint from development; reserve unseen synthetic fixtures separately. Use validation/evaluation splits for tuning to limit overfitting.
- Final: all 1,000 published training inputs plus an independently generated synthetic holdout; hidden official cases remain unknown. The brief describes 6–16 types, 8–40 pieces/set and 52–75 vertices; the agent instead counted 6–16 types, 9–40 pieces/set, 4–96 vertices/polygon and zero circles on dataset commit `74dc598ba24ae50e4b483cc6d452a932927db66c`. Use the observed pinned dataset profile for benchmark stratification, the written full constraints for solver support; independently reproduce counts if the dataset changes. Include mixed circles, unusual angles, deep concavities, exact-fit shapes, impossible sets and unfamiliar dimensions within applicable rules.
- Pin source commit, build flags, dependencies, OS/hardware, fixed core/thread allocation, dataset hashes for benchmark provenance ONLY, seeds and time budget. Same machine and same checker versions for all solver candidates; record independent, repository, demo and official results separately. Official checker currently unresolved. Pass `--timeout 120` explicitly to the existing runner (reported default 130); verify external process termination and scored penalties. The four-case B-Main-60 audit is completed; do not repeat it without a provenance or changed-source reason. Compare new candidates at equal effective budgets, including the actual 100-second configuration when relevant. Measure cold end-to-end process time separately from microbenchmarks; run representative stochastic repeats. Use identical per-test runtime limits and record all failed attempts, not just best seeds. No network during solver run.


### 8.3 Promotion and stopping rules (supersedes older phase gates)

Predeclare control, binary hash, mode, seed, exact cohort, worker allocation, time cap, all metrics, acceptance threshold and max runs. Default diagnostic: 4 matched files, 2 arms, 8 solves; component snapshots measured separately. Use current corrected reference rather than historical weaker C# candidate. For stochastic cases record all attempts; when expanding, independent seeds and disjoint cohort are essential. Preserve raw outputs and trace hashes, validated publication timestamps, initial and final n, target strip length, time-to-gain, actual exit/timeouts, independent checkers, aggregate penalized WA and all per-file losses. Report unknown as unknown. Prior raw recovery timeout=False is not evidence of execution success. Never backfill missing historical timings. No per-case algorithm selection based on IDs or hindsight. All solver-side features derived from input geometry and runtime observations. No hidden seed inference or precomputed answers.

Quality gate: primary aggregate penalized WA improvement ≥0.01 mm² over matched control plus at least one attributable validated extra set for the quality experiments; no separate aggregate set-count dominance requirement (different set areas). Zero invalid/timeouts, complete execution and provenance, max wall ≤110 s. Equal quality and robust runtime improvement is an independent efficiency gate; predeclare repetitions and threshold (e.g. ≥10% median paired reduction with no material tail regression, then official tie timing review), not a retrospective escape hatch. Compare 100 s vs 60 s as budget tradeoff, not algorithm gain. For all 30-file expansions report relative WA, wins/ties/losses, mean/P95/max wall, memory and validity; request separate 200-case disjoint and final 1,000 + synthetic approval. Do not compare 4-file, 30-file and 1,000-file totals as same cohort.

Stop after the predeclared screen regardless of outcome. A failure is not proof a research family is impossible, but no further implementation is justified without a specific observed limiting mechanism, a concrete remedy, a bounded experiment and explicit approval. No open-ended tuning. One corrective follow-up at most per failed slice by default, and only if measurement identifies a plausible fix; otherwise redirect. Negative results remain archived, experimental modes opt-in; remove obsolete duplicate production code only with explicit approval and regression evidence. Do not erase baselines.

### 8.4 Evidence and promotion record

Four distinct oracles: independent original-vector validator; Python repository checker; public demo importer/worker; authoritative judge checker (unresolved). Native C++ validator is an additional oracle, not a substitute. Preserve arbitrary rotation demo issue, >400 importer block, reported 000048 clearance disagreement, large-offset area and exact sheet fit fixtures from v1.3 §3.3. Importer blocks are not geometric invalidity; no inferred judge WA. Resolve actual submission format, timing and official rules before promotion. A local improvement can earn experimental continuation without official qualification; it cannot earn judge-facing readiness without authoritative acceptance and permitted packaging. Maintain separate status for plan approved, implementation complete, local tests, integration, promotion and manual Git approval.

## 9. Next agent assignment — planning only (copy after lead approval)

> Continue the C++ correctness slice only if already authorized. For the new roadmap, perform a targeted source-backed **D1-A planning** task, not an implementation task. Use plan v1.4 and existing coding/reviewer skills, the official specification and pinned B-Main/E0 reports. Reverify actual HEAD/index/worktree and effective C++ configuration; preserve all experiments and unrelated work. Inspect `opt/explore`, `opt/gls`, `opt/state`, `place/nfp` and relevant prototypes in `research/` specifically for existing groupwise constraints, compaction and exact horizontal free-space slices. Reuse the current source audit; do not restart broad literature search, replay the eight-run benchmark or search connected apps. Identify whether D1 is truly differentiated, exact available geometry/pose/rollback APIs, representation precision, how to capture four real fixed-target feasible strips, minimal graph solver design, pairwise constraints including frozen items, complexity and cancellation, exact add/modify/delete/retain inventory, fixtures and matched component and end-to-end gates as §6.1. Provide minimal approved profiling design for the relevant C++ inner loop, and identify whether D2-F/R is a better alternative if D1 overlaps or is too expensive. Preserve existing defaults, NFP/GLS and validation. Report proposed thresholds and actual files/symbols; no dependency installation, new solver code, quality solves, Git mutation, plan edit or research expansion. Stop with `AWAITING USER PLAN APPROVAL`. Do not run the 100 s diagnostic merely to fill the old roadmap. If prior correctness work is ongoing, finish its already authorized tests and report separately.

## 10. Pending organizer clarification / go-no-go

The presentation Q&A (screenshot 97) contains questions, not confirmed permission. Project owner must confirm permission for AI-assisted implementation and any reused source/third-party libraries before authorizing implementation. Source availability does not imply contest reuse permission. The original brief allows geometry libraries and internal representations generally; specific AI/tool/framework rules remain open. Determine licenses and attribution obligations independently.

Also confirm: CLI vs required website/app, final-round reuse restrictions, judge OS/CPU/RAM/core count, language/.NET runtime support, compiler/dependency packaging, source vs JSON submission, exact timing start/end and whether checker time is included, official offline checker availability, and the reported >400-piece website issue. Until clarified, do not assume extra cores or network; treat 120 s as whole-process maximum and keep solver independent of the website. Hardware/UX uncertainties need not block authorized local experiments, but unresolved AI/source/dependency permissions block implementation; unresolved authoritative checker, judge packaging, timing or submission requirements block judge-facing promotion. The agent reports no project-wide license: obtain owner permission for reuse and verify third-party licenses; do not infer permission from public visibility. If AI assistance is disallowed, stop agent implementation and follow the organizer's rules.


## 11. Research map and retained leads

| Research / source | Role in this revision |
|---|---|
| [Gomes & Oliveira (2006), LP compaction and separation](https://doi.org/10.1016/j.ejor.2004.09.008) | D1 joint translation constraints; not full SA port |
| [Imamichi, Yagiura & Nagamochi (2009), nonlinear separation](https://doi.org/10.1016/j.disopt.2009.04.002) | Alternative coordinated optimization if restricted graph insufficient |
| [Matheuristics for irregular bin packing with free rotations](https://www.sciencedirect.com/science/article/pii/S0377221716307950) | Restricted subproblem design, not whole-instance exact solve |
| [Umetani & Murakami (2022), double scanlines](https://arxiv.org/abs/2104.04525v2) | D2-R line search mechanism |
| [Bennell & Oliveira, geometry tutorial](https://doi.org/10.1016/j.ejor.2006.11.038) | NFP/free space, accuracy and representation choices |
| [Shewchuk, robust predicates](https://www.cs.cmu.edu/~quake/robust.html) | Numerical robustness background; not a distance oracle |
| [Elkeran (2013), pairwise clustering](https://www.sciencedirect.com/science/article/pii/S0377221713005080) | D3; prior negative repo evidence takes precedence |
| [Bennell & Song (2010), beam search](https://researchportal.port.ac.uk/en/publications/a-beam-search-implementation-for-the-irregular-shape-packing-prob/) | Bounded alternative construction/selection |
| [PackingSolver periodic packing](https://fontanf.github.io/packingsolver/internals/irregular/tree_search_periodic_packing.html), [source](https://github.com/fontanf/packingsolver) | Existing block/periodic approach; inspect only if D3 merits it |
| [Sparrow](https://arxiv.org/abs/2509.13329), [Jagua](https://arxiv.org/abs/2508.08341) | E0-A preserved; standalone evaluation deferred |
| [GeoNest](https://arxiv.org/abs/2609.38863), [irregular LNS](https://doi.org/10.1016/j.ejor.2026.06.039) | Historical leads; C2-G closed, generic tuning deferred |

Literature links are research mechanisms, not proof that these variants outperform B-Main. The newly proposed experiments and thresholds require explicit approval. The reviewed source and the latest agent report supply the evidence for this plan; exact local implementation/benchmarks and permission state remain unverified. No repository or Git changes were performed in creating this revision. v1.3 remains unchanged.
