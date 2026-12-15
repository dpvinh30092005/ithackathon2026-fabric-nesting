# D2-P0 | Where GLS spends time and which moves it misses

**2026-12-14 · Decision — defer both directional implementations.** Conflict detection and weighted scoring consumed an estimated 79.13% of search time. Only one of ten probes improved on ordinary GLS by at least 5% of the entry score. That move already improved under ordinary GLS. The proposed failed-move trigger would have missed it. No probe eliminated conflict. The cost result warrants a focused investigation of early rejection inside the existing penalty calculation, subject to separate approval.

## Checkpoint and build

QTest1, HEAD and local origin/QTest1 were at `78ad7d6e1827f34822895ee46f78891b07893461`. Main was `434f6bc5833145448ac225f3c35411438c35858e`, with the same committed solver tree `feb89d9542e7033681fe82bb4654991e7358dd93`. The index was clean. No fetch or Git mutation. The 32 pre-existing pending paths were fingerprinted before work. The [D1-A inventory and decision](joint_compact.md) stand unchanged. B-Main-60 remains the reference. No changes to E0-A, competition validation, governing plans or historical layouts.

| D2-P0 file | Scope |
|---|---|
| [research/directional_profile.cpp](directional_profile.cpp) | New driver for controls, capture, matched checkpoints and offline replay |
| [research/directional_profile.hpp](directional_profile.hpp) | New instrumentation types, full-score verification and offline grid diagnostic |
| [research/directional_profile.md](directional_profile.md) | This record |
| [solver/tests/test_directional_profile.cpp](../solver/tests/test_directional_profile.cpp) | New P01–P08 fixtures |
| [solver/src/opt/gls.cpp](../solver/src/opt/gls.cpp) | Guarded move, phase and progress observations |
| [solver/src/opt/state.cpp](../solver/src/opt/state.cpp) | Guarded sampled evaluator and state timings |
| [CMakeLists.txt](../CMakeLists.txt) | Opt-in control, observer object, profile and fixture targets |
| [filemap.md](../filemap.md), [docs/AI_USAGE.md](../docs/AI_USAGE.md) | Appended D2-P0 inventory and disclosure |

GCC 16.2.0 from the frozen w64devkit, Ninja, C++17, Release `-O2`. No added dependencies, tool installations, rasterization, directional optimizer or production dispatch. The control links unmodified nestcore. Only the research profile and its test executable use `DIRECTIONAL_OBSERVE` copies of gls.cpp and state.cpp. Existing grid, collision and pole functions are timed at the evaluator call sites. Generic sampling alone cannot preserve weighted event states or reproduce baseline decisions. No system profiler was started.

Local artifacts are under [runs/20261214-123400_d2-p0](../runs/20261214-123400_d2-p0/). The [freeze](../runs/20261214-123400_d2-p0/freeze.json) contains exact source, input, selected-pose, compiler, build-rule and executable hashes. It also records order, cutoffs, gates and the definition of negligible improvement. Each launch has an argv, process wall-time and return-code record. The large ignored evidence files are local.

| Object | SHA-256 |
|---|---|
| Compiler | `09b828b12494866d784f8d5763d2d951c623aab226b89221ca2df2961cf1569d` |
| Control | `4a197d03016bfab3a33dd7ad99ac957f8cb0e8f02450f8d39f67ba6037487acc` |
| Profile | `ad233802973b0ddf3c8838a10d1b6cf76e1fabb6a2d8938da16c58eafb23082e` |
| Freeze | `4869d378731d91b959fbee354295f2ab6bc95fe683f447ba74fd452f9fe8f849` |
| [Equivalent prefixes and entry hashes](../runs/20261214-123400_d2-p0/equivalence.json) | `89bc59bc8aa4f82b45b3c9bdbae622ff4520a97ce2569ef253c57d45675fdef3` |
| [Totals and all probe results](../runs/20261214-123400_d2-p0/summary.json) | `c72df0ecdc13ff76377fa89ad084901d6f86d3db1b09cead35c7d4359edc29dd` |

All four frozen D1 selected poses matched the prior [start manifest](../runs/20261214-120346_d1-a/component-starts.json). No construction, D1 treatment, additional optimization benchmark or retuning took place.

## Correctness before profiling

