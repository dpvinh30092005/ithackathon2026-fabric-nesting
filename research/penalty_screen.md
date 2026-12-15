# D2-P1 | Offline vector penalty feasibility screen

**Decision on 2026-12-14 — close within-pair early rejection.** Across four prefixes the median estimated fraction of all baseline pole terms avoidable was **27.68%**, against an 80% gate. The pooled estimate was **25.86%**. Even an immediate rejection after the first term of every losing terminal pair could eliminate only 42.14% of pooled terms. The most favorable individual ceiling was 45.35%. Sampling error cannot bridge the gap for these prefixes.

## Checkpoint

QTest1 HEAD and local origin/QTest1 were both `78ad7d6e1827f34822895ee46f78891b07893461`. Integrated main was `434f6bc5833145448ac225f3c35411438c35858e`. The committed solver tree was `feb89d9542e7033681fe82bb4654991e7358dd93`. Clean index, 38 pre-existing pending paths fingerprinted. No fetch or Git mutation. Remote freshness is unverified.

The [D2-P0 decision](directional_profile.md) stands. D1-A remains closed, V1 and R1 deferred, and B-Main-60 retained. The exact P0 checkpoint includes the following nine paths.

| P0 action | Paths |
|---|---|
| Add | `research/directional_profile.cpp`, `research/directional_profile.hpp`, `research/directional_profile.md`, `solver/tests/test_directional_profile.cpp` |
| Modify | `solver/src/opt/gls.cpp`, `solver/src/opt/state.cpp`, `CMakeLists.txt`, `filemap.md`, `docs/AI_USAGE.md` |

Suggested P0 commit subject is `research(d2): profile GLS and measure missed directional moves`. Suggested body follows.

> Isolate baseline instrumentation and reproduce weighted conflict states. Record four matched profiling pairs and ten offline grid probes. Defer directional optimization after one material discovery and retain the original production search.

The shared files contain other checkpoints. Keep the P0 hunks separate from E0-A, D1-A and P1. Preserve [P0 evidence](../runs/20261214-123400_d2-p0/) separately from the working tree sources.

### P1 inventory

| Path | Change |
|---|---|
| [research/penalty_screen.cpp](penalty_screen.cpp) | New observer, bounded selection, replay verification and offline arithmetic diagnostic |
| [solver/tests/test_penalty_screen.cpp](../solver/tests/test_penalty_screen.cpp) | New numerical, identity and cancellation tests |
| [research/penalty_screen.md](penalty_screen.md) | This record |
| [CMakeLists.txt](../CMakeLists.txt) | Opt-in screen, test and isolated object targets |
| [solver/src/opt/state.cpp](../solver/src/opt/state.cpp) | Guarded observations only, including exact load and update penalties |

Release build with CMake, Ninja, GCC 16.2.0 from the frozen w64devkit, C++17 and `-O2`. The experimental target uses P0 GLS observations and a separate unsampled State build with `PENALTY_SCREEN`. It never substitutes a different score. The ordinary and P0 state translation units preprocessed identically to their respective pre-change versions. No changes to GLS, collision or geometry sources, dependencies, governing plans, production settings or earlier experiments.

[Freeze and source hashes](../runs/20261214-125227_d2-p1/freeze.json) · [Final accounting](../runs/20261214-125227_d2-p1/accounting.json) · [Local evidence](../runs/20261214-125227_d2-p1/)

| Artifact | SHA-256 |
|---|---|
| Compiler | `09b828b12494866d784f8d5763d2d951c623aab226b89221ca2df2961cf1569d` |
| Screen | `55eb54fc2bd24975f4c0b5c8187eab22ff9447cd5504c7324a2ee946ae85f909` |
| P1 tests | `7aa8709f56c0af92cec146d5e486b9112c51a8ac3bc769117335c347acc1c19c` |
| Freeze | `2b6cfe4383bdb8f60c8f7a3d40246323ba1faeb4408029e6a326f68807852ecb` |
| Final accounting | `03bafeb68215010c192c572a59044f34754466da0244c91bc7f603ac7a694f7a` |

