# D1-A | Coordinated horizontal compaction

**Closed on 2026-12-14.** Four isolated reference trajectories and eight component evaluations completed. The treatment left 491.620 mm of total excess against 476.286 mm for control. It delivered zero material wins and zero additional sheet crossings. Timing also failed the execution gate. No repeats or parameter changes. B-Main-60 remains the reference.

## Scope and provenance

Local QTest1 and origin/QTest1 were at `78ad7d6e1827f34822895ee46f78891b07893461`. Integrated main was `434f6bc5833145448ac225f3c35411438c35858e`. The original solver tree was `feb89d9542e7033681fe82bb4654991e7358dd93`. No fetch or Git mutation. Remote freshness is unverified. Existing E0-A work and the two pending plans were preserved. No changes to C#, the competing baselines, shared optimizer, geometry, validation or publication code. S1 and S2 remain open.

| File | D1-A change |
|---|---|
| [joint_constraints.hpp](../solver/src/opt/joint_constraints.hpp) | New tick and directed edge contract |
| [joint_constraints.cpp](../solver/src/opt/joint_constraints.cpp) | New shortest paths and inequality checks |
| [joint_compact.hpp](../solver/src/opt/joint_compact.hpp) | New limits, contact window, counters and result |
| [joint_compact.cpp](../solver/src/opt/joint_compact.cpp) | New selection, contact scan, candidate isolation and validation |
| [test_joint_compact.cpp](../solver/tests/test_joint_compact.cpp) | New deterministic fixtures |
| [research/joint_compact.cpp](joint_compact.cpp) | New capture and matched component driver |
| [research/joint_compact.md](joint_compact.md) | This experiment record |
| [CMakeLists.txt](../CMakeLists.txt) | Three opt-in targets excluded from the default build |
| [filemap.md](../filemap.md) | D1-A inventory appended |
| [docs/AI_USAGE.md](../docs/AI_USAGE.md) | Assistance disclosure appended |

The ignored evidence directory is [runs/20261214-120346_d1-a](../runs/20261214-120346_d1-a/). Its [freeze](../runs/20261214-120346_d1-a/freeze.json) binds the input files, compiler, existing B-Main manifest, changed build file, six new code files, CMake cache, Ninja rules and both D1 executables. The [start manifest](../runs/20261214-120346_d1-a/component-starts.json) binds the eight launches to the selected poses. SHA-256 values follow.

| Item | SHA-256 |
|---|---|
| B-Main-60 binary | `e50c3419c592fd7b850fc211f33506472a3cf838fddf65a155f91a044934e2c8` |
| GCC 16.2.0 g++.exe | `09b828b12494866d784f8d5763d2d951c623aab226b89221ca2df2961cf1569d` |
| Research executable | `e6aebbf0bad851a5c2bd7f9681a7b90bef07bed1c611c699b70b0c671d46e109` |
| Experiment configuration | `cc37c80cbaeb6db8d30303e0bd2119b2accc8a8d39378a629a12e984525de479` |
| Freeze file | `947a8dd1aac67fe28c6f01c569dc16b5554cde4c8bb1fbbd84677d2b1fba1795` |

Release, C++17, Ninja, frozen w64devkit, no added dependencies. CMake builds `joint_model` against existing `nestcore` and links it only into `joint_compact` and `test_joint_compact`. The original `nest_tests` uses its existing build output directory. Research invocations used `joint_compact capture INPUT DIR` and `joint_compact control|treatment INPUT SELECTED.pose.json DIR`. Each directory had to be new. Exact argv and external elapsed times are in the corresponding `*.run.json` files. These commands describe the completed run. A further evaluation needs separate approval.

## What the algorithm solves

GLS samples and refines one pose at a time, separates a shrunken strip, and can disrupt a layout. Here a single shortest-path solve assigns different, coupled left shifts to several interacting pieces. A chain can move together even when an individual member has no relative slack. No intermediate sequence of accepted single-piece moves is needed. This step preserves y, orientation and the connected free component of each relative position.

