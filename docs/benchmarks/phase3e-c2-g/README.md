# Phase 3E · C2-G diagnostic · 13 December 2026

**Stop this direction at the four-case screen.** Fresh basic LNS delivered 67 sets. Uniform and Ranked each delivered 65, with **769,916.69 mm² more waste**. Off alone added a set on 71 and 332. All four Uniform and Ranked output pairs have identical SHA-256 hashes. Neither generation alone nor ranking earned expansion. Retain basic LNS for research and construction as the default.

## Decision against the [approved screen](../phase3-csharp/Phase3-review.md)

| Gate | Outcome |
|---|---|
| Release regression, paired provenance, no unknown status | Pass. 66/66 tests and 12/12 measured fresh solves on one assembly. |
| Zero invalids and timeouts, external limit 120 s, engineering maximum 110 s | Pass. Both validators accepted all outputs. All exits 0, no timeouts. Maximum 57.522 s. |
| At least one actual replacement | Pass. Uniform 59, Ranked 53. |
| Complete-set gain and lower aggregate WA than matched Off | Fail for both. Each lost two sets overall. Neither added a set even against its own construction result. |
| Ranked WA no higher than Uniform | Equality meets this one condition. Zero wins and four ties give no evidence of ranking superiority. |
| Overall | **Fail quality gate.** No 30-case expansion, tuning, timing recovery, new cases, or additional solver runs. Await architecture review and explicit approval. |

[Gate JSON](screen.json) · [comparison](comparison.csv) · [signed pairwise results](pairwise.csv) · [per-file deltas](deltas.csv) · [matched scores](contrast/paired-arms.csv) · [process and search profile](profile.csv) · [operator schedule](operators.csv) · [layout and log hashes](ledger.csv) · [file inventory](SHA256SUMS.txt)

## All 12 fresh solves

Times in seconds. First gain is the first published set above construction. A dash means no such event. Last is the last accepted checkpoint including construction compactness ties. Peak is the process working set in MiB reported just before exit. Both columns Py and C# are independent local validation outcomes. Times include solver startup through process exit and exclude the subsequent external checks.

| Input | Arm | Start → final | WA mm² | ΔWA vs Off | Process | First gain | Last | Peak | Exit | Timeout | Py | C# |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|---|
| set_000787.json | Off | 15 → 15 | 2,458,070.07 | 0 | 57.394 | — | 4.241 | 89.61 | 0 | No | Pass | Pass |
| set_000787.json | Uniform | 15 → 15 | 2,458,070.07 | 0 | 57.408 | — | 3.860 | 82.46 | 0 | No | Pass | Pass |
| set_000787.json | Ranked | 15 → 15 | 2,458,070.07 | 0 | 57.522 | — | 3.943 | 83.11 | 0 | No | Pass | Pass |
| set_000401.json | Off | 13 → 13 | 2,024,789.17 | 0 | 57.391 | — | 4.522 | 88.99 | 0 | No | Pass | Pass |
| set_000401.json | Uniform | 13 → 13 | 2,024,789.17 | 0 | 57.465 | — | 3.998 | 90.14 | 0 | No | Pass | Pass |
| set_000401.json | Ranked | 13 → 13 | 2,024,789.17 | 0 | 57.518 | — | 4.560 | 85.72 | 0 | No | Pass | Pass |
| set_000071.json | Off | 24 → 25 | 2,354,433.86 | 0 | 57.387 | 42.186 | 42.186 | 81.84 | 0 | No | Pass | Pass |
| set_000071.json | Uniform | 24 → 24 | 2,620,256.51 | +265,822.65 | 57.407 | — | 3.860 | 82.95 | 0 | No | Pass | Pass |
| set_000071.json | Ranked | 24 → 24 | 2,620,256.51 | +265,822.65 | 57.310 | — | 4.031 | 81.98 | 0 | No | Pass | Pass |
| set_000332.json | Off | 13 → 14 | 1,942,683.42 | 0 | 57.386 | 42.749 | 42.749 | 87.46 | 0 | No | Pass | Pass |
| set_000332.json | Uniform | 13 → 13 | 2,446,777.46 | +504,094.04 | 57.408 | — | 4.388 | 86.43 | 0 | No | Pass | Pass |
| set_000332.json | Ranked | 13 → 13 | 2,446,777.46 | +504,094.04 | 57.516 | — | 4.758 | 87.50 | 0 | No | Pass | Pass |