| Final suite | Discovered | Executed | Passed | Failed | Skipped |
|---|---:|---:|---:|---:|---:|
| [Native](../runs/20261214-123400_d2-p0/regression.log) | 19 | 19 | 19 | 0 | 0 |
| [D1](../runs/20261214-123400_d2-p0/d1-tests.log) | 22 | 22 | 22 | 0 | 0 |
| [P01–P08](../runs/20261214-123400_d2-p0/fixtures.log) | 8 | 8 | 8 | 0 | 0 |

Checks passed respectively 51,925, 682 and 285. Native and plain control fixture executables were linked directly against the newly built ordinary static libraries in the isolated directory to preserve the earlier test binary. The rebuilt D1 test executable matched its frozen hash. Preprocessing both changed translation units with the observer guard disabled produced byte-identical before/after output. The two ordinary fixture separation traces also matched the observed build's plain traces exactly, including poses, counters, RNG and weights.

P01–P04 covered occurrence order, retained weights on inactive pairs, RNG and prefix identity, and selected-move complete scores. P05–P08 covered observed/ordinary equivalence, partial versus complete score, restore/cancellation and stagnating weighted replay. The [initial P08 fixture](../runs/20261214-123400_d2-p0/fixtures-initial.log) separated in a single iteration and could not reach stagnation. A confined two-square fixture ensured 12 iterations for that check. A preprocessing comparison caught redundant braces in the ordinary branch. Restoring its exact text and rerunning the tests resolved the mismatch before profiling.

## Matched timing

One worker, seed 1, captured policy 0, unchanged default Params and existing explore first shrink. Four control and four observed trajectories ran serially, alternating arm order by input. Both arms used a shared lightweight progress check through Control::abort. Every 32 moves and at matched successful completion we compared move/iteration/call counts, evaluation count, RNG state, pose fingerprint, strip length, unweighted overlap and pair count. Every common checkpoint matched. The longest common prefix determines overhead. Deadline-truncated totals differ.

| Input | Matched marks | Moves | Evaluations | Control ms | Observed ms | Overhead | Thread CPU ms C / P |
|---|---:|---:|---:|---:|---:|---:|---:|
| 048 | 7 | 190 | 42,838 | 127.869 | 138.200 | +8.08% | 125 / 125 |
| 329 | 28 | 845 | 192,956 | 495.980 | 502.461 | +1.31% | 484.375 / 500 |
| 071 | 171 | 5,440 | 1,262,423 | 2884.161 | 2803.834 | −2.79% | 2875 / 2734.375 |
| 332 | 126 | 4,000 | 906,768 | 2859.739 | 2900.309 | +1.42% | 2843.750 / 2828.125 |

Median paired wall overhead **+1.36%**, below the predeclared 5% limit. Median thread CPU difference −0.27%. The negative observations reflect timing variation. One pair per input and coarse OS CPU accounting limit precision. The 048 wall overhead alone exceeded 5%. These times include observer capture and the common checkpoint mechanism.

| Input | Search ms C / P | Full process ms C / P | Full profile CPU ms | Profile evaluations | Successful separations / calls, both arms | Final pairs, both arms |
|---|---:|---:|---:|---:|---:|---:|
| [048](../runs/20261214-123400_d2-p0/000048-profile/result.json) | 127.865 / 138.195 | 470 / 444 | 125 | 42,838 | 2 / 2 | 0 |
| [329](../runs/20261214-123400_d2-p0/000329-profile/result.json) | 495.973 / 502.454 | 666 / 689 | 500 | 192,956 | 2 / 2 | 0 |
| [071](../runs/20261214-123400_d2-p0/000071-profile/result.json) | 2900.508 / 2900.355 | 2997 / 3023 | 2828.125 | 1,298,846 | 0 / 1 | 13 |
| [332](../runs/20261214-123400_d2-p0/000332-profile/result.json) | 2901.926 / 2900.939 | 3003 / 3025 | 2828.125 | 906,768 | 1 / 2 | 18 |

The 2,900 ms cooperative cutoff left 100 ms for the final move and restoration. Four long searches returned 0.355–1.926 ms beyond that soft cutoff. None exceeded 3,000 ms of search. Total process time also includes input preprocessing, original checks and artifact output. Three processes took slightly over 3 s overall. The separate 12 s process watchdog was a hang safeguard. Cooperative checks cannot guarantee a hard limit.

Start certification took 28.44, 60.31, 53.79 and 52.29 ms in the profile runs. Only the two clear final states were validated, taking 33.78 and 68.52 ms. All checks used complete quantities, original vertices and analytic circles in the temporary strip domain. These checks ran outside the search allowance. No publication or quality comparison was performed. Multi-worker synchronization remains unmeasured.