1. Rank original right extents within 1 mm of the maximum, then grow toward nearby left obstacles using overlapping vertical proxy boxes, horizontal gap and occurrence index. Stop at 16 pieces. Every other index is fixed. For right edge Rᵢ and left edge Xᵢ, the initial shift cap is cᵢ = min(100, max(0, Xᵢ)) mm. Before contact work compute B = max(max frozen Rⱼ, max movable (Rᵢ − cᵢ)). A reduction under 0.01 mm even at B stops the attempt. B > L rules out a crossing for this neighborhood alone.
2. Test swept proxy boxes, including distant pieces that could enter the sweep. For A = i and B = j the relative translation of j is t = sᵢ − sⱼ, where each s is a nonnegative left shift. Find the conservative window −a ≤ t ≤ b around zero. Insert i → j of cost a and j → i of cost b. For frozen j, only sᵢ ≤ b further restricts the cap. Frozen pairs stay unchanged.
3. Floor nonnegative bounds to 0.0000001 mm ticks. A zero source has one arc per cap. Dijkstra gives dⱼ ≤ dᵢ + cost(i,j). Every feasible vector is bounded above along every source path. The computed distances satisfy all caps and all edges, verified explicitly, so are simultaneously greatest in this integer system. This minimizes the maximum original right extent within those conservative constraints. Other windows, other neighborhoods, rightward motion, rotation and vertical changes remain unexplored. There is no global packing guarantee.
4. Reconstruct by occurrence in a separate layout. Check identity, frozen x, y, angle and displacement. Regroup complete sets. A proposed decrease of at least 0.01 mm must pass strict native validation at its actual used strip length, including original polygon vertices and analytic circles, then a fresh collision State and length check. D1 reads a const State and never restores from poses or modifies retained GLS history. Both arms subsequently start fresh GLS with seed 1 and the captured policy.

For n pieces and k ≤ 16 movers, greedy growth is O(k²n) and swept screening O(kn). A tested pair with u and v vertices costs 2uv vertex-edge checks plus the existing collision query. The scan stops at 500,000 checks. There are at most k(k−1) directed pair edges. Solving takes O((k + E) log k) time and O(k + E) graph space. Full scratch geometry and validation costs are separate.

### Contact and numerical limits

The direct scan uses the existing rotated and already inflated collision rings. It adds no second physical clearance. Initial proxy collision checks include full containment. For each vertex, intersect its y band with each opposing edge in both directions, bracket x by interpolation, and take the nearest event on each side. Horizontal edges yield intervals. Duplicate or coincident events give the same minima. A band spanning zero freezes relative motion. Concave pieces can have multiple disjoint forbidden ranges. The scan never jumps to a different free range. It treats even isolated tangencies as closed, which can sacrifice legal motion. It uses a 1e−7 mm guard and floating arithmetic, without exact predicates. Simplification and polygonal disk proxies can exclude valid positions.

Cached discrete-angle NFP slices were differential checks on compatible square fixtures only. Their separate offset and integer grid make them unsuitable as original-vector truth. Arbitrary orientations use the direct scan. An original rejection and a proxy-only rejection have separate statuses. A proposal below threshold is unvalidated. No persistent cache was added.

## Correctness gate

| Suite | Discovered | Passed | Failed | Skipped |
|---|---:|---:|---:|---:|
| [Native regression](../runs/20261214-120346_d1-a/regression.log) | 19 groups / 51,925 checks | 19 / 51,925 | 0 | 0 |
| [Final D1 fixtures](../runs/20261214-120346_d1-a/tests.log) | 22 groups / 682 checks | 22 / 682 | 0 | 0 |
| Offline layout records | 22 × 3 validators | 66 | 0 | 0 |

The [initial fixture run](../runs/20261214-120346_d1-a/initial-fixtures.log) passed 21 of 22 groups. G08 originally expected instantaneous tangency between a vertex and a flat edge where contact persisted. Opposing triangle tips give independent clear, touch, clear observations. The separate horizontal coincidence test remains. All mandatory fixtures passed before capture.

- G01–G06 cover a 0.6 mm coordinated chain reaching 8.0 mm, an asymmetric four-node solution (3, 2, 5, 7), a frozen left neighbor, a seventeenth frontier piece blocking all gain before scanning, vertical separation and a distant swept collision.
- G07–G12 cover a concave pocket with ±2 mm contact, duplicate horizontals and isolated tangency, analytic disk clearance, mixed geometry, a legal 1.001 mm original gap rejected by the proxy, and off-table angles with displaced input vertices.
- G13–G18 cover containment, counts/types/regrouping/bounds, cancellation and the event cap, interruption after validation with retained state checks, a 151 mm lower bound on a 100 mm sheet and a real sheet crossing.
- Four additional groups cover a zero-cost cycle, malformed slack, 150 deterministic four-variable graphs compared with all 625 assignments each, and 80 signed NFP slices with reversed-order and collision probes. The fixture accepts up to 0.005 mm NFP boundary difference.

## Four reference captures

