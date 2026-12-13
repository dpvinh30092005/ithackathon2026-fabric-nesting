# Geometry-guided GLS neighborhoods: implementation and experiment record

## What differs from baseline

Baseline `434f6bc` proposes positions using global/focused random samples plus adaptive coordinate descent along x/y (optional angle). The new implementation adds **pose proposals derived from the current collision geometry**, not a larger random-sample budget. It does not change legality checks, set completeness, phase 1 or the incumbent publication validator. `compress=0` in every A/B arm.

Two mechanisms:

1. **Projection contacts** (`contactMoves=1`, current implementation): if baseline random/CD cannot improve a move, project the moving and conflicting rings onto edge normals. Propose translations separating the projected intervals, clamp to the container and evaluate against all neighbors. Select two weighted conflicts and up to eight short distinct proposals. This is sufficient pair-separation geometry before clamping, not necessary separation for concave pieces.
2. **Pole-force neighborhood** (`contactMoves=2`): differentiate the same smooth pole proxy used by the baseline; propose translations along total repulsion and the strongest conflicting-pair repulsion. Four radii per direction, then ordinary candidate scoring and CD/random fallback. Collision gating is discontinuous, so the derivative is a heuristic proposal, never a feasibility certificate. Undefined radial terms at coincident pole centers are skipped.

All are off with `contactMoves=0` (default). This constitutes a new search neighborhood relative to the inherited implementation, not a claim of global academic novelty or better packing until measured.

## Pole-force derivation

For a pole pair, d = ||c_a − c_b||, δ = r_a + r_b − d, ε = 0.01 max(diam_A,diam_B), w = 2 min(r_a,r_b).

f(δ) = δ if δ ≥ ε, otherwise ε²/(2ε−δ).

The derivative f′ is 1 or ε²/(2ε−δ)² respectively. Let α = Σ w f(δ); baseline proxy O = sqrt(α) sqrt(λ_A λ_B). The negative translation gradient of O is

F_AB = sqrt(λ_A λ_B)/(2 sqrt(α)) × Σ w f′(δ) (c_a−c_b)/d.

Multiply each pair force by its GLS penalty and sum over currently colliding pairs. Normalize aggregate and strongest-pair directions; test steps of 0.005, 0.02, 0.08 and 0.25 times moving-piece diameter. IFP clamp and full weighted `State::eval` decide whether the proposal is useful. No reflection, shape deformation, per-file lookup or network occurs in the solver.

## Development results already completed

12 development files stratified over four set-area quartiles, seeds 17/29, same MSVC binary within each ablation, 20 s solver budget, 2 threads, 2 concurrent paired tasks. All outputs independently checked in Python (numpy 2.4.6 / Shapely 2.2.0). Each comparison: 24 pairs = 48 solver executions.

| Candidate | Baseline sets | Candidate sets | Baseline total WA | Candidate total WA | Conclusion |
|---|---:|---:|---:|---:|---|
| V1 projection proposals BEFORE random/CD | 428 | 423 | 45,971,540.594 | 49,315,596.553 | Reject; 5 fewer sets |
| V2 projection fallback AFTER a failed baseline move | 422 | 420 | 49,376,015.131 | 51,146,009.719 | Reject; 2 fewer sets |

V1 and V2 are not cross-compared as if the baseline differences were algorithm effects. Development overlapped some compilation/tests and is exploratory. Same-seed multithreaded time-limited runs are not deterministic. These runs do not establish general effect sizes; they do establish no basis for promoting the projection variant.

Force development completed: baseline 422 sets / WA 49,788,304.489; force proposals 423 sets / WA 49,309,754.846. Gain 478,549.643 mm^2 (0.9612%), 2 better / 1 worse / 21 same pairs. Seed 17 gains 478,549.643; seed 29 ties. File-cluster bootstrap interval on total gain averaged over seeds: [-1,091,141.973, +1,572,612.470] mm^2, crossing zero. This is insufficient for superiority. The candidate is frozen for held-out confirmation; do not tune it from holdout results. Holdout selection was frozen in `research/contact_plan.json` before these outcomes; no tuning on the holdout. Primary endpoint is final WA; diagnostic strip progress or local proxy reductions are not substitutes for additional complete sets.

## Checks