## Cost attribution

The total observed search wall time was **6,441.942 ms**. Inclusive candidate generation and retention occupied 2,255.115 ms (35.01%). Inclusive coordinate refinement occupied 4,124.891 ms (64.03%). Both include evaluator work. The following exclusive breakdown replaces those inclusive totals.

| Exclusive category | Estimated ms | Search share |
|---|---:|---:|
| Weighted pole penalty | 3,126.326 | 48.53% |
| Narrow collision query | 1,971.068 | 30.60% |
| Grid broad phase | 488.308 | 7.58% |
| Remaining evaluator loop and timing overhead | 422.025 | 6.55% |
| Refinement work between evaluations | 162.631 | 2.52% |
| Candidate geometry translation | 145.637 | 2.26% |
| Generation and retention between evaluations | 64.011 | 0.99% |
| Move commit and endMove including applicable grid/pair updates | 31.079 | 0.48% |
| Weight updates | 8.030 | 0.12% |
| State load / restore | 9.383 | 0.15% |
| Policy rotation tables | 0.232 | <0.01% |
| Snapshot observation | 4.509 | 0.07% |
| Remaining driver work including shrink, checkpoint and ordering | 8.704 | 0.14% |

A deterministic ordinal hash sampled 38,146 of 2,441,408 evaluations, independently of optimizer RNG. For each sampled eval, measure transformation, grid query, collision, penalty, residual loop time and the gap to the next eval or phase end. Normalize those disjoint samples to their own measured phase duration for each input, then sum. This estimates exclusive cost including timer effects. Leading phase work and short intervals are approximate. The state clocks in the lower rows are measured directly. No independent free-angle refinement cost was available with the default policy. The [per-input cost files](../runs/20261214-123400_d2-p0/000071-costs.json) retain the raw counts and allocation.

Narrow collision plus penalty accounted for 83.04%, 77.78%, 77.33% and 80.97% by input. Of all eval calls, 2,099,754 (86.01%) reached an early bound. The existing evaluator already prunes once the cumulative weighted cost of completed pairs reaches the incumbent. The sample contained 96,242 narrow tests and 74,103 hits. Per-candidate work varies substantially.

## Conflict-state inventory and exact replay

Select the first colliding move, the first distinct remaining entry with one to three pairs, and the first remaining entry after ten consecutive completed iterations without a greater-than-1% best-overlap reduction. Priority follows that order when categories coincide. The 048 first two moves both had three pairs. The near category used move 2. Missing categories were 329 stagnating and 071 near. No replacements.

The event triple is separation call, iteration within that call, and trajectory move ordinal. Piece indices start at zero. Weights include all non-unit pairs, with the inactive subset counted on entry geometry. Each record binds to the corresponding frozen input and default configuration through the launch manifest.

| Snapshot | Event | Piece | Pairs | Non-unit / inactive | SHA-256 |
|---|---|---:|---:|---:|---|
| [048 early](../runs/20261214-123400_d2-p0/000048-profile/entry0.json) | 1/1/1 | 91 | 3 | 0 / 0 | `a19defabbaed80a380fdf0f059e09e4b8c0b4de8101ae7bb4e67409e85214ab7` |
| [048 near](../runs/20261214-123400_d2-p0/000048-profile/entry1.json) | 1/1/2 | 96 | 3 | 0 / 0 | `1cc74ad3ef5af764ecbd578164c80fddaa10202fd02c3a2526a30278ca5ee651` |
| [048 stagnating](../runs/20261214-123400_d2-p0/000048-profile/entry2.json) | 1/14/44 | 34 | 3 | 21 / 18 | `b57fce2b49661a2fd32bebd24a0862b34dbd6fcfca5f86ebe2970068a7ada705` |
| [329 early](../runs/20261214-123400_d2-p0/000329-profile/entry0.json) | 1/1/1 | 355 | 20 | 0 / 0 | `1a75d99fe400750c81a36543726154e82892f42e4a392898f4c21910c2fa35e8` |
| [329 near](../runs/20261214-123400_d2-p0/000329-profile/entry1.json) | 1/43/629 | 274 | 3 | 48 / 46 | `3ca925fdd587c7f4d4f25b465fb59423cda211eb24728c2b56d457d273676ca1` |
| [071 early](../runs/20261214-123400_d2-p0/000071-profile/entry0.json) | 1/1/1 | 242 | 49 | 0 / 0 | `c348710f06510f3f29c441faf012627d470f67bf4b5bc98d568fd0bd1b3bfeb0` |
| [071 stagnating](../runs/20261214-123400_d2-p0/000071-profile/entry1.json) | 1/16/392 | 265 | 19 | 120 / 101 | `599ea8e69a3b6f398c6ad48350f08507d33ff9a2906589cecee3c82b8efa5917` |
| [332 early](../runs/20261214-123400_d2-p0/000332-profile/entry0.json) | 1/1/1 | 145 | 18 | 0 / 0 | `d319eb585682cf1f7f895b0f930132d9fd67c6f948c8a29cc28def99e17ab8e4` |
| [332 stagnating](../runs/20261214-123400_d2-p0/000332-profile/entry1.json) | 1/22/391 | 107 | 16 | 112 / 96 | `0304b5a27e2ae5b0c889916c6b846c00fd54b464021506db238c9b3be7fbf78e` |
| [332 near](../runs/20261214-123400_d2-p0/000332-profile/entry2.json) | 1/137/2411 | 125 | 3 | 68 / 65 | `9b901f3456f713f896c8125b485d4f7cdd66ee31cbf2574b1631178af98e5ba9` |