| Arm | Sets | Σ WA mm² | Mean WA mm² | Utilization | W/T/L vs Off | Mean / p95 / max s | Peak MiB |
|---|---:|---:|---:|---:|---|---|---:|
| [Fresh Off](contrast/Off/paired.csv) | 67 | 8,779,976.52 | 2,194,994.13 | 75.61% | — | 57.390 / 57.394 / 57.394 | 89.61 |
| [Uniform](contrast/Uniform/paired.csv) | 65 | 9,549,893.20 | 2,387,473.30 | 73.47% | 0/2/2 | 57.422 / 57.456 / 57.465 | 90.14 |
| [Ranked](contrast/Ranked/paired.csv) | 65 | 9,549,893.20 | 2,387,473.30 | 73.47% | 0/2/2 | 57.467 / 57.521 / 57.522 | 87.50 |

Deltas use unrounded WA. Lower wins, absolute differences below 0.01 mm² tie. Ranked versus Uniform is 0/4/0, Δn 0, ΔWA 0. Off's gains came from scheduled cluster + best fit at 5% on 71 and 20% on 332. Both new arms changed that family of moves. The data cannot identify which earlier move caused a later failure.

## Selection, geometry and repair

Totals over four inputs per arm. Worker seconds accumulate across two workers per solve. Timers overlap. The first blocker call includes the lazy index build. Generation includes all blocker calls. Replacement repair measures the greedy repair after removal, including interrupted work. Boolean counts measure BLF feasible-region Difference calls, each with rectangular clipping, excluding NFP internals. The existing constructor exposes clip time but no call count in its metrics.

| Metric | Off | Uniform | Ranked |
|---|---:|---:|---:|
| Repair attempts / complete / published | 318 / 2 / 2 | 374 / 0 / 0 | 345 / 0 / 0 |
| New best partial deficits | 34 | 26 | 32 |
| Failed type probes | 739 | 833 | 757 |
| Successful greedy inserts / fit rate | — | 14,056 / 94.41% | 12,489 / 94.29% |
| Repairs reporting first failure / eligible pre-destroy steps | — | 367 / 366 | 341 / 337 |
| Replacement attempts / applied / empty fallbacks | — | 59 / 59 / 0 | 53 / 53 / 0 |
| Generated poses / queries / blocker-free | — | 944 / 944 / 1 | 848 / 848 / 0 |
| Distinct eligible actions summed across attempts | — | 892 | 797 |
| Victims total / mean per replacement | — | 290 / 4.92 | 155 / 2.92 |
| Removed area total / mean mm² | — | 5,284,687.63 / 89,570.98 | 1,942,549.70 / 36,651.88 |
| Generation / blocker / first query incl. rebuild, worker s | — | 0.259221 / 0.202245 / 0.079132 | 0.232147 / 0.164801 / 0.060044 |
| Selection / replacement repair, worker s | — | 0.003336 / 36.419 | 0.010149 / 30.361 |
| Replacement complete / direct / inherited published | — | 0 / 0 / 0 | 0 / 0 / 0 |
| Direct / inherited / other partial improvements | — | 2 / 1 / 23 | 11 / 4 / 17 |
| Preprocess / construction placement, elapsed s summed | 0.811 / 28.364 | 0.683 / 25.627 | 0.884 / 27.959 |
| Constructor clipping, worker s | 33.565 | 30.332 | 33.346 |
| Repair Boolean calls / worker s | 806,062 / 351.405 | 838,447 / 360.295 | 789,209 / 353.864 |
| Summed operator worker s / clip share | 387.082 / 90.78% | 394.717 / 91.28% | 388.135 / 91.17% |
| Repair BLF candidates / counted collision checks | 38,984 / 186,893 | 35,647 / 189,089 | 33,040 / 170,256 |
| Repair NFP builds / requests | 7,413 / 20,177,735 | 7,125 / 21,446,573 | 7,014 / 20,391,981 |

Eligibility counts repeated use of a retained failure on nonfresh steps. Only scheduled cluster + best-fit steps attempt a replacement. The fit denominator is successful greedy inserts plus failed type probes. One Uniform proposal was free (0.106%), zero Ranked proposals were free. Empty victim lists are skipped. Direct means the improving step used the replacement. Inherited means a later ordinary step descended from a retained replacement within that target. These are ancestry observations, with no causal claim. The operator CSV groups by scheduled arm including replacements. See profile.csv for actual replacement statistics. Dashes indicate absent events or instrumentation disabled for Off.