- Baseline-off byte equality against the saved pre-neighborhood executable on set_000119 and set_000376, one thread, 120 GLS iterations, seed 17: identical layout bytes. A two-file regression check, not full equivalence proof.
- Geometric-only test separates overlapping squares with random sampling and CD disabled.
- Contact fallback in an infeasible container does not increase weighted overlap, keeps containment and pair bookkeeping.
- Force-only test produces finite/deterministic proposals and separates the test pair without random/CD.
- Independent checker-facing test accepts a legal 45° square translation and rejects a sub-1 mm gap.
- Final fresh C++ test suite including coincident-center coverage: 51,996 checks, zero failures. Log: `runs/contact_final_cpp_tests.log`.
- Final Python suite: 110 tests passed (real pytest 9.2.0, no shim), including independent validator agreement tests and new aggregation/geometry tests.

## Evidence locations

- Frozen sample/protocol: `research/contact_plan.json`, `research/contact_protocol.md`.
- Runner/analysis: `research/contact_bench.py`, `research/contact_report.py`.
- V1: `runs/contact_dev_v1/`; V2: `runs/contact_dev_v2/`; force development: `runs/contact_force_dev/`.
- Each run retains CSV, layouts, solver logs, build hash and source-diff hash. V2 and later additionally retain source file hashes and full patch. Uncommitted HEAD alone does not identify working-tree code. V1 source patch was saved before revising the implementation; runner lacked complete source manifest then.

## Promotion rule

No default change on development alone. A selected candidate needs an unchanged-binary, isolated run on the 40-file held-out sample with both seeds and the same time budget. Report gains by seed and a file-cluster confidence interval (not 80 independent files). If results do not support gain, keep off. No 20 s comparison establishes default 100 s performance, hidden-test superiority or MinGW performance.

## Completed isolated 20-second holdout confirmation

40 files disjoint from development, two seeds, 80 pairs / 160 solves. Exact same `nest_force.exe` hash as force development; no concurrent builds/tests during holdout. Both arms used `compress=0`; candidate used `contactMoves=2`, baseline 0. Every output passed the independent Python checker; no timeout.

| Metric | Baseline | Force neighborhood |
|---|---:|---:|
| Sum WA over both seeds (mm^2) | 156,098,725.265 | 155,275,829.287 |
| Sum complete sets over both seeds | 1451 | 1452 |
| Valid / runs | 80/80 | 80/80 |

WA reduction: 822,895.978 mm^2, 0.5272%. Pair wins/losses/ties: 4/3/73. Seed-17 WA gain: -576,033.221; seed-29: +1,398,929.199 mm^2. File-cluster descriptive bootstrap interval on gain averaged over seeds: [-410,470.322, +1,441,374.083] mm^2, containing zero.

**Verdict: mechanism differs, superiority not established.** Do not promote a one-set aggregate gain with contradictory seed effects into a stable improvement claim. Keep default `contactMoves=0`.

A 100-second budget-robustness check was completed on 12 files from this holdout, selected by SHA256(filename with fixed prefix), not by outcome. It uses the unchanged binary, both seeds and the same resources. Those files are no longer unseen data; do not claim another independent holdout. No algorithm tuning is permitted from this check.


## Completed 100-second budget check ? do not promote

12 hash-selected files from the prior holdout, seeds 17/29, same unchanged force binary, 48 solver executions. This was a longer-budget robustness check, not fresh unseen data. All 48 layouts passed independent Python checker; no timeout. Sum WA over both seeds: baseline 44,630,118.115, force 44,831,635.822 mm^2. Candidate is worse by 201,517.706 mm^2 (+0.4515% waste) and loses one complete set: 484 -> 483. Pair wins/losses/ties: 0/1/23. Seed 17 ties; seed 29 loses one set on set_000376.

**Final decision:** keep all new neighborhoods off by default. The algorithmic change is real and tested, but benchmark does not establish an improvement over baseline. The 20-second +0.527% observation does not survive longer-budget confirmation. No selective file-based enablement, no parameter tuning on this holdout, no superiority claim in the proposal.

Total completed timed study: V1 48 + V2 48 + force development 48 + force holdout 160 + force 100s 48 = **352 solver runs**, all independently valid, no timeouts. Core measurement budgets: 20 and 100 seconds; solver itself reserves validation/output time, so observed wall time is typically below the requested budget. Compiler is MSVC, not MinGW. Machine reports 8 logical CPUs; benchmarks use two concurrent processes with two solver threads each. These conclusions are restricted to the samples/settings measured.

Retained CSV/meta/summary/patch files are under `research/contact_evidence/`; full output layouts/logs remain under ignored `runs/`. All code changes remain uncommitted; supplied patches and source-file hashes capture build provenance more accurately than HEAD alone.