Replay ran only the ordinary prefix from the selected feasible start through the final recorded event on each input. It never restarted separate on a weighted mid-search state. The prefix rebuilt ordered occurrences, orientations, positions, policy, Lc, weights, RNG, order, best poses, progress and selected occurrence. A canonical record comparison covered the entire entry and ordinary move outcome, including post-move pose, evaluation count and RNG. All ten matched. Every neighboring pose and all weights were unchanged by the ordinary single move.

After that match, the replay scratch State evaluated the entry orientation against unchanged neighbors. The selected piece is excluded from its own query. Each axis used 256 evenly spaced coordinates including inner-fit endpoints. The entry point added one evaluation for 513 per snapshot. Every grid evaluation used State::eval with infinite bound and the original dense weight row. A complete all-neighbor sum independently checked F0, V0 and the best probe at 1e−9 relative or absolute tolerance. No move was committed. The evaluation counter was restored. Pose fingerprint, overlap, pair count, weights, recorded state and saved hashes matched after probing. Scratch query stamps have no geometric meaning.

### Offline coverage

Gain is (V0 − probe) / F0. Positive values favor the diagnostic. The common score is the weighted vector conflict proxy. It does not certify an original-vector layout. V0 may rotate and change both coordinates. The grid preserves entry orientation and one coordinate. This diagnostic has no equal-time solver interpretation.

| Entry | F0 | V0 | Probe | Gain | V0 improved | Material miss | Probe ms |
|---|---:|---:|---:|---:|---|---|---:|
| 048 early | 14395.814 | 10429.522 | 14395.814 | -27.55% | Yes | No | 1.7049 |
| 048 near | 37640.551 | 11666.126 | 21023.464 | -24.86% | Yes | No | 1.7445 |
| 048 stagnating | 33596.352 | 12495.947 | 14188.893 | -5.04% | Yes | No | 1.6563 |
| 329 early | 9801.469 | 9801.469 | 9801.469 | 0.00% | No | No | 1.5997 |
| 329 near | 2560.335 | 2241.577 | 2560.335 | -12.45% | Yes | No | 1.4902 |
| 071 early | 10599.468 | 907.392 | 1046.877 | -1.32% | Yes | No | 2.1515 |
| 071 stagnating | 1380.755 | 1356.207 | 1242.410 | +8.24% | Yes | **Yes** | 1.3955 |
| 332 early | 12258.886 | 11301.083 | 12209.299 | -7.41% | Yes | No | 2.8957 |
| 332 stagnating | 76393.813 | 46380.589 | 60684.951 | -18.72% | Yes | No | 2.8675 |
| 332 near | 20626.639 | 11304.987 | 13565.776 | -10.96% | Yes | No | 1.9339 |

All 10 probes completed, with 5,130 positions, zero overruns, zero missed collision-free moves, and zero V0 or probe zero scores in this selected sample. Median probe time 1.725 ms, range 1.396–2.896 ms. Per-input total offline callback time including identity checks, preparation, verification and scoring was 8.007, 11.291, 10.722 and 19.541 ms. Even the entire per-input callback totals stayed under the one-second per-probe cap. Replay search times excluding callbacks were 22.415, 356.416, 189.254 and 1900.660 ms respectively.