The frozen [B-Main input and validator manifest](../runs/20261214-111009_b-main-reference/freeze.json) matched all four files and the validator binaries. One concurrent wave of four isolated captures used two portfolio workers per input, then one existing explore/GLS worker, seed 1, default parameters and the selected variant policy. These are component starts, independent of historical two-worker improvement trajectories. No D1 calls occurred during capture.

For achieved n₀ select the shortest complete, original-valid and proxy-clear overlength strip at n₀ + 1 among returned variants, breaking ties by variant order. The independent native validator checked every improving hook at its actual used length. Strict decrease preserves the earlier sequence on equal lengths. Keep the shortest overlength prefix even if a later hook fits. The selected pose JSON preserves ordered type, angle in radians, centroid doubles, policy, variant, sequence and target. Occurrence index is stable. The companion layout exports original vertices at 12 decimals.

| Input | n₀ → target | Pieces | Variant / policy | Construction mm | Hook / selected mm | Reference crossing ms |
|---|---:|---:|---:|---:|---:|---:|
| [000048](../runs/20261214-120346_d1-a/000048-capture/result.json) | 7 → 8 | 152 | 0 / 0 | 6224.344469 | 3 / 6069.669508 | 3312.456 |
| [000329](../runs/20261214-120346_d1-a/000329-capture/result.json) | 33 → 34 | 510 | 3 / 0 | 6137.756948 | 2 / 6076.379378 | 9485.035 |
| [000071](../runs/20261214-120346_d1-a/000071-capture/result.json) | 25 → 26 | 442 | 0 / 0 | 6154.323599 | 2 / 6092.780363 | — |
| [000332](../runs/20261214-120346_d1-a/000332-capture/result.json) | 14 → 15 | 390 | 1 / 0 | 6546.178115 | 3 / 6383.505589 | — |

Times below are milliseconds. Portfolio elapsed includes input loading and preprocessing from main entry. Setup includes portfolio and strip selection. Parent elapsed includes setup plus reference search. Process wall includes startup and exports. Crossings above are timed from reference search start.

| Input | Variants run / cut | Portfolio elapsed | Setup | Reference search | Parent elapsed | Process wall |
|---|---:|---:|---:|---:|---:|---:|
| 000048 | 16 / 0 | 8648.838 | 11424.694 | 3312.585 | 14737.305 | 16506.441 |
| 000329 | 9 / 2 | 12003.405 | 12697.133 | 9485.119 | 22182.361 | 23774.698 |
| 000071 | 9 / 2 | 12009.720 | 14810.498 | 42679.645 | 57490.214 | 58778.076 |
| 000332 | 7 / 2 | 12002.764 | 12561.369 | 44929.298 | 57490.734 | 58772.460 |

The portfolio received an absolute 11,995 ms deadline. Cooperative returns exceeded 12,000 ms from entry by 3.405, 9.720 and 2.764 ms respectively on the last three rows. Pure portfolio-only elapsed is unverified. Count these as construction timing exceptions. The reference search stopped within the earlier of 45,500 ms and the 57,500 ms parent deadline with 10 ms polling reserve. No missing cases, substitutions or repeats.

| Input | Object | SHA-256 |
|---|---|---|
| 000048 | Input | `566229c85b68c36492e5fd16efbf53267b27ea95151de1f0c6a9906ca45b1f4d` |
| | Initial pose | `51bfc3b94585acaee860d423400df8b07f5eb5a1280fc2c121a77466b8b2b7eb` |
| | Selected pose | `091b3f05d18e2346fd915b5e9164e89b116d59b80b28bbc3961c57aea7c2ce2d` |
| 000329 | Input | `86e3d13cf813a626bd17684f6cf930e1c1e4725ee16a435a8b7152a417b4ae9d` |
| | Initial pose | `5e0b054059c7e10ba82d1166e4f1256963614ed23cf2c07c8c56f90809273e23` |
| | Selected pose | `4ae90dad7c6ea09579a87427ae553c1b9d42ee8dfad0eaa9d14d3be6633a3796` |
| 000071 | Input | `29ac701c008a31d996a3d420802a253090b63a6b46808cbddf28eb651deb6106` |
| | Initial pose | `294539757f141863c21e7f8bc173add93c257ffd94851c9767f101cf11e70383` |
| | Selected pose | `9ed97a13cc4daad83f3e3ab3e2c160f23f90830f600a91eb0f53309b60e18531` |
| 000332 | Input | `3a110e10df24df305a11e9743e7bce860c0ddb11452b982a3b2f9d06e1c0b205` |
| | Initial pose | `b2af0a29b322a182371896de3d0dded42496347b6ae60d65e664321ee182e562` |
| | Selected pose | `4d312a504a6c5be992825adf9480406995d06ef75153ea32a8de2660689393f7` |