Ranked removed less area per action and produced more directly attributed partial improvements than Uniform. Neither closed the missing quantities. Clipping still consumed about 91% of summed operator time. Different trajectories and attempt counts prevent a paired cost inference for individual moves. No whole-process speedup is established.

## Scope and regression review

The user approved [Phase3-review §5](../phase3-csharp/Phase3-review.md) under implementation plan v1.3 and General Coding Skill v1.0. The [GeoNest reference](https://arxiv.org/html/2609.38863v1) informed the experiment. No imported solver code, learning, new dependencies or new search loop.

- Changed `experiments/csharp/src/Alns.cs` and `Program.cs`. Added `FailureDestroy.cs`, `Candidate.cs`, `FailureMode.cs`, `FailureStats.cs`, `RetainedState.cs` and `tests/FailureDestroyTests.cs`. Each new named type has a separate file. Existing private nested Worker and legacy grouped geometry files remain unchanged. No legacy extraction.
- Changed `bench/phase2.py` and `bench/phase3_report.py`, `docs/AI_USAGE.md` and `filemap.md`. Added this evidence directory and three raw runs. No changes to AI/, C++, C1, historical runs or exports, recovery.py, projects, vendor code, or existing tests.
- Program dispatches two opt-in modes. Alns retains current and best state, first failed greedy slot and replacement ancestry together. New targets reset evidence. Rejection keeps the parent and rollback restores the matching snapshot. Only a still-missing slot on the current clone can condition a replacement.
- FailureDestroy resamples up to 16 Eject-style edge anchors using the existing bank. A failed slot supplies the type. The original failed pose is unknown. Sheet containment precedes SearchState.Blockers on the actual clone. Original-vector tests and the existing spatial index supply stable IDs. Sorted unique victim lists exclude empty and oversized actions. No feasible-region construction in proposal generation.
- The streams use the base seed, worker and step. Uniform draws separately over distinct lists. Ranked minimizes removed area, count, then numeric IDs. With no eligible action the original cluster draw runs. Remove each victim once, then run unchanged best-fit probes and Insert. No forced pose. Only zero deficit can reach the locked, validated byte publication path.

| Risk and call path | Regression evidence | Outcome |
|---|---|---|
| High · Program → Construction → RepairSpace | GeometryTests, ConstructionTests, ModeIsolationAndValidatedGain, 12 real CLI solves | Exact fit, arbitrary rotation, uncapped packing, cancellation, isolated modes and common budgets passed. Default and repeat dispatch reviewed in source. |
| High · Alns.Run → ChooseDestroy → Repair | FailureDestroyTests and SearchTests | 72-step fixed destroy/acceptance comparison, 36-step real Off trace and 36-step Ranked trace passed. First failure, stale evidence, reset, rejection and RNG parity covered. |
| High · Generate → Blockers → BLF → index → TooClose | FailureDestroyTests, ValidationTests | 1,024 sampled dense circle queries matched analytic exhaustive IDs, precision and recall 100% on that fixture. Mixed concave queries matched exhaustive vector pairs. Stable IDs, legal boundary, 1 mm and 0.999 mm, proxy exclusion and no proposal Boolean calls passed. |
| High · Select → clone → remove → insert | FailureDestroyTests, SearchTests | Seeded proposal replay, independent selection, area/count/ID ties, duplicates, cap, two blockers, fallback, multi-quantity accounting and cancellation passed. |
| High · Output.TryPublish → Validator → Replace | ValidationTests, SearchTests, FailureDestroyTests | Partial, invalid, expired and competing publications preserved valid snapshots. Both local checks and WA agreement within 0.01 on all 12 files. |
| Medium · Runner → reporting | Python fixtures and raw ledger reconciliation | Missing times, exits, flags and checks blocked promotion. 110 s passed, 110.001 s blocked, invalids/timeouts got full area. Uniform-only, tied and strictly better Ranked fixtures distinguished. |

Release command from `experiments/csharp` was `dotnet test tests/Nesting.Tests.csproj -c Release --no-restore`. VSTest 17.11.2 x64 reported one assembly, 66 discovered and passed, 0 failed, 0 skipped, 642 ms reported test duration. The initial focused sandbox run aborted during test-host connection before executing tests. The retry outside the sandbox passed 17 focused tests. Two worker traces were added before the successful full suite. [Full test output](release-tests.txt).

## Provenance and limits

Start on QTest1, clean index and worktree including untracked files. HEAD and local origin/QTest1 were `dbbf6104b10970f8c39f95afd34f3f081e2949f9`, 0 ahead and 0 behind. Upstream origin refs/heads/QTest1. First parent `26606a9b09fb60227bf944a6608fbbfd3120eac9` is the accepted checkpoint. Main and local origin/main `434f6bc5833145448ac225f3c35411438c35858e` are integrated as second parent. The merge updated C++ and tools/bench.py scoring and documentation, including two edited docs. No merge changes to experiments/csharp or tools/checker.py. No remote query, fetch, Git mutation or assertion about live remote state. New build uses local changes above HEAD. No applicable AGENTS.md found.

QuangE16, AMD Ryzen 7 7735HS, Windows build 26300, .NET SDK 10.0.401, net8.0 Release, installed .NET 8 runtime 8.0.34. Python 3.10.11, NumPy 2.2.6, Shapely 2.1.2, GEOS 3.13.1. All 30 manifest input hashes verified. Same local Python checker and same C# assembly for validation. Each batch used four concurrent processes with two solver workers each. The phases ran sequentially in table order. Startup and shutdown count toward external runtime. Process-entry construction ceiling 12 s, improvement deadline 57 s, solver budget 60 s, engineering maximum 110 s, external kill 120 s.

| Subject | SHA-256 |
|---|---|
| All fresh Nesting.dll copies, including tested assembly | `6365a11e6aac30b17c404ecd8c571d36809ac22c9884b9a8a296f5320816d050` |
| Fresh Nesting.exe | `b6c80060d9f3f8d710e9b5aa72aedfce30af01a2a0d402752bd872aa69fc36be` |
| Archive runs/audit-fd5ae264.zip | `9d008a74faccb55314adfe8ef1a945e598afc2993038fcff616f69f811a5b30f` |
| manifest.csv | `ad45082ed1e565dfb7f5cbcddefc87c8da218f933e10160a017a680df0b3b724` |
| tools/checker.py | `e5afa2b99c829dafa346cb842332ac4903a30ef11c037b1afb9f79581efb2fc0` |
| Archived C2-L | `28017c4cc9ad86d9ebd350b564db1ba12a2246f615e4216fa5fdc6e633270461` |
| Archived C2-A | `fceb6df24d8990d2f09de21aea508aed85ab6d5f2d1b651493e0f337b5f479aa` |
| Archived C2-F | `e7ed51fb1c774dc3e071fe7b76539c8b4d866ef12fff13564e5385ad32420bff` |

Runner invocation per phase from the repository root, recorded for audit only.

```text
python -B experiments/csharp/bench/phase2.py --c2-g --phase <mode> --time 60 --contrast runs/20261213-112912_phase3-lns/paired.csv runs/20261213-113128_phase3-adaptive/paired.csv
Nesting.exe <input> <output> --time 60 --threads 2 --seed 1 --phase <mode>
```

| Arm | Mode | Raw local directory under runs/ |
|---|---|---|
| Fresh Off | lns | 20261213-172845_phase3e-Off |
| Uniform | lns-failure-random | 20261213-172945_phase3e-Uniform |
| Ranked | lns-failure-ranked | 20261213-173046_phase3e-Ranked |

No reuse. Each ignored raw directory holds binary/, rows/, out/ with JSON and logs, meta.json, summary.json and paired.csv. Metadata, paired records and summaries here are byte copies. Ledger hashes map each observation to local artifacts. SHA256SUMS.txt uses local file bytes relative to repository root, including ignored raw runs. Git line-ending normalization can change CSV hashes after checkout.

Archived C2-L remains the strongest measured C# full reference at 535 sets and 65,517,404.66 mm² WA. Its 24 missing external timing, exit and timeout records remain unknown. Fresh Off covers four inputs only. No historical timing replay or backfill. B0/B1 and frozen C1 are archived comparisons only.

One seed, selected development inputs, concurrent scheduling and sequential batches limit generalization. Index rebuild is inseparable from the first query here. Blocker precision and recall were checked on synthetic traces, without an all-pairs oracle in timed solves. A failed repair does not prove infeasibility. No separate legacy CLI smoke solves, C++ reruns, demo checker or official checker runs. Official acceptance and hardware portability remain unresolved. Service, database and UI checks do not apply to this offline CLI change. Roll back the experiment by selecting `lns`. No expansion or submission approval.
