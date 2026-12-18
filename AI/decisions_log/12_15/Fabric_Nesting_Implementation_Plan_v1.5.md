# IT Hackathon 2026 — Fabric Nesting Implementation Plan

**Version 1.5 · Created 15 December 2026 · Finalized 17 December 2026 · QTest1**

**Decision.** Keep the existing C++ solver as the integration base and B-Main-60 as the frozen local reference. D3-L0-C is a NO-GO. Preserve its construction tools. S1 and S2 remain open qualification requirements. No implementation, feasibility study, benchmark, holdout access, submission or Git action follows from publication of this plan.

## 1. Authority and scope

This roadmap supersedes [v1.4](../12_14/Fabric_Nesting_Implementation_Plan_v1.4.md) for current decisions and preserves [v1.3](../12_13/Fabric_Nesting_Implementation_Plan_v1.3.md) and earlier versions as history. The [research catalog](../../../research/Fabric_Nesting_Research_History_v1.0.md) owns detailed results, negative controls, evidence grades and reopening conditions. The [L0 record](../../../research/lookahead.md) owns that protocol and closeout.

- The official qualifying-round brief `02 - Đề thi IT Hackathon 2026.docx` (2 December, supplied outside Git, SHA-256 `b0e64e4a649cec2a66ef7ba09a742405beb210a18669635be782c6da443271a2`) and confirmed organizer rulings govern scoring. Escalate contradictions with checker behavior. A demo or local validator cannot settle them.
- Within those constraints, latest explicit Technical Lead decisions take precedence over older project plans, then approved contracts and [repository rules](../../../CLAUDE.md). Apply the [coding](../../skill/General-Coding-Skill-v1.0.md) and [architecture review](../../skill/General-Architecture-Reviewer-Skill-v1.0.md) protocols. The Lead owns scope, dependencies, execution, promotion, release and Git decisions. Source establishes current behavior. A proposed checkpoint requires its own authorization.
- Supplementary `Fabric_Nesting_Research_Reading_Guide_v1.0.md` (external copy, SHA-256 `f07ad23220e53d26698e71517a5ac272107489d9d1b58c3bfe6c7d55f26234c6`) supplies research questions on overlap, query cost, neighborhoods, raster and order. Its literature agenda carries no experimental verdict. [SPEC](../../../docs/SPEC.md), [ALGO](../../../docs/ALGO.md) and [references](../../../docs/REFERENCES.md) give local context.