## What was tested

[searchPosition and refine](../solver/src/opt/gls.cpp) pass infinity for required exact scores, the worst retained score for candidate filtering, or the current refinement score. The improvement test is strict. [State::eval](../solver/src/opt/state.cpp) traverses grid neighbors, skips self and clear pairs, accumulates completed weighted penalties and returns once the partial candidate sum reaches the bound. Its returned losing score may exclude later neighbors. An under-bound score is complete, though it can still lose a retention or move comparison.

[collide and overlapProxy](../solver/src/collide/collide.cpp#L42) use the same nested pole order. For valid nonnegative radii, each contribution to alpha is nonnegative. A partial sum is monotone under the pinned arithmetic. Square root, multiplication by nonnegative finite factors and addition of prior completed score S preserve order. The checked lower bound after k terms is

`S + w * (sqrt(alpha_k) * sqrt(A.lam * B.lam))`

The grouping follows the completed pair calculation before applying the weight. No squared comparison, epsilon adjustment, reassociation or partial positive fallback. Compare with the original finite bound using ≥. Equality rejects. No prediction is credited for nonfinite or invalid arithmetic, nonpositive final alpha requiring the completed fallback, or an infinite bound. Every selected pair was checked against the actual original call and the original cumulative value. No lower bound ever entered candidate selection. Computations in the diagnostic were excluded from the baseline counts.

Only the last completed pair on a rejected evaluation can have a qualifying prefix. Every preceding pair completed below the bound. Therefore the exact operation-count ceiling is the sum over rejected evaluations of max(0, final pair terms − 1). It does not require sampled extrapolation. An exit on the last term saves zero.

## Correctness and replay gates

| Suite | Groups discovered / executed / passed | Checks passed | Failed | Skipped |
|---|---:|---:|---:|---:|
| [Native regression](../runs/20261214-125227_d2-p1/regression.log) | 19 / 19 / 19 | 51,925 | 0 | 0 |
| [D2-P0 replay](../runs/20261214-125227_d2-p1/replay-tests.log) | 8 / 8 / 8 | 285 | 0 | 0 |
| [P1 screen](../runs/20261214-125227_d2-p1/tests.log) | 11 / 11 / 11 | 700 | 0 | 0 |

The rebuilt native and P0 test executables matched their previous binary hashes. Tests included exact equality, adjacent representable thresholds, multiple weighted pairs, zero and empty accumulations, the completed fallback, infinity, invalid inputs, unchanged exact scores, collision witnesses, cancellation, retained observations, poses, RNG and weight identity. All gates passed before data collection.

One existing explore prefix per frozen D1 start, seed 1, one worker, original policy, first 128 completed moves only. No repeat, additional search, new portfolio or candidate intervention. All 20 checkpoints at moves 0, 32, 64, 96 and 128 matched both P0 control and observed records on poses by fingerprint, RNG, evaluation count, move/iteration/call counts, Lc, pair count and overlap. All six P0 full entries within these prefixes matched exactly, including best history, non-unit weights, order and move outcome. Other P0 snapshots were outside the cap. P0 does not contain a complete historical trace of every candidate. All 512 moves were checked against their observed baseline scores and applied poses, including 423 actual changes. Every recorded scoring weight agreed with the State weight. The selected diagnostics reproduced all 2,028 observed completed pair sums exactly and predicted zero false rejections.

## Sampling and denominators

Before launch, freeze a fixed priority per candidate using SplitMix64 on (input number shifted left 40 bits) XOR (one-based move shifted left 32 bits) XOR one-based trajectory evaluation ordinal. Select the lowest two priorities per move among finite-bound evaluations that reached a penalty call, with ties by ordinal. Include under-bound and losing evaluations alike. At most 256 candidates per input. All partial sum analysis occurs after the prefix. Each candidate in move m represents Nₘ / nₘ candidates, where Nₘ is the exact eligible population in that move and nₘ = min(2, Nₘ). Empty strata contribute zero.

The raw sample fraction divides observed skipped terms by observed sampled terms. For the eligible and all-work estimates, expand skipped terms by the move weights, then divide by the corresponding exact census. The all-work denominator includes full evaluations, infinite bounds, finite clear evaluations with zero terms, every losing pair actually completed and all exact penalties during load, shrink and committed updates. Post-stop restoration is outside the prefix. A term means one inner pole-pair accumulation in the original penalty. No credit is taken for neighbors already skipped by the original early return.

### Complete census

| Input | Evaluations | Eligible | Ineligible (infinite + clear) | Rejected | Under bound, colliding | Applied moves | Calls incl. updates | All terms |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| [048](../runs/20261214-125227_d2-p1/000048/result.json) | 28,918 | 28,521 | 384 + 13 | 24,845 | 3,676 | 111 | 60,511 | 6,051,100 |
| [329](../runs/20261214-125227_d2-p1/000329/result.json) | 28,997 | 28,605 | 384 + 8 | 24,932 | 3,673 | 97 | 54,424 | 5,442,400 |
| [071](../runs/20261214-125227_d2-p1/000071/result.json) | 29,855 | 29,470 | 384 + 1 | 25,629 | 3,841 | 102 | 59,926 | 5,992,600 |
| [332](../runs/20261214-125227_d2-p1/000332/result.json) | 29,051 | 28,660 | 384 + 7 | 24,908 | 3,752 | 113 | 60,831 | 6,070,850 |
| Pooled | 116,821 | 115,256 | 1,536 + 29 | 100,314 | 14,942 | 423 | 235,692 | 23,556,950 |

| Input | Eligible terms | Infinite-bound terms | Exact load/update calls | Exact load/update terms | Prefix ms | Analysis ms |
|---|---:|---:|---:|---:|---:|---:|
| 048 | 5,912,500 | 125,200 | 134 | 13,400 | 93.23 | 8.12 |
| 329 | 5,334,300 | 94,600 | 135 | 13,500 | 80.80 | 6.61 |
| 071 | 5,878,000 | 98,100 | 165 | 16,500 | 75.78 | 6.81 |
| 332 | 5,943,320 | 110,860 | 167 | 16,670 | 88.73 | 8.37 |
| Pooled | 23,068,120 | 428,760 | 601 | 60,070 | 338.54 | 29.91 |

No search or analysis cutoff was reached. Times describe diagnostic work only. The per-input JSON records include bounds, weights, accumulated scores before and after each completed pair, first qualifying term and its lower bound, unchanged baseline decision, sampled pose, move and expansion weight.

### Sample and estimates

| Input | Selected | Rejected | Under bound | Useful / last-term exits | Sample terms | Skippable terms | Expanded estimate |
|---|---:|---:|---:|---:|---:|---:|---:|
| 048 | 255 | 224 | 31 | 212 / 12 | 54,300 | 15,113 | 1,718,035.5 |
| 329 | 256 | 222 | 34 | 213 / 9 | 46,800 | 14,994 | 1,678,435.5 |
| 071 | 256 | 236 | 20 | 175 / 61 | 48,400 | 9,253 | 1,058,735.0 |
| 332 | 256 | 228 | 28 | 218 / 10 | 53,170 | 14,566 | 1,637,515.5 |
| Pooled | 1,023 | 910 | 113 | 818 / 92 | 202,670 | 53,926 | 6,092,721.5 |

One move on 048 had only one eligible evaluation. It was retained without substitution. No sampled numerical ambiguity, fallback, exact threshold equality or false rejection occurred. The fixtures separately exercised these numerical cases.

| Input | Raw sample | Weighted eligible | Candidate-only | **Complete workload** | Exact ceiling | Modeled speedup |
|---|---:|---:|---:|---:|---:|---:|
| 048 | 27.83% | 29.06% | 28.46% | **28.39%** | 40.65% | 1.096× |
| 329 | 32.04% | 31.46% | 30.92% | **30.84%** | 45.35% | 1.111× |
| 071 | 19.12% | 18.01% | 17.72% | **17.67%** | 42.34% | 1.037× |
| 332 | 27.40% | 27.55% | 27.05% | **26.97%** | 40.56% | 1.088× |
| Median | 27.61% | 28.30% | 27.75% | **27.68%** | 41.49% | 1.092× |
| Pooled by work | 26.61% | 26.41% | 25.93% | **25.86%** | 42.14% | 1.082× |

The pooled numerator is 6,092,721.5 estimated skipped terms out of 23,556,950 actual terms. Fractional estimates arise from expansion weights. The exact pooled upper count was 9,927,446. The fixed sample has up to two observations per move, limited to early prefixes of four inputs. It does not establish a population miss rate or wall-time reduction. Costs of terms can differ, including branches, memory access and fixed call costs. The small numerical differences between eligible and all-work results are measured here, not assumptions about other workloads.

## Secondary observation — duplicated geometry

The observation replays the strict squared-distance pole test in the original collision traversal order. It infers the number of checks up to the first witness or exhaustion. For a hit, the penalty starts from the beginning again. A repeated check shares a squared distance and radius sum. The penalty additionally computes a square root and its smoothed contribution. These loops were left separate in the solver.

| Input | Neighbor visits | Collision pole checks | Penalty calls | Pole witnesses | Repeated calculations | Repeated / sample terms |
|---|---:|---:|---:|---:|---:|---:|
| 048 | 700 | 33,464 | 543 | 425 | 17,764 | 32.71% |
| 329 | 623 | 29,857 | 468 | 360 | 14,357 | 30.68% |
| 071 | 534 | 33,597 | 484 | 275 | 28,597 | 59.08% |
| 332 | 730 | 33,602 | 533 | 440 | 13,932 | 26.20% |
| Pooled | 2,587 | 130,520 | 2,028 | 1,500 | 74,650 | 36.83% |

The expanded equivalent is 37.00% of eligible penalty terms. Among observed repetitions, 52,780 came from 528 collision hits that exhausted the pole test and needed boundary or containment checks. A further 21,870 occurred on pole witnesses. Storage for 100 shared squared distances, the largest observed prefix, would be 800 bytes at eight bytes each, before any other retained values or metadata. Clear queries would pay speculative work or stores without a subsequent penalty. A different operation order could affect equality and rounding. P0 does not separate the cost of this repeated arithmetic from the rest of either function.

Even treating the repeated fraction as whole penalty terms would overstate the reusable work. The observed repetition does not establish a credible 1.5× case for a shared evaluator. No fusion, caching, SIMD or added experiment was implemented.

## Gate and recommendation

Use P0's measured penalty time share f = 0.4853, assumed added overhead h = 0.05 of total original search time and a hypothetical proportional reduction r in penalty time. The Amdahl estimate is 1 / (1 + h − f r). A 1.5× result requires r ≥ 78.99%. The pooled estimate is 1.082×. Even substituting the exact operation ceiling yields 1.183× for this proportional-cost model. Neither is a measured speedup.

Checking every prefix on the sample would require 148,744 checks to save 53,926 terms, about 2.76 checks per saved term. Each check can introduce a dependent square root, weighting, comparison and branch. Fixed call costs remain. Actual overhead might exceed 5%. No retuning was performed.

| Gate | Result |
|---|---|
| Mandatory numerical, regression and replay checks | Pass |
| Zero false rejections | Pass |
| Median complete-workload savings ≥80% | Fail, 27.68% |
| Pooled savings compatible with 1.5× | Fail, 25.86% |
| Credible component acceleration with 5% overhead | Fail |

**Close the alternative.** There is no basis for a performance implementation, tuning experiment or production change. Duplicated arithmetic is real, but its time savings remain unproven and the measured amount falls well short of the current objective under the same cost model. No follow-on implementation is recommended. S1 and S2 remain separate unresolved tasks.
