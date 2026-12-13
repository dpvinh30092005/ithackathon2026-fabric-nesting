# Phase 3 — complete-set repair

C1 is the constructive baseline at `45563e1`. Each experimental run constructs its own validated incumbent. Repair targets exactly one additional complete set and starts a new target only after publication. The default solver mode still uses construction alone.

## Reproduce an arm

Use the archived C1 environment and pinned input archive described in the [C1 README](../phase2-csharp/README.md). Run the following from the checkout root with the checker dependencies on the Python path.

```powershell
Push-Location experiments/csharp
dotnet test tests/Nesting.Tests.csproj -c Release
Pop-Location
python -B experiments/csharp/bench/phase2.py --phase lns
python -B experiments/csharp/bench/phase2.py --phase adaptive
python -B experiments/csharp/bench/phase2.py --phase repeat
python -B experiments/csharp/bench/phase2.py --phase fidelity --diagnostic
```

All arms use seed 1, four processes, two workers per process, a 60 s solver budget and a 120 s external timeout. Construction retains its 12 s ceiling. Search stops by 57 s in this configuration, leaving time for validation, publication and exit. Reaching the certified area upper bound ends search early. Operator times and Boolean-operation times sum elapsed time across workers. They can exceed process wall time. Peak memory is the largest solver process working set reported by the OS.

| Arm | Search after construction |
|---|---|
| C1-R | Repeat the construction portfolio with different starting targets and order |
| C2-L | Cycle random, right-frontier and spatial-cluster removal at 5%, 10% and 20%. Reinsert using BLF or best fit and retain promising partial states |
| C2-A | Learn weights for destroy/repair/size combinations. Add regret-2 insertion, larger neighborhoods during stagnation and periodic restarts. After failed ordinary probes, try up to four lazy rotations at ±2.5° and ±7.5° about the piece’s minimum-box orientation |
| C2-F | During stalled greedy repairs with at most 1.5 sets of area missing, try original-vector contact translations after ordinary and refined NFP candidates are exhausted. Probe up to 12 obstacles and four existing orientations. Circle tangencies use analytic radii |
| C2-A2 | Split two workers between the fixed C2-L policy and the adaptive C2-A policy. Both publish to the same validated incumbent |

Regret-2 compares the change in rightmost extent between two distinct feasible candidates. Each insertion considers up to three feasible piece types. Missing area is a search heuristic. Only fully revalidated complete sets enter the scored output.

## Geometry and checkpoints

Stable slot IDs identify a set, piece type and occurrence within the set. Workers own their placements, quantities and spatial index. A removal or move discards all derived insertion regions and slab cursors. The next query rebuilds them from retained poses. Probes can populate derived caches without placing a piece. Workers share rotation geometry and a per-input NFP cache. Failed, cancelled NFP builds can be retried under the next phase deadline.

The construction proxy uses a 0.0001 mm integer grid, simplified polygons and a 1.003 mm search clearance. The vector-contact fallback samples a 1 mm gap on original geometry and preserves subgrid translations. The independent validator refits serialized vertices, checks sheet bounds and applies a 1 mm clearance with 0.000001 mm tolerance. Export uses 12 decimal places. Publication atomically replaces the incumbent only after the exact submitted bytes pass validation.

## Evidence

Start with the [manual commit checkpoint](CHECKPOINT.md) and [full architecture review report](Phase3-review.md). The [aggregate comparison](comparison.csv), [30-file paired results](full/paired-arms.csv) and [revalidation ledger](revalidation.csv) cover the saved layouts. The SHA-256 inventory records the original review snapshot, including the binary bundles and raw artifacts under the ignored `runs/` directory.

**C2-L external timing covers 6 of 30 cases.** The other 24 layouts were recovered without external wall time or exit records. Their timeout status is unknown. The preserved C2-L summary's `timeouts: 0` counts recorded timeouts. Some recovered rows carry the recovery code's default `timeout=False`. Use the ledger's explicit unknowns. Suite mean, p95 and maximum wall time are unavailable. Both local checkers accepted all 30 saved layouts.

The runner archives binaries, outputs, logs and per-file process measurements under `runs/`. The comparison uses both local validators, and invalid or timed-out outputs receive full-sheet WA. The four diagnostics are stratified using C1’s archived per-file differences from B0. This selection takes place in the benchmark harness. Authoritative organizer checker compatibility remains unresolved.

C2-F is screened for a complete-set WA gain over C2-A on the original four diagnostics. C2-A2 is screened on the three files where C2-A and C2-L differed and a tie. A full C2-A2 run is warranted if it beats both constituent policies on those four. A selected subset is sufficient to screen a variant, but cannot establish a 30-file ranking.