## Eight matched evaluations

Paired launches ran serially in the order below. C is existing GLS. T gets one D1 attempt and the remaining GLS time. Each pair read the identical selected file with its captured policy, one worker and seed 1. Shared input reading and start certification precede the clock. All D1-specific initialization, solving, reconstruction, validation, fresh GLS initialization and hook validation share the same steady clock. D1 polls at 99 ms with a 100 ms acceptance ceiling. GLS polls at 995 ms with a 1,000 ms acceptance ceiling. There is no reset. The existing native validator cannot be interrupted mid-call. Late candidates are excluded. The original feasible incumbent survives failed attempts.

Lengths and excess are millimeters against L = 6000. T before GLS is the retained D1-only length. C starts GLS directly. The final column times an independently validated crossing from component start.

| Case | Arm | Start excess | Before GLS | Best in time | Final excess | D1 gain | GLS gain | Crossing ms |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 000048 | [C](../runs/20261214-120346_d1-a/000048-control/result.json) | 69.670 | 6069.670 | 6000.000 | 0 | — | 69.670 | 245.787 |
| 000048 | [T](../runs/20261214-120346_d1-a/000048-treatment/result.json) | 69.670 | 6029.204 | 6000.000 | 0 | 40.465 | 29.204 | 354.063 |
| 000329 | [T](../runs/20261214-120346_d1-a/000329-treatment/result.json) | 76.379 | 6076.379 | 6015.616 | 15.616 | 0 | 60.764 | — |
| 000329 | [C](../runs/20261214-120346_d1-a/000329-control/result.json) | 76.379 | 6076.379 | 6000.000 | 0 | — | 76.379 | 850.895 |
| 000071 | [C](../runs/20261214-120346_d1-a/000071-control/result.json) | 92.780 | 6092.780 | 6092.780 | 92.780 | — | 0 | — |
| 000071 | [T](../runs/20261214-120346_d1-a/000071-treatment/result.json) | 92.780 | 6092.780 | 6092.780 | 92.780 | 0 | 0 | — |
| 000332 | [T](../runs/20261214-120346_d1-a/000332-treatment/result.json) | 383.506 | 6383.224 | 6383.224 | 383.224 | 0.282 | 0 | — |
| 000332 | [C](../runs/20261214-120346_d1-a/000332-control/result.json) | 383.506 | 6383.506 | 6383.506 | 383.506 | — | 0 | — |

| Case / arm | Shared setup ms | Component ms | Process wall ms | GLS init through first hook ms | GLS validation ms | Evaluations | Iters / moves | Feasible separations / calls |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 000048 C | 46.640 | 245.817 | 399.876 | 0.629 | 94.419 | 42,838 | 63 / 190 | 2 / 2 |
| 000048 T | 64.877 | 354.094 | 635.416 | 0.923 | 62.093 | 55,824 | 63 / 246 | 1 / 1 |
| 000329 T | 138.136 | **1141.569** | 1516.100 | 4.229 | 284.225 | 192,956 | 79 / 845 | 2 / 2 |
| 000329 C | 128.542 | 850.964 | 1183.783 | 2.627 | 173.171 | 192,956 | 79 / 845 | 2 / 2 |
| 000071 C | 109.169 | 996.639 | 1290.860 | 2.272 | 0 | 270,195 | 36 / 1160 | 0 / 1 |
| 000071 T | 124.539 | 995.669 | 1312.413 | 2.991 | 0 | 299,685 | 40 / 1288 | 0 / 1 |
| 000332 T | 121.119 | 999.551 | 1481.284 | 1.472 | 0 | 190,679 | 44 / 877 | 0 / 1 |
| 000332 C | 123.825 | 995.932 | 1279.584 | 1.821 | 0 | 240,018 | 44 / 1061 | 0 / 1 |

No initialization overruns or disruptions. The 000329 treatment's sheet-length hook arrived at 988.562 ms and finished validation at 1141.527 ms. Component return exceeded budget by 141.569 ms. Its last on-time certification was 6015.616 mm at 785.802 ms. The separation counts include the late hook. Both arms used the same starting layout for GLS and performed identical evaluation and move counts there. Wall-time variation and non-interruptible validation confound causal attribution of this loss to D1. No credit for the late result.

### D1 reachability and costs

Only T invokes this model. Every row covers all selected frontier pieces, with 16 movers. All selected pieces had over 100 mm of left wall slack. B is the pre-contact lower bound. Slack is start length minus B. Frozen obstruction refers to a sheet crossing. No frozen frontier blocked every possible 0.01 mm reduction.