The sole positive miss occurred at 071 event 1/16/392. The entry position was (5927.195, 518.152) at π radians. V0 moved to (5927.211, 514.901) and reduced the score 1.78%. A vertical probe at (5927.195, 756.848) improved a further 8.24% of F0. It still collided. Full probe time 1.396 ms exceeds a possible 1 ms V1 allowance. The grid cannot rule out better continuous moves elsewhere.

## Trigger and decision

| Input | Moves | Failed | Positive gain below 1% of F0 | Reached zero | Ended positive |
|---|---:|---:|---:|---:|---:|
| 048 | 190 | 26 | 24 | 16 | 174 |
| 329 | 845 | 118 | 135 | 71 | 774 |
| 071 | 5,597 | 1,444 | 1,636 | 117 | 5,480 |
| 332 | 4,000 | 663 | 834 | 317 | 3,683 |
| Total | 10,632 | 2,251 | 2,629 | 521 | 10,111 |

Failure and negligible gain are subsets of positive endings. A failure-only trigger would activate on 21.17% of moves. Another 24.73% improved negligibly. Overall 4.90% reached zero and 95.10% retained conflict. The diagnostic contained one failed V0 move, on 329, which tied. The trigger would have reached none of the observed material opportunities. The ten purposively selected events cannot estimate the population miss rate.

**A. Evaluation cost is material.** Narrow collision and penalty are the largest measured costs. This says how much time is spent, without attributing all stagnation to computation.

**B. Missed translations exist.** One material miss on one input falls short of three on at least two. Defer V1. No trigger change.

**C. Single-piece restrictions remain plausible.** Most moves ended in conflict. Ordinary GLS achieved no successful separation on 071 and one on 332 under the longer P0 allowance. The sample and coarse lines cannot prove that a neighborhood lacks a solution.

### Acceleration screen

The 40% time screen passes. For fraction f = 0.7913, a speedup s on that fraction and additional overhead h measured against original search time, overall speedup is 1 / (1 − f + f/s + h). Reaching 1.5× would require 1.73× on the affected work with no added cost, 1.94× with 5% added, or 2.21× with 10% added. The theoretical ceiling at zero overhead is 4.79×. Actual replaceable time could be much smaller.

A raster implementation would have to reuse work across translations, prepare rotated masks and directional runs, handle subpixel offsets and updates, and rescore proposed moves with the vector objective. Ordinary refinement switches directions and many evaluations already terminate early. P0 has no evidence that enough of this work can be shared or safely skipped while maintaining move quality. Defer R1. A high time fraction alone does not demonstrate a competitive raster mechanism.

### Proposed next checkpoint, separate approval required

Investigate **whether a partial pole sum can reject expensive losing candidates earlier**. In [overlapProxy](../solver/src/collide/collide.cpp#L80) every pole-pair term is nonnegative. The scaled square root of a prefix of the sum is a lower bound on the completed penalty. At a finite incumbent, the prefix plus completed weighted pair costs might already rule out improvement. An infinite bound must continue to receive the exact score. Existing early exits occur after a complete pair penalty. How much inner work remains at a potential cutoff is unknown.

Scope one offline feasibility count only. Add `research/penalty_screen.cpp`, `solver/tests/test_penalty_screen.cpp`, `research/penalty_screen.md` and opt-in CMake registration. Use a research-only observation point in `solver/src/opt/state.cpp` if needed to expose the bound and completed sum. Preserve the existing penalty implementation. Replay at most the first 128 ordinary moves of each frozen start once, one worker, seed 1, at most 3 s of baseline work per input, with a separate bounded offline analysis of at most 256 deterministically sampled finite-bound colliding evaluations per input. Record the original operation order and full losses. Count theoretically avoidable pole terms without changing the returned values. Check tiny, zero-pole, near-bound, infinite-bound and high-weight cases. Require zero false rejections and prefix identity.

The penalty alone is 48.53% of search. Under proportional term costs the ideal break-even saving for 1.5× is 68.7% of penalty work, rising to 79.0% with 5% added overhead. Stop unless the median per-input avoided term fraction reaches 80%, including inputs with no eligible work as zero, and the weighted time estimate still supports at least 1.5× with that allowance. Include ineligible and infinite-bound penalty work in the denominator. Term counts are a screen only. A later separately approved test would need 1.5× measured median equivalent-work throughput including setup and updates, unchanged decisions and independent validation. No additional work is authorized by this report.