**Source at entry.** [Repository](https://github.com/dpvinh30092005/ithackathon2026-fabric-nesting), QTest1 and locally recorded origin/QTest1 at `8081cb6b6950b04d6d4ce9c06e4231d6f5fcc5f9`, no staged changes or fetch. Committed place tree `d25dcc12ed94df4aa51a1488a17022796979febc`. The reviewed L0 implementation also includes modified `CMakeLists.txt`, `docs/AI_USAGE.md`, `filemap.md`, `solver/src/place/blf.cpp` and additions `research/lookahead.cpp`, `research/lookahead.hpp`, `research/lookahead.md`, `research/lookahead_run.py`, `solver/tests/test_lookahead.cpp`. [Preflight](../../../runs/20261215_d3-l0-c/preflight.json) binds all nine pre-documentation hashes. Three documentation hashes change in this consolidation. Recheck future worktrees independently.

**Changes since v1.4.** Replace the proposed D1-first sequence with decisions from the completed compactor, profiling, penalty and lookahead screens. Require a dependency assessment at each gate. Separate authoritative scoring, component diagnosis, production qualification and permission. Keep the frozen C++ references and independent checks. Move detailed history into the catalog. No revival of the older C# rewrite sequence or automatic progression to deeper search.

## 2. Competition and numerical contract

### Demand, objective and penalties

Read integer millimetre dimensions `L,W` from JSON. The brief specifies 6000 × 1500 mm. Use the lower-left origin, x along length, y up. A complete set has at most 30 types and 40 physical pieces. For each distinct integer `set_id`, require exactly `quantity[i]` copies of every input `piece_id`, with no extra, unknown or incomplete occurrences. Joint placement across sets and subsequent regrouping are legal if the final multiplicities match.

For sheet area F = L × W and single-set area A = Σ quantity[i] × area[i], utilization is nA/F and **WA = F − nA** in mm². Use the absolute original shoelace area divided by two for polygons and πr² for circles. Translate to a local origin for stable arithmetic and use compensated sums where needed. Minimize the sum of scored WA across inputs. Each extra set saves its own A. Aggregate set count alone can reverse the ranking. Differences strictly below 0.01 mm² are ties resolved by runtime under the organizer’s pending procedure.

Any violation, incomplete set, invalid result or runtime beyond 120 seconds scores zero sets and full sheet area. Include every failed case in totals. An empty `placements` array is valid at the same cost. Treat a missing vertex as invalid pending clarification of inconsistent wording. Preserve the best certified incumbent through search failure. Never publish a partial target.

### Geometry and serialization

- Simple positive-area CCW polygons may be concave, have 3–256 ordered vertices, collinear edges and no holes or consecutive duplicate points. Coordinates have up to six decimal places. Circles have integer radius ≥1. Support all legal shapes beyond the observed training profile.
- Any rigid rotation in [0, 2π) counterclockwise and translation is allowed. No reflection, scaling, deformation or reordering. Mirrored input types are distinct. Store a pose relative to immutable original geometry. Emit JSON `placements` with integer set ID, piece ID and numeric final `vertices` in original order or analytic circle `center`. Reconstruct each Q = T + Rot(θ)P once. The brief recommends at least nine decimals. The project requires at least twelve.
- The written double-precision checker fits a rigid copy using vertex means and complex rotation. Each residual must be ≤ ε = 10⁻⁶ mm. Evaluate bounds and gaps on the fitted geometry and true radii. The closed rectangle permits edge contact without a cutting margin. The tolerated domain is [−ε,L+ε] × [−ε,W+ε]. Every pair, including within a set, requires 1 mm Euclidean clearance, accepted at ≥ 1−ε mm. Intersections, touching pieces and containment violate it. A separated piece inside a concavity is legal.
- Distinguish the written rule from the native 1.0001 mm gap and tighter 10⁻⁹ mm rigid and boundary tests. Proxy inflation, optional safety margins, circumscribed arcs, simplification and 0.0001 mm grid rounding need separate error budgets. A heuristic boundary margin can exclude exact fits. Preserve an original-geometry zero-margin acceptance path as a qualification requirement. Never exploit ε. Reject non-finite values. Require independent serialized round-trip verification for qualification.
- Internal grids, proxies and images are permissible search aids. Judged execution must be offline and compute from the actual geometry. No recognition by path, hash, size or identity, stored answers, per-case tuning or test-specific solver dispatch. Manifest hashes are for provenance only.

### Execution and organizer questions

Treat 120 s as the maximum whole-process evaluation window pending exact timing rules. Target **≤110 s external wall** including initialization, preparation, computation, validation, writing and shutdown. The current CLI default requests 100 s. Reserve time based on measured tails. Time advantages matter only under the official tie rule. Keep external validation costs visible and separate during research.

The owner recorded local AI and reuse clearance for prior work in [AI usage](../../../docs/AI_USAGE.md). Confirm applicable organizer permission for AI-assisted implementation, reused source, dependencies, notices and packaging before affected work or release. Check [third-party terms](../../../THIRD_PARTY.md). Public availability alone grants no contest clearance. Resolve official offline checker availability and equivalence, demo import blocks over 400 placements, arbitrary-angle and clearance disagreements, timing start/end and checker inclusion, OS, CPU, RAM, cores, compiler, supported runtimes, source/binary/JSON versus app submission, offline dependency delivery and final-round inheritance requirements. The written brief requires extending the qualifying product in the final round. Further details remain pending.

## 3. Current C++ architecture

Read paths relative to [solver/src](../../../solver/src). This section describes the inspected working implementation. Sections 6–8 specify obligations that are still open.

| Owner | Active path and state |
|---|---|
| [main.cpp](../../../solver/src/main.cpp) | CLI routes validation separately. Solving publishes an empty fallback, starts a watchdog, reads the problem, builds kinds and cache, runs the portfolio, publishes construction and conditionally calls `opt::improve`. A failed search cannot establish infeasibility. |
| [io/problem.cpp](../../../solver/src/io/problem.cpp) and [io/layout.cpp](../../../solver/src/io/layout.cpp) | Parse types and quantities, retain original points, derive centered rings, areas, circles, proxies and current bound estimates. `outputVertices`, `layoutJson` and `parseLayout` bridge poses and ordered coordinates. Keep originals immutable. |
| [geom](../../../solver/src/geom) and [collide](../../../solver/src/collide) | Polygon transforms, orientations, offsets, outward simplification and poles feed spatial grids, bounding filters, pole checks, edge intersection and containment. The 0.501 mm search inflation is distinct from analytical clearance. Preserve a conservative true offset or use original checks. |
| [place/nfp.cpp](../../../solver/src/place/nfp.cpp) | Build orientation kinds and no-fit polygons. Per-problem `NfpCache` lazily publishes completed ordered kind-pair entries through atomic slots. Threads share immutable kinds and completed entries. Cache population is synchronized mutable work. Geometry, gap and precision policy must agree for reuse. |
| [place/blf.cpp](../../../solver/src/place/blf.cpp) | `itemOrder` and BLF scan inner-fit strips, subtract translated forbidden regions and verify candidates. Prefix, regions, grid, cursors, query scratch and output belong to each construction. `assignSets` regroups occurrences. The opt-in D3 object has no ordinary caller. |
| [place/portfolio.cpp](../../../solver/src/place/portfolio.cpp) | `runPortfolio` dispatches `variantConfig` and `searchN`. Sixteen default variants combine orientation policies, area/length orders, criteria and seeded changes. Workers probe complete N-set strips, retain feasible results and starts including overlength N+1. A restricted miss is heuristic. |
| [opt/state.cpp](../../../solver/src/opt/state.cpp) and [opt/gls.cpp](../../../solver/src/opt/gls.cpp) | Worker-local poses, collision grid, pair losses, weights, query buffers and random stream drive `State::eval`, sampling, coordinate refinement and weighted separation. Conflicting states may be explored internally. |
| [opt/explore.cpp](../../../solver/src/opt/explore.cpp) | `improve` advances solved N to N+1 from retained or appended starts. `explore` shrinks strips, separates, retries and disrupts. Workers share synchronized progress, best lengths, incumbents and publication decisions. Mutable geometry and RNG stay local. A successful target needs strict publication before shared advancement. |
| [validate/validate.cpp](../../../solver/src/validate/validate.cpp) and main | Phase one assigns sets and checks, may drop violating sets and recheck. `publishStrict` requires exactly the target. `Output::writeLocked` writes serialized bytes under the output lock. Ordinary publication checks placements before writing. Independent reparsing is additional evidence in research and qualification. |

Deadlines use a monotonic clock. The CLI normally caps phase one at 12 s, reserves up to 2.5 s for completion, and sets a hard watchdog shortly before the requested limit. Phase two requires a matching published construction count, available headroom under `ubGap` and enabled optimization. Check the real publication, lock and deadline paths on any future change. A watchdog cannot repair corrupted bytes.

C# under `experiments/csharp` supplies separate research solvers and an independent vector oracle. [Sparrow E0](../../../experiments/sparrow-e0/README.md) is an opt-in supervised Rust worker with Jagua inside it. D1, D2 and D3 targets remain isolated research instruments. No production dispatch, new cache, language rewrite or foreign service is implied.

## 4. Reference hierarchy

1. **Integration and regression.** Preserve [B-Main-60](../../../runs/20261214-111009_b-main-reference/REPORT.md) from QTest1 `78ad7d6e1827f34822895ee46f78891b07893461`, integrated main `434f6bc5833145448ac225f3c35411438c35858e`, solver tree `feb89d9542e7033681fe82bb4654991e7358dd93`. On 048/329/071/332, B1-R and B-Main each obtained 82 sets and 7,956,953.31 mm² with three local checks, 60 s, two workers, seed 1, GCC 16.2 Release. This establishes local parity only. Preserve the exact binary. Give corrected builds new IDs and match requested and effective budgets.
2. **Historical audit.** B0 construction and B1 full solver at `fd5ae2647698e876e6db535065989b3f5433c83e` used the pinned 30-file manifest, sample seed 20261210, dataset `74dc598ba24ae50e4b483cc6d452a932927db66c`, two workers, seed 1 and 60 s. Keep these separate from the original thousand-file study and from B1-R’s four-case replay.
3. **Independent controls.** Preserve [C1](../../../docs/benchmarks/phase2-csharp/README.md), [C1-R and C2 variants](../../../docs/benchmarks/phase3-csharp/Phase3-review.md), [C2-G](../../../docs/benchmarks/phase3e-c2-g/README.md) and the independent C# validator. C2-L is the historical C# quality control with 24 unknown external timings. Different builds and cohorts rule out a single ablation ranking. E0-A establishes synthetic integration only.
4. **Matched component controls.** Ordinary GLS shares each D1 snapshot. D2 uses progress-matched ordinary prefixes and exact replay. L0 compares against diversified P at fixed demand, with G as a diagnostic. These component scores cannot rank full solvers. Preserve all negative results.

## 5. Strategic decisions and dependencies

A failed intermediate result stays failed. It does not automatically invalidate the broader direction. Evaluate whether a dependent stage needs its new capability, whether a second mechanism addresses an observed weakness and whether a bounded test can distinguish the combined effect. Preserve useful mathematics, fixtures, state contracts and tools even when the policy closes. Close an independent inferior substitute when a stronger implementation covers its role and it offers no credible complementary or enabling value. Any combined experiment needs a concrete measurable hypothesis and separate approval.

| Direction | Confirmed disposition and rationale |
|---|---|
| C# optimizer | **SUPERSEDED** by C++ for optimization. Preserve validation, geometry, checkpoint and repair fixtures. No rewrite dependency. |
| E0-A | **COMPLETED — RESEARCH EVIDENCE**. Keep conversion, reconstruction and worker isolation. An integration pass gives no WA result. |
| E0-B and standalone Jagua | **DEFERRED**. Require a specific separation or query bottleneck, recoverable geometry and complete conversion cost. |
| [D1-A](../../../research/joint_compact.md) | **CLOSED**. Failed timing and quality. Preserve contact constraints, frozen-extent limits and starts. D1-E has no entry. D1-B is **DEFERRED** pending evidence that relaxing fixed y changes feasible movement enough to matter. |
| [D2-P0](../../../research/directional_profile.md) | **COMPLETED — RESEARCH EVIDENCE**. Retain weighted state replay and profiling. |
| D2-V1 and D2-R1 | **DEFERRED**. One material opportunity in ten probes falls short of directional coverage. Expensive evaluation makes raster relevant, with no measured acceleration guarantee. |
| [D2-P1](../../../research/penalty_screen.md) | **CLOSED**. Median avoidable terms 27.68% against 80%. Keep numerical fixtures. D2-F original-vector recovery and fused collision/penalty evaluation are distinct **DEFERRED** proposals requiring new evidence. |
| D3-P | **COMPLETED — RESEARCH EVIDENCE**. The planning review led to the bounded L0 implementation. Other directions require separate approval. |
| D3-L0-A/B | Isolated implementation and local verification complete. **PRESERVE REUSABLE COMPONENTS** including alternative enumeration, independent copies, replay, cancellation and certified comparisons. |
| [D3-L0-C](../../../research/lookahead.md) and L0-E | **CLOSED** for this standalone policy. Zero material wins, one loss, 4.00% more excess and 4.43% more sheet WA. L0-E rejected under the frozen gate. No dependent stage requires this scorer. |
| D3-M | **DEFERRED** pending a separately approved D3-M-P feasibility assessment. Flexible cross-type choices might complement existing construction independently of L0. Historical glued pairs, blocks and perturbed order are necessary negative controls. |
| D3-B | **DEFERRED**. Wider retained branching needs evidence of lost alternatives, bounded memory and equal-budget value. The one-prefix L0 result leaves this question open. |

## 6. Correctness workstreams

### S1 — Failure-safe publication

`Output::writeLocked` checks a same-directory temporary write and close. If rename fails, it opens the destination with truncation and lacks equivalent final stream checks. An old valid file can be lost and the recorded count can diverge from bytes on disk. Both publication paths and watchdog synchronization are affected.

Require a separately reviewed design for checked creation, write, flush and close, atomic replacement where supported and preservation of the incumbent on every failed replacement. Keep metadata and success callbacks consistent with actual publication under the lock. Distinguish initial write failure, invalid candidate, cancellation, replacement failure and unexpected errors. Verify competing workers, watchdog interaction, forced write/rename failures, old bytes, reported counts and cleanup. Make no durability claim without platform evidence.

### S2 — Certified upper bounds and numerical acceptance

`io/problem.cpp` computes nominal `floor(LW/A)` and caps `ubGap` by it. It uses the sheet expanded by 1 mm and a summed half-gap offset estimate from round polygon offsets and analytic circles. `searchN`, main and `improve` consume this limit. The perimeter estimate in `tools/bench.py` is diagnostic. [The saved witness](../../../runs/20261214-111009_b-main-reference/bounds-check/results.json) gives n=1 under Python and C# and rejection under native bounds. Nominal area alone can exclude a tolerated fit.

For hard pruning require a proof for accepted geometry and floating-point implementation. A candidate conservative bound uses the floor of an upward enclosure of (L+2ε)(W+2ε) divided by a positive **lower** enclosure of A. For expanded area, interiors of offsets of radius (1−ε)/2 are disjoint for accepted separated pieces and fit within the correspondingly expanded tolerated sheet. Bound that container upward and the true offset areas downward. A convex perimeter formula cannot certify arbitrary concave offsets. Outward collision proxies can overestimate area. Audit rounding, quantization, collinearity, concave channels, exact fits and large coordinate offsets. If uncertain, relax or omit hard pruning. Stall, deadlines and failed search never prove optimality.

Require separate mathematical review, bound-consumer inventory, witness replay, exact edge and gap tests and publications rechecked against original geometry. Refreeze after corrections before attributing changes to research. Neither safeguard constitutes an algorithm gain or blocks separately authorized isolated research.

## 7. Ordered roadmap and decision gates

Every row needs explicit Lead approval for its own scope before work. Sequence denotes dependencies and review order. The first two corrections and organizer inquiries can proceed independently when approved. No line is an execution order.

| Checkpoint and objective | Prerequisite, history and reusable evidence | Deliverable and decision |
|---|---|---|
| Q0 · establish qualification contract | Brief, recorded local clearance, checker disagreements, E0 packaging history | Lead confirms permissions, judge environment, timing and authoritative oracle. Record open issues. Block affected implementation or submission until resolved. |
| S1 · protect incumbent | Approved publication plan, both writer paths, prior C# failure fixtures | Separate correction and failure matrix. Require intact bytes and consistent metadata under faults. Stop on corruption or ambiguity. |
| S2 · certify pruning | Approved proof scope, bound consumers and saved witness | Separate proof, numerical tests and corrected reference identity. Fail closed on unsupported pruning. |
| Feasibility only · possible D3-M-P | Separate planning approval, catalog review of pairs, blocks, L0 and existing order diversity | A future assessment must identify a differentiated capability, evidence, bounded cost and measurable hypothesis. Stop if redundant or unsupported. No assessment is commissioned here. |
| Component implementation | Accepted feasibility case, approved file inventory, controls, resource limits and failure semantics | Isolated opt-in artifact and fixtures. Stop on duplicated ownership, changed control behavior or scope drift. No automatic D3-M or D3-B implementation. |
| Component correctness | Reviewed build and source hashes, reusable replay and independent validators | Deterministic fixtures, immutable incumbents, cancellation and differential results. Require zero unexplained errors before any benchmark request. |
| Matched component evaluation | Separate frozen manifest approval, strong diversified comparator, predeclared primary metric and loss guards | Report every arm, same-index and equal-budget results and opportunity cost. Stop at the cap. A pass earns consideration of integration only. A failure triggers §8. |
| Integration and any portfolio comparison | Separate approval, successful entry gate, corrected matched control, actual worker paths | Measure completed solver against the strongest applicable same-budget reference. Charge setup, portfolio allocation and output. Reject hindsight selection or failed quality/efficiency gates. |
| Development expansion | Successful integration review, approved pinned 30 and repetitions | Full paired report with uncertainty and losses. Stop on regressions outside frozen limits or incomplete provenance. |
| Holdout | Independent approval, locked candidate and 200 stratified disjoint cases, reserved unseen synthetic fixtures | No tuning against holdout. Require reproducible benefit and safety. Retire exposed cases from unseen claims. |
| Final qualification | Separate approval, S1/S2 resolved, official procedure, permitted offline package | Full 1,000 published inputs plus independent synthetic qualification, judge-equivalent evidence and manual sign-off. Block release on unresolved dependencies, invalidity, timeout, missing evidence or organizer mismatch. |

## 8. Acceptance, termination and record keeping

**Correctness.** Keep native checks, independent C# vector validation, Python checker, demo importer/worker and official checker verdicts distinct. Include serialized round trips, mirror/scale/reorder, malformed inputs, arbitrary 17° rotations, analytic and mixed circles, containment and pockets, exact sheet fits, gaps 0, 0.999998, 0.999999, 0.9999995, 1 and 1.0001 mm, near-boundary uncertainty, 256 vertices, 30 types, 40 pieces per set, >400 placements, high multiplicity, large offsets, impossible complete sets, rollback and cancellation. The reported 400-item demo limit is no solver cap.

**Component effectiveness.** Freeze the hypothesis, comparator, matched workload, build hashes, full configuration, sample and solver seeds, ordering, budgets, worker allocation, gates and maximum launches. Include preparation, state copies, updates, unsuccessful work and certification. Report actual throughput separately from modeled savings. A four-file paired diagnostic is the historical default proposal, never standing approval. Preserve narrower historical thresholds unchanged.

**Full-solver performance.** Use equal effective budgets on the same machine, pinned toolchain, checker versions and concurrency. Measure cold wall time, CPU, peak memory, time to first/best valid result, construction and final n, target lengths, per-case WA, losses, W/T/L, mean/P95/max wall, exits and failures. Use an explicit external 120 s limit plus engineering headroom. Preserve output bytes, hashes, logs and all seeds. Require complete comparable evidence, zero invalid or late arms, ≤110 s wall, aggregate penalized WA improvement ≥0.01 mm² and at least one attributable extra complete set for a quality claim. A separately predeclared efficiency claim requires tied quality, repeated robust time improvement and a tail guard, subject to official tie timing. More budget is a different control. Unknown timing remains unknown.

**Competition qualification.** Local gains cannot waive checker, permission, packaging, exact-fit, incumbent safety, independent evaluation or timing obligations. Record manual acceptance separately.

**After every gate**, stop and update the [catalog](../../../research/Fabric_Nesting_Research_History_v1.0.md#maintenance) before another implementation direction. Record the experimental verdict, promotion eligibility, tested configuration, broader direction, reusable assets and downstream dependencies separately. Use these categories consistently.

- **PROMOTED** requires demonstrated benefit and satisfied promotion terms for the stated scope.
- **CONTINUE AS FOUNDATION** requires an identified dependent stage and credible enabling capability.
- **RETAIN AS COMPLEMENTARY MECHANISM** requires a specific partner that could offset a measured weakness.
- **PRESERVE REUSABLE COMPONENTS** keeps named assets after policy failure.
- **COMPLETED — RESEARCH EVIDENCE** closes an investigation that answered its question.
- **DEFERRED** awaits evidence or priority. **CLOSED** ends an inferior, redundant or unjustified configuration. **SUPERSEDED** identifies its stronger accepted replacement.

For any failed gate, explicitly assess redundancy, unavailable capabilities, prerequisites, compensating mechanisms, transferable assets and what evidence would change the decision. A combined hypothesis must state how the partner could improve accuracy, reliability, search quality or final performance, identify a measurable outcome, isolate each contribution and bound cost and runs. Require fresh review and approval. Preserve the original failure. Default to at most one evidence-backed corrective follow-up per failed slice, never automatic. No tuning after failure, silent replacement of records or reopening by renaming. The present stopping point is documentation review.

## Dated status amendment · 17 December 2026

The [D3-M-P and D3-M1-A catalog amendments](../../../research/Fabric_Nesting_Research_History_v1.0.md#d3-m-p) supersede only the earlier planning status of D3-M. The feasibility review is complete. The isolated single-contact bridge passed local synthetic capability checks. Preserve it as a foundation for a prospective matched construction evaluation, subject to independent acceptance. The Lead authorized [D3-M1-B0 preparation](../../../research/motif.md#d3-m1-b0) only. Keep aggregate and per-input throughput thresholds diagnostic. No real-cohort execution, competitive verdict, M2, D3-B, L0 reopening, integration or qualification approval follows. The previous gates and decisions remain historical evidence.

## Dated status amendment · 18 December 2026

The [B1 closeout](../../../research/motif.md#d3-m1-b1) supersedes only the pending execution status. The Lead resolved winner-only retention before the single frozen wave. Close standalone M and O under their original gates. Neither earned an attributable material win over P. Aggregate excess worsened 0.102% and 0.087% respectively. Penalized WA tied for M and worsened 1.746% for O. Retain the reusable construction and verification components.

U remains an exploratory control. Its 28.995% excess reduction, four extra extracted sets and 9.580% WA reduction coexist with the 000250 strip loss and 000787 sheet loss. The [D3-U-P proposal](../../../research/motif.md#d3-u-p) recommends review of a fixed ordinary/U mix, conditional on a corrected matched control, entry evidence and separate authorization. Preserve B-Main-60, all earlier gates and the [historical verdicts](../../../research/Fabric_Nesting_Research_History_v1.0.md#d3-m1-b1). S1/S2 remain unresolved. M2 and D3-B remain deferred. No implementation, run, promotion or qualification approval.

## Dated status amendment · 18 December 2026 · S1

The Lead accepted the [D3-U-P feasibility review](../../../research/motif.md#d3-u-p). Preserve U2 as the preferred future direction with the exact existing order policy and eight ordinary/eight U slots at their original indices. U1 is rejected. U3, M2 and D3-B remain deferred. B1 remains closed with standalone M and O NO-GO.

**S1 implemented and locally verified, pending independent review.** The approved [publication correction and verification report](../../../docs/S1-publication.md) records the original truncation reproduction, exclusive staging, checked write/flush/close, replacement-only commit, failure reporting and preservation of published counts and bytes under faults and shutdown. Windows NTFS fixtures and 21 independent verdicts passed. POSIX primitive behavior received a Linux smoke check only. The existing Windows post-link DLL-copy issue remains. Preserve B-Main-60 and the original B0/B1 evidence. The S1 verification executable has a separate identity and no competitive standing. S2 remains unresolved. No corrected reference, U2 implementation, benchmark or qualification is authorized by this entry.

## Dated status amendment · 18 December 2026 · S2

The Lead accepted [S1](../../../docs/S1-publication.md) within the tested Windows NTFS publication and failure model. Native POSIX qualification, packaging and unsupported filesystem durability remain separate.

**S2 set-count correction implemented and locally verified, pending independent review.** The [capacity proof, consumer inventory and regression record](../../../docs/S2-bounds.md) supersede the use of nominal area and sampled offsets as hard ceilings. Use the tolerated sheet and lower enclosures from original geometry and disjoint half-gap expansions. Retain the legacy estimate only as an initial phase-one hint. The translated exact rectangle and six-decimal tolerance witness each change the old zero ceiling to one. Neither scoring rules nor publication, BLF ordering or GLS acceptance policies changed.

Qualification remains open for exact-fit candidate coverage and checker equivalence. The unchanged BLF and GLS margins exclude a demonstrated equality-only placement. Binary threshold and large-offset diagnostic differences require separate review. Preserve all prior reference identities. The S2 verification CLI carries no benchmark standing. No corrected reference, U2 implementation, integrated run or qualification decision follows.

## Dated status amendment · 18 December 2026 · S2-Q

The Lead accepted S2 within its mathematical and numerical assumptions. [S2-Q qualification](../../../docs/S2-Q.md) is complete locally and awaits independent architecture review. Local Python scoring now gives zero waste on the translated exact rectangle and applies the strict 0.01 mm² comparison to reported totals. Preserve both scoring identities and historical verdicts. The clearance endpoint remains sensitive to double operation order. BLF and GLS retain their insets and all proxy and publication checks remain unchanged. Prescribed contacts were tested only in fixtures.

A narrowly matched Windows NTFS development reference can be prepared separately before broader release qualification, conditional on an explicit unchanged-construction decision, pinned scoring, full penalty and timing accounting and reconciliation of retained outputs. An unexplained disagreement blocks comparison. No reference preparation, freeze, execution, production contact fallback or U2 implementation was performed. Preserve the accepted eight ordinary/eight U proposal at original indices and all prior research dispositions.