| Input | Frontier covered | Frozen count | Frozen right mm | B mm | Slack mm | Crossing obstruction | Graph reduction mm | Adoption |
|---|---:|---:|---:|---:|---:|---|---:|---|
| 000048 | 3/3 | 136 | 5881.026 | 5969.670 | 100.000 | None from B | 40.465110 | Yes |
| 000329 | 7/7 | 494 | 6054.222 | 6054.222 | 22.157 | Frozen | 0.008311 | Below threshold |
| 000071 | 7/7 | 426 | 6075.976 | 6075.976 | 16.804 | Frozen | 0.001014 | Below threshold |
| 000332 | 6/6 | 374 | 6382.188 | 6382.188 | 1.317 | Frozen and cap | 0.281998 | Yes |

| Input | Swept pairs | Checks | Events | Directed edges | Frozen limits | Init ms | Select ms | Geometry ms | Solve ms | Rebuild ms | Validate ms | Total ms |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 000048 | 34 | 31,730 | 1,706 | 38 | 11 | 0.6377 | 0.0655 | 0.1983 | 0.0062 | 0.0490 | 34.1213 | 35.4297 |
| 000329 | 59 | 38,598 | 1,700 | 40 | 27 | 4.8239 | 0.4267 | 0.6165 | 0.0182 | 0.3785 | — | 7.0604 |
| 000071 | 63 | 24,082 | 1,544 | 22 | 45 | 3.9297 | 0.2547 | 0.3209 | 0.0092 | 0.2314 | — | 5.3257 |
| 000332 | 58 | 37,836 | 1,826 | 40 | 21 | 2.6710 | 0.2495 | 0.4368 | 0.0115 | 0.1983 | 76.1345 | 80.2213 |

All four graph solutions verified. No ambiguous zero-spanning events were recorded. Each graph also had 16 source caps. Per-index wall slack, proposed shifts, selected IDs and hook histories are in the linked treatment records. [Accounting](../runs/20261214-120346_d1-a/accounting.json) lists actual applied shifts by zero-based occurrence, including all zeros on rejected attempts. Applied shifts ranged from 0.0051423 to 51.5539070 mm among movers on 000048 and 0.0011273 to 15.4095292 mm on 000332. Comparing the direct exports to ordered starts confirmed exact type, y, angle and frozen positions and the recorded x subtraction for every occurrence. Both adopted candidates passed original and proxy checks. The two subthreshold proposals were discarded before those checks. No proxy disagreement was observed on checked candidates. The experiment did not measure how many legal poses the conservative proxy excludes.

The [capture checks](../runs/20261214-120346_d1-a/capture-checks.json) and [component checks](../runs/20261214-120346_d1-a/component-checks.json) contain pose and layout hashes, domains and all Python, C# and native verdicts. All three confirmed the intended count for every saved initial, selected, reference-best, arm-best and adopted direct record, including identical records. The in-process native check used actual strip length. Offline overlength checks used the next whole millimeter for the temporary domain. Crossings used the actual 6000 mm sheet. All artifacts remain research records. No overlength layout was published.

## Decision

| Gate | Result |
|---|---|
| Correctness | Passed all final fixtures and independent checks |
| Execution | Failed on the late component return, plus three construction elapsed exceptions |
| Sum of max(0, T − L) | Failed. Control 476.285952 mm, treatment 491.619538 mm, treatment worse by 15.333586 mm |
| At least two material wins | Failed. Gains in input order were 0, −15.615584, 0 and +0.281998 mm against thresholds of 3.483475, 3.818969, 4.639018 and 19.175279 mm |
| At least one unmatched crossing | Failed. Control crossed twice, treatment once on a shared case |

**Close D1-A.** The largest direct gain occurred on a case control solved sooner. On the remaining three starts frozen extents alone ruled out a direct crossing. D1 could still help GLS indirectly, but the matched results supply no material win. Even removing the 000329 loss entirely would leave zero material wins and zero new crossings. Timing correction alone has no demonstrated competitive justification. This small timed sample gives no general estimate of packing quality.

For a future approval, prioritize a **D2-R directional search feasibility study**. On 000071 and 000332 the four arms spent 190,679–299,685 evaluations each without one successful separation. A useful question is whether aggregating conflict intervals along a row or column can find a better verified pose per unit time for those stalled moves. Preserve original-vector checks, account for construction and validation costs, and distinguish raster cost from GLS loss. D2-F would first need evidence of recoverable proxy-only conflicts in the reference. Neither direction was implemented or run. No D1-B, further benchmarks, production changes or S1/S2 corrections are authorized here.
