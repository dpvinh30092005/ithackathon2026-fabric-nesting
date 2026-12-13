# Phase 3 checkpoint and next decision · 13 December 2026

**Retain C2-L as the experimental C# quality control. Hold promotion.** It improves C1 by 1,483,611.13 mm² and trails B0 by 2,631,053.47 mm² and B1 by 7,255,047.99 mm². Four gains, no C1 score losses. C2-F is the best fully timed Phase 3 arm. Both fall short of B0. I recommend one local experiment, C2-G, subject to approval.

## 1 · Scope and provenance

Read-only Git inspection found `QTest1`, HEAD and local tracking ref `origin/QTest1` at `45563e1691246242f59d73e0fc2a6cdb5af4e022`. Index empty. No fetch or Git mutation. No applicable AGENTS.md found. Used the supplied plan v1.3 §§10.1–10.8, matching Downloads SHA-256 `3a7afc623df999c81b69634ea76498a36f30ff524f6d1b3430156ece1dad0d8f`, the continuation prompt, reading guide and local coding and architecture guides. Only checkpoint verification and reporting performed. No new search runs, project edits, external builds, code imports or installs.

| Pre-existing working tree | Files |
|---|---|
| Modified, 8 project files, +164/−26 | docs/AI_USAGE.md, filemap.md, experiments/csharp/bench/phase2.py and src/{Blf,Construction,Nfp,Output,Program}.cs |
| Untracked project work | docs/benchmarks/phase3-csharp/, experiments/csharp/bench/{phase3_report,pocket_profile,recovery}.py, src/{Alns,SearchState,VectorContacts}.cs and tests/SearchTests.cs |
| Unrelated, preserved | Deleted AI/skill/SmartPark-Coding-Skill-v1.0.md (580 lines), untracked AI/decisions_log/12_13/ and AI/skill/General-{Architecture-Reviewer,Coding}-Skill-v1.0.md |

C++ and frozen C1 unchanged. This report and the [ledger](revalidation.csv) and [hash inventory](SHA256SUMS.txt) are copied from the original review in runs/phase3-review-u90wtpo7. The inventory records that review's benchmark exports, run files, binaries, source and checker. Its paths refer to the original review and pre-checkpoint README. It does not establish a historic source snapshot for every assembly.

| SHA-256 subject | Value |
|---|---|
| runs/audit-fd5ae264.zip | `9d008a74faccb55314adfe8ef1a945e598afc2993038fcff616f69f811a5b30f` |
| manifest.csv, all 30 input hashes verified | `ad45082ed1e565dfb7f5cbcddefc87c8da218f933e10160a017a680df0b3b724` |
| tools/checker.py | `e5afa2b99c829dafa346cb842332ac4903a30ef11c037b1afb9f79581efb2fc0` |
| C1-R / C2-L Nesting.dll | `28017c4cc9ad86d9ebd350b564db1ba12a2246f615e4216fa5fdc6e633270461` |
| C2-A | `fceb6df24d8990d2f09de21aea508aed85ab6d5f2d1b651493e0f337b5f479aa` |
| C2-F / mixed / current Release | `e7ed51fb1c774dc3e071fe7b76539c8b4d866ef12fff13564e5385ad32420bff` |
| revalidation.csv | `ed6182614ee331c03a6c7790ee018782aeacd8fcf8306205f50c64f73ade253a` |
| SHA256SUMS.txt | `ab55832c09d51613e57872ecdf3774bece680b448acd99c9d76e453a458dcfe9` |

[Run identifiers and aggregates](../phase3-csharp/comparison.csv) map to `runs/<run>/{meta.json,binary/,out/*.json,out/*.log,rows/,paired.csv,summary.json}`. Compared exported meta, pairs and summary byte-for-byte to each run. C2-L reuses 25 rows from two runs, each other full arm reuses four. Single seed, different builds, overlapping cohorts, uncontrolled load and scheduling limit causal conclusions. Historical C++ revision fd5ae2647698e876e6db535065989b3f5433c83e, dataset 74dc598ba24ae50e4b483cc6d452a932927db66c, sampling seed 20261210.

## 2 · Saved results and timing coverage

[All 30 paired scores and counts](../phase3-csharp/full/paired-arms.csv) · [pairwise deltas](../phase3-csharp/pairwise.csv) · [per-record validation, timings and layout hashes](revalidation.csv) · [C1 reference](../phase2-csharp/README.md). WA in mm², lower wins. W/T/L against C1. Process times in seconds. Best is mean internal time_best_s, which can reflect an accepted compactness tie. Peak is maximum reported process MiB.

| Arm | Sets | WA | W/T/L | Both local | Timed | Mean / p95 / max | Best | Peak |
|---|---:|---:|---|---|---|---|---:|---:|
| C1-R repeat | 531 | 67,001,015.78 | 0/30/0 | 30/30 | 30 | 57.271 / 57.417 / 57.438 | 4.551 | 98.22 |
| C2-L lns | 535 | 65,517,404.66 | 4/26/0 | 30/30 | 6 | unavailable | 8.375 | 109.11 |
| C2-A adaptive | 534 | 65,851,192.68 | 3/27/0 | 30/30 | 30 | 57.351 / 57.894 / 57.898 | 7.109 | 126.21 |
| C2-F fidelity | 533 | 65,736,328.84 | 2/28/0 | 30/30 | 30 | 57.322 / 57.455 / 57.460 | 6.522 | 128.91 |

B0 543 / 62,886,351.18 (10.65 s mean), B1 553 / 58,262,356.66 (57.58 s mean), C1 531 / 67,001,015.78 are archived controls. C2-L scores 1/20/9 against B0 and 0/14/16 against B1. B0 and C1 construction times are separate from full-budget searches. C2-A loses 333,788.03 to L (1/27/2). F loses 218,924.19 to L (1/26/3) but beats A by 114,863.84 despite one fewer set. Deltas use unrounded totals.

All changes from C1 are +1 set per listed file. The other 24 files tie across the four arms.

| set suffix | 000065 | 000071 | 000332 | 000352 | 000549 | 000787 |
|---|---:|---:|---:|---:|---:|---:|
| C2-L | 13 | 25 | 14 | 37 | 8 | 15 |
| C2-A | 13 | 24 | 13 | 37 | 8 | 16 |
| C2-F | 13 | 24 | 13 | 36 | 9 | 15 |

**Timeouts** — 0 observed across 96 timed full rows and 20 timed screen rows, including reuse. 24 C2-L cases have unknown exit and timeout status. The six observed L times average 57.4155 s. Interrupted-run recovery retained outputs without external records. [recovery.py](../../../experiments/csharp/bench/recovery.py) initializes timeout=False even with missing times. The review ledger preserves null times and corrects interpretation to unknown. Scores are conditional on saved layouts. No suite runtime or timeout clearance for L. If separately approved, time only the 24 missing inputs in six batches of four with the archived L runtime bundle and identical arguments. Store new execution IDs, hashes, exit, wall, n, WA and layout differences separately. Never backfill historical times. Require a fully timed paired control at promotion.

[Four diagnostics](../phase3-csharp/diagnostic/paired-arms.csv) — L, repeat and A each 53 / 9,487,213.73. F achieved 54 / 8,731,245.28, entirely on 549. Its full run is complete. [Mixed screen](../phase3-csharp/contrast/paired-arms.csv) — C2-M is labeled C2-A2, phase adaptive-mix. 67 / 8,847,941.90, 4/4 valid, mean/p95/max 57.4195/57.4263/57.427 s, mean best 24.498 s. It beat A by 265,822.65 (1/3/0) but lost to L by 67,965.38 (1/2/1). The [predeclared gate](../phase3-csharp/README.md) required both wins. No mixed 30 authorized or run. No missing eligible search cases.

### Work profile and attribution

[Operator table](../phase3-csharp/operators.csv) and full paired files. Construction columns show per-file means. Preprocessing and placement are elapsed s. Clip/NFP/collision are accumulated worker s. Last columns are repair. Timers can overlap, so do not add them to wall time.

| Arm | Prep / placement | Clip / NFP / collision | Candidates / checks | Repair attempts total | Repair clip s/file / checks per file | Clip / summed operator time |
|---|---|---|---|---:|---|---:|
| R | .210 / 55.506 | 72.597 / 3.125 / 21.057 | 210211 / 870133 | — | — | — |
| L | .224 / 7.394 | 8.340 / 2.955 / 1.822 | 12737 / 55342 | 2268 | 86.975 / 43584 | 90.56% |
| A | .215 / 6.896 | 7.813 / 2.779 / 1.649 | 12865 / 56006 | 2026 | 84.296 / 96281 | 86.66% |
| F | .197 / 7.335 | 8.261 / 2.984 / 1.807 | 12395 / 52980 | 1839 | 82.102 / 81518 | 85.29% |

- L published four best-fit gains, two cluster 20%, one cluster 5%, one frontier 10%. A published two cluster 20% best fit and one frontier 20% BLF. F published two cluster 20% best fit. Partial improvements L/A/F 206/186/205. A's regret-2 took 613 attempts and 888.54 worker s without a direct gain. Indirect effects remain open. Keep existing policies.
- A refinement found 50 fits on the initial four without a set gain, 309/3,911 on all 30. F found 335/3,527 refined fits and 13/1,601 contact fits. File 549 had zero accepted contact fits. File 65 had two, with no proof either enabled publication. The separate direct_contacts field is from Eject. To isolate contact later, toggle only that fallback in one build, with the same refinement, independent contact RNG stream and paired starts on 549, 65 and two ties. Record accepted ancestry through publication.
- A/F repair NFP misses per request were 130,539/137,058,641 and 133,343/126,947,954. L lacks equivalent counters. Candidate enumeration time, complete blocker throughput, rebuild time and repair narrow-phase seconds are unisolated. [C1 pocket estimates](../phase3-csharp/c1-pocket-profile.csv) show median spare area of 5.40 sets and 0–8 probe-center components. Neither area nor a failed search proves feasibility or infeasibility.

## 3 · Checks and implementation evidence

**Executed** from experiments/csharp, `dotnet test tests/Nesting.Tests.csproj -c Release --no-restore` built Release net8.0 and passed 47, failed 0, skipped 0, reported duration 1 s, VSTest 17.11.2. Executed an inline read-only Python check from repo root (exact invocation in appendix). Each saved byte stream went through its own run’s `Nesting.exe --validate <input> <output>` and `tools.checker.check`. Both passed 140/140 records (120 full and 20 screens, including reuse). Counts matched and WA differed by less than 0.01 from the stored value. No dropped failures. No demonstration checker, authoritative checker, timing replay, new solver benchmarks or upstream tests executed. C1-R score parity and current shared-path tests support regression confidence. They cannot establish byte-identical C1 behavior on the latest DLL.

Line anchors below refer to the hashed working tree under [experiments/csharp](../../../experiments/csharp/).

| Behavior | Implementation and executable checks |
|---|---|
| Budget and construction | src/Program.cs 32–55,67–85 → Construction.cs 75,146,178,205,212 → Blf.cs 29,87,100 and Nfp.cs 98,199. GeometryTests.cs 13–35,61,77 checks transformations, bound, deadline and pinned parse. ConstructionTests.cs 27–80,122 covers exact edge/angle, line, pocket, >400, cancellation and NFP. |
| Target and rollback | SearchState.cs 55–69 checks (n+1)q, 70–118 clones poses and counts, lazily reconstructs index after removal, 146–166 stores, maps blockers and restores failed moves. Blf.cs 160–182 uses original pose, grid and TooClose. SearchTests.cs 24,49,63,76,88 exercises invalidation, rollback, publish, IDs and cancellation. |
| Repair and validation | Alns.cs 27,43,53,76,105,163–257 → SearchState.Contact 120 → VectorContacts.Translations. SearchTests.cs 99,112,132,143,154 covers extra angles, exact-gap circle, oblique mixed shapes, subgrid poses and mixed workers. Output.cs 64,81 → Validator.cs 11,55,97 checks serialized bytes before staged replacement. ValidationTests.cs 17,24,39,50,61,73,106,119 covers gap, complete sets, containment, refit, all-pairs parity, expired staging and competing writers. |

**Constraint contract.** The written competition specification (02 - Đề thi IT Hackathon 2026.docx) remains provisional. Fixed sheet, zero edge margin, 1 mm between pieces, arbitrary proper rotations, no reflection, scaling or reordering. Preserve original polygon vertices and analytic circle centers/radii. Search proxies (0.0001 mm grid and 1.003 mm conservative spacing) cannot certify output. Refit submitted F12 coordinates, check with 10⁻⁶ mm tolerance, exact quantities, no artificial count cap. WA = sheet area − n × set area. Penalize invalids/timeouts by full sheet. Retain last valid complete checkpoint through rejected writes and cancellation.

## 4 · Research and source fit

Read-only inspection of upstream files. No code copied into the project. Links pin implementations independently of paper versions.

| Reference | Verified claim and implementation | Fit and limits |
|---|---|---|
| [Sparrow v4 §§4–11](https://arxiv.org/html/2509.13329v4) | Separates colliding layouts using multiple move orders and penalties, perturbs and compresses strip solutions. [Sparrow 0.3.0](https://github.com/JeroenGar/sparrow/blob/6186a79ecc33ba74a4b559b74eb68910c830e073/Cargo.toml#L5-L35) at `6186a79ecc33ba74a4b559b74eb68910c830e073`, [MIT, © 2025 Jeroen Gardeyn, KU Leuven](https://github.com/JeroenGar/sparrow/blob/6186a79ecc33ba74a4b559b74eb68910c830e073/LICENSE). | Compare fixed-demand separation externally first. Strip length, proxy loss and approximate contacts cannot certify WA. |
| [Jagua v4 §§3–10](https://arxiv.org/html/2508.08341v4) | Paper describes quadtree and surrogates. Inspected [jagua-rs 2.0.0](https://github.com/JeroenGar/jagua-rs/blob/8a2c6555f22b607c2767f1b92018c64fe6619362/jagua-rs/Cargo.toml#L1-L37) at `8a2c6555f22b607c2767f1b92018c64fe6619362`, [MPL-2.0](https://github.com/JeroenGar/jagua-rs/blob/8a2c6555f22b607c2767f1b92018c64fe6619362/LICENSE), uses a [flat box index](https://github.com/JeroenGar/jagua-rs/blob/8a2c6555f22b607c2767f1b92018c64fe6619362/jagua-rs/src/collision_detection/hazard_index.rs#L7-L46). | Candidate test and blocker collection. Does not generate Boolean free regions or automatically remove the dominant Clipper cost. |
| [GeoNest v1, method and Table 4](https://arxiv.org/html/2609.38863v1) | Failed poses identify blockers with other items held fixed. Circular knapsack utilization rises from 78.74% generic to 79.03% failure-aware random and 79.10% fixed score. | Separate action generation from ranking. Proportional demand and rectangular sheets need their own tests. No learned policy. |
| [Rasterized coordinate descent v2 §§2–4,6](https://arxiv.org/html/2104.04525v2) | Runs in both axes compress raster NFPs. Alternating line search uses corner-based pruning. | Separate representation speed from directional search. Arbitrary continuous transforms and exact gaps still need vector recovery. |
| [Wang, Xu and Yang, DOI 10.1016/j.ejor.2026.06.039](https://www.sciencedirect.com/science/article/pii/S0377221726005941) | Publisher abstract and section overview support decomposition, reassignment/complement and adaptive area thresholds. Full §§3–5 unverified. | Optional initial geometry-driven size policy. Multiple bins and restricted orientations do not transfer directly. |

For the latter three I could not verify an author code release, commit, code license, dependency graph, entry points, tests or build. Treat as concept studies only. A paper license does not authorize code reuse.

### Sparrow executable feasibility

- [CLI main](https://github.com/JeroenGar/sparrow/blob/6186a79ecc33ba74a4b559b74eb68910c830e073/cli/src/main.rs#L15) → [import and dispatch](https://github.com/JeroenGar/sparrow/blob/6186a79ecc33ba74a4b559b74eb68910c830e073/cli/src/cli.rs#L82-L117) → [optimize](https://github.com/JeroenGar/sparrow/blob/6186a79ecc33ba74a4b559b74eb68910c830e073/src/optimizer/mod.rs#L19-L49) → [explore](https://github.com/JeroenGar/sparrow/blob/6186a79ecc33ba74a4b559b74eb68910c830e073/src/optimizer/explore.rs#L23) and [compress](https://github.com/JeroenGar/sparrow/blob/6186a79ecc33ba74a4b559b74eb68910c830e073/src/optimizer/compress.rs#L64-L75). For E0 bypass width-changing stages. A separate executable would call public [Separator::new and separate](https://github.com/JeroenGar/sparrow/blob/6186a79ecc33ba74a4b559b74eb68910c830e073/src/optimizer/separator.rs#L41-L99) with a fixed SPProblem. Workers clone state in a Rayon pool. Poll Terminator and enforce an outer watchdog. A least-loss snapshot can still be infeasible.
- [move_items](https://github.com/JeroenGar/sparrow/blob/6186a79ecc33ba74a4b559b74eb68910c830e073/src/optimizer/worker.rs#L34-L74) shuffles colliders → [sampling](https://github.com/JeroenGar/sparrow/blob/6186a79ecc33ba74a4b559b74eb68910c830e073/src/sample/search.rs#L20) → [refine_coord_desc](https://github.com/JeroenGar/sparrow/blob/6186a79ecc33ba74a4b559b74eb68910c830e073/src/sample/coord_descent.rs#L24) → [evaluate_sample](https://github.com/JeroenGar/sparrow/blob/6186a79ecc33ba74a4b559b74eb68910c830e073/src/eval/sep_evaluator.rs#L51). Self-filtered, bounded surrogate and polygon evaluation can stop early. [CollisionTracker](https://github.com/JeroenGar/sparrow/blob/6186a79ecc33ba74a4b559b74eb68910c830e073/src/quantify/tracker.rs#L86-L156) updates weighted item and boundary losses with [f32 proxy](https://github.com/JeroenGar/sparrow/blob/6186a79ecc33ba74a4b559b74eb68910c830e073/src/quantify/overlap_proxy.rs#L8). Early-stopped samples cannot supply complete blocker sets.
- Local [gls.cpp](../../../solver/src/opt/gls.cpp) 47,99,143,170–173 already refines, samples and separates. [state.cpp](../../../solver/src/opt/state.cpp) 182,191,207–220,268 maintains overlap proxies and weights. [explore.cpp](../../../solver/src/opt/explore.cpp) 27,57,124,164,202,342 handles disruption, shrink and improvement. Existing vector descent stays a control. C# LNS instead keeps valid partial layouts and missing quantities. Test whether temporarily overlapping **all** required instances helps close that deficit.
- Rust 1.90, edition 2024, exact jagua-rs =2.0.0 with spp, rand, Rayon, ordered-float and [CLI dependencies](https://github.com/JeroenGar/sparrow/blob/6186a79ecc33ba74a4b559b74eb68910c830e073/cli/Cargo.toml). [simulate_optimization](https://github.com/JeroenGar/sparrow/blob/6186a79ecc33ba74a4b559b74eb68910c830e073/tests/tests.rs#L30) and [CI](https://github.com/JeroenGar/sparrow/blob/6186a79ecc33ba74a4b559b74eb68910c830e073/.github/workflows/rust_ci.yml#L27-L44) cover workspace tests and optional SIMD. No committed Sparrow lock found in inspected tree. Build portability and runtime remain untested.

### Jagua geometry and adapter contract

- [Tag v2.0.0](https://github.com/JeroenGar/jagua-rs/tree/783a1f27171c3ee64c0ac7282d961ff210bb97ee) differs from [inspected revision](https://github.com/JeroenGar/jagua-rs/compare/783a1f27171c3ee64c0ac7282d961ff210bb97ee...8a2c6555f22b607c2767f1b92018c64fe6619362) in workspace and bin-packing files. [Registry checksum](https://crates.io/api/v1/crates/jagua-rs/2.0.0) `bd9a7090b532d11d6e6a7ef3ad50646848b3a59025dc7970f2a77c38dcd743fd`. No crate downloaded for byte comparison. Rust 1.90, serde, slotmap, geo/geo-types, Rayon and supporting crates. [Locked CI](https://github.com/JeroenGar/jagua-rs/blob/8a2c6555f22b607c2767f1b92018c64fe6619362/.github/workflows/rust.yml#L37-L41) and [closed-slit rounding test](https://github.com/JeroenGar/jagua-rs/blob/8a2c6555f22b607c2767f1b92018c64fe6619362/jagua-rs/src/geometry/tests.rs#L216) are relevant to narrow gaps.
- HazardIndex uses x-min ordered f32 arrays and x-max summaries per 64 boxes. Inserts and removals shift data. [Layout](https://github.com/JeroenGar/jagua-rs/blob/8a2c6555f22b607c2767f1b92018c64fe6619362/jagua-rs/src/entities/layout.rs#L60-L110) keys need a stable slot mapping across updates. [CD engine](https://github.com/JeroenGar/jagua-rs/blob/8a2c6555f22b607c2767f1b92018c64fe6619362/jagua-rs/src/collision_detection/cd_engine.rs#L81-L145) registers, removes, saves and restores. [detect vs collect](https://github.com/JeroenGar/jagua-rs/blob/8a2c6555f22b607c2767f1b92018c64fe6619362/jagua-rs/src/collision_detection/cd_engine.rs#L191-L370) distinguishes any conflict from all. Use collect_poly_collisions without early termination, separate container violations, omit self and resolve unique IDs. [Surrogate poles](https://github.com/JeroenGar/jagua-rs/blob/8a2c6555f22b607c2767f1b92018c64fe6619362/jagua-rs/src/geometry/fail_fast/sp_surrogate.rs#L47-L85) can prioritize checks. Compare the C# SpatialIndex.Nearby → AABB → Validator.TooClose path with all-pairs truth. Measure mutation, exact fallback, IPC/FFI and cancellation separately.
- For E0, [set demand](https://github.com/JeroenGar/jagua-rs/blob/8a2c6555f22b607c2767f1b92018c64fe6619362/jagua-rs/src/probs/spp/io/ext_repr.rs#L7-L30) to checked (n+1)q[i], actually place every stable instance, verify multiplicities on return. Use [Continuous and empty reflection_axes](https://github.com/JeroenGar/jagua-rs/blob/8a2c6555f22b607c2767f1b92018c64fe6619362/jagua-rs/src/io/ext_repr.rs#L21-L49). [Import](https://github.com/JeroenGar/jagua-rs/blob/8a2c6555f22b607c2767f1b92018c64fe6619362/jagua-rs/src/probs/spp/io/import.rs#L12-L71) derives an initial width. Explicitly [set and hold width](https://github.com/JeroenGar/jagua-rs/blob/8a2c6555f22b607c2767f1b92018c64fe6619362/jagua-rs/src/probs/spp/entities/problem.rs#L34-L78).
- With [built-in separation 1](https://github.com/JeroenGar/jagua-rs/blob/8a2c6555f22b607c2767f1b92018c64fe6619362/jagua-rs/src/io/import.rs#L48-L98), items inflate 0.5 and the [strip deflates](https://github.com/JeroenGar/jagua-rs/blob/8a2c6555f22b607c2767f1b92018c64fe6619362/jagua-rs/src/probs/spp/entities/strip.rs#L40-L54) 0.5 on every side. Thus raw dimensions **(L+2, W+2) mm**, original poses shifted by **(+1,+1)**. At the left edge 1−0.5 = 0.5 meets the deflated wall. Expanding by only 1 mm total would lose legal fits. Never apply a second dilation. This derivation needs edge, corner, slit, rotated and exact-gap round trips before use.
- Undo [import centering](https://github.com/JeroenGar/jagua-rs/blob/8a2c6555f22b607c2767f1b92018c64fe6619362/jagua-rs/src/io/import.rs#L309-L330), unit conversion and frame shift once. Reconstruct original ordered vertices in double precision. No analytic circle in [ExtShape](https://github.com/JeroenGar/jagua-rs/blob/8a2c6555f22b607c2767f1b92018c64fe6619362/jagua-rs/src/io/ext_repr.rs#L108). Bound a circumscribed m-gon’s excess by r(sec(π/m)−1), retain true circles for exact fallback. Proxies, offsets, f32 and simplification can lose fits. Disable optional simplification, reject unsafe results, keep the incumbent on any error. Count startup, conversion, child shutdown, validation and atomic publication under one budget.

**Permission boundary.** Prior AI, existing source and Clipper2 1.5.4 approvals remain in place. Any new external build, adapter, vendoring, native integration or distribution needs separate scope and organizer clearance. Preserve copyright, licenses, attribution and AI log. Review MPL covered-file/source distribution obligations and all transitives. Pin commits, crate checksums, lockfile, toolchain, features, target and binary hashes, package offline and test without runtime network. Never follow floating main. Review upstream diffs, rerun parity and reapprove any pin change.

## 5 · Decision matrix, all future work subject to approval

| Slice | Question and comparison | Decision |
|---|---|---|
| **C2-G** | Can a failed insertion guide a smaller useful removal? Compare C2-L, identical generated actions with random selection, and deterministic ranking. | First local test. Strongest published operator is cluster + best fit. Clipping dominates observed repair cost. Avoid additional feasible-region builds during selection. |
| E0 | Can upstream separation finish the same fixed n+1 task from identical partial starts? Compare external Sparrow with C2-L and existing C++ GLS under equal whole-process budgets. | First external option once permission, geometry parity and offline build pass. Use two workers total, no nested oversubscription. |
| F / E2 | Replay identical poses and add/remove/query traces through existing C# and isolated Jagua, then consider independent C# acceleration. Compare all blockers and early-exit feasibility separately. | F first only if point queries prove expensive. Require exact-fallback parity, measured end-to-end benefit after marshaling and mutation before native/FFI. E2 changes only backend under one unchanged optimizer. Keep NFP contacts. |
| E1 | Fixed-target separation with weighted pair/edge violations, bounded moves of colliders and current vector checks. | Only if E0 or profiling shows a gap beyond existing C++ GLS. Isolate infeasible state, never publish it. |
| 4A → 4B → 4C | Compare double scanline runs vs bitsets on fixed traces, then isolated horizontal/vertical descent against construction and vector descent, finally optional raster-assisted repair against best accepted controls. | Later. Preserve disconnected runs, clip negative and terminal rows, test word carry, use occupancy counts or dirty rebuild on overlapping removals. Bound memory, rotate original shapes before conservative cell coverage, account for gap once. Test 4→1 mm and local 0.5/0.25 mm, restore narrow contacts with vectors. |
| C2-H | Compare geometry-selected perturbation size against static cluster/best fit, same repair. | Optional after full methodology review. No operator removal or default changes. |

### Approval request · C2-G screen only

**Existing capability.** [Alns.cs 121–161,163–208](../../../experiments/csharp/src/Alns.cs) already offers lns-eject. On selected nonfresh steps it samples up to 64 edge-aligned poses for a randomly weighted large missing type, chooses low blocker area, removes blockers and tries restoration before normal repair. No archived C2-E run found. That path changes both target selection and insertion. It does not isolate the value of ranking after an observed failed probe.

**Proposed change.** Keep the C2-L schedule. In the new modes only, record the first failed greedy slot on a retained partial state. When the next scheduled cluster + best-fit step uses that same state and the slot remains missing, replace only that destroy choice. Otherwise use standard C2-L. No learned policy, extra rotation bank, new NFP cache, forced insertion or change to publication.

1. Worker owns a failure slot paired with its exact current/best state. Reset on new target, rejected ancestry or rollback to a state without evidence. Never associate a probe with an unrelated clone. Regenerate actions against the actual pre-destroy poses, since later inserts can add blockers.
2. Reuse Eject's edge-anchor geometry in the new path without altering its legacy draw order. At most 16 candidate poses from the existing bank, seeded separately per worker and step. Sheet-check first, then SearchState.Blockers, distinct sorted occupied slot IDs. Skip empty actions, deduplicate equal victim lists, bound victims by the scheduled cluster count. Fall back to ordinary cluster if none. No Boolean rebuild per candidate. Poll the common deadline and token throughout.
3. Compare uniform choice and lexicographic rank by removed area, victim count, then stable IDs, on identical action lists for identical states. Use separate selection RNG so the proposal stream is unchanged. On divergent trajectories compare fixed trace replay separately. Remove each victim once on the existing worker clone. Run unchanged best fit with retained pieces fixed. For each type, missing after destroy equals prior missing + distinct victims of that type. Decrement only on successful Insert. Do not double-count the failed slot. Require all counts zero and validated bytes before publishing.
4. Report first improved n separately from last checkpoint. Count eligible failures, generated poses, distinct actions, selected victims, empty fallbacks, probe and feasible rates, blocker precision/recall, rebuild and selection time, peak memory, full gains and partial progress. Distinguish direct vs inherited improvements. Metrics stay local to new modes.

**Proposed interfaces and inventory** under experiments/csharp. These are design signatures only.

| Add / modify / retain | Responsibility and contract |
|---|---|
| Add src/FailureDestroy.cs | Internal Candidate(int[] Victims, double Area), Generate(SearchState state, RepairSpace space, int failedSlot, int cap, Random proposals, Deadline end, CancellationToken token) → Candidate[], Select(Candidate[] actions, Random? uniform) → int[]. Null RNG ranks deterministically. Empty result signals fallback. Worker-owned arrays and no state mutation beyond derived index population. |
| Modify src/Alns.cs | Opt-in FailureMode { Off, Uniform, Ranked } default Off in Run. Repair reports first failed slot or null. Keep state/evidence together on acceptance, best reset and target refresh. Reuse Destroy, Repair and Metrics. No change to Eject or existing modes' RNG streams. |
| Modify src/Program.cs, bench/phase2.py, bench/phase3_report.py | Explicit lns-failure-random and lns-failure-ranked dispatch and labels, new metrics and separate attribution for replaced cluster steps. Use existing --contrast, no new runner. |
| Add tests/FailureDestroyTests.cs | Synthetic fixtures and deterministic trace replay. Record experimental provenance in docs/AI_USAGE.md and filemap.md only with implementation. |
| Retain unchanged | SearchState.cs, Blf.cs, SpatialIndex.cs, Nfp.cs, VectorContacts.cs, Construction.cs, Output.cs, Validator.cs, existing tests, recovery.py, all reference code and evidence. No deletions, dependencies or project-file changes planned. |

**Call paths and regression ownership** (test suites own checks).

| Path | Risk and mitigation | Test owner and expected result |
|---|---|---|
| Runner → Program 32–55,67–85 → Construction → RepairSpace | Flag leakage or time drift. Opt-in only, preserve caps and seed. | GeometryTests / ConstructionTests and CLI smoke. Same default C1, exact-fit n=1 WA=0, arbitrary rotation, no cap. |
| Alns.Run 163–208 → Destroy 27 / First 43 / Repair 53 | Lost failure or random drift. Pair slot with retained state, no draws in Off mode. | FailureDestroyTests / SearchTests. Stale slots ignored, same trace gives same proposals, no action returns original cluster. Repeat, restart, eject, adaptive, mix and fidelity stay isolated. |
| Generate → SearchState 87,154 → Blf 166–181 → SpatialIndex 16 → TooClose 97 | Missed containment, duplicates or edge false positive. Check sheet separately and compare complete sets against brute force. | FailureDestroyTests / ValidationTests. Exact gap free, 0.999 mm blocked, boundary touch legal, out-of-sheet rejected, mixed circles and concave pockets match all pairs. |
| Select → Clone 70 → Remove 103 → Probe 111 → Insert/Store 114,146 | Stale grid, duplicate victims or wrong q. Clone-only mutation and deduplication. | SearchTests / FailureDestroyTests. Two overlapping blocker lists charge shared ID once per action, lower area wins, multi-quantity counts reconcile, cancellation preserves parent. |
| Run 209–255 → Output.TryPublish 64 → Validator.Check 11 → Replace 81 | Stale target, partial output, write failure. Existing lock, byte checks and previous snapshot stay intact. | ValidationTests / SearchTests. No publication on partial repair, failed staging, expired deadline or interrupted write. Competing workers cannot regress n. |
| Metrics 257 → phase2.py 104–163 → phase3_report.py 27–88 | Misattributed arm or hidden missing times. New labels and signed deltas, verify raw records. | Harness review with fixture rows. Invalid/timeout gets full WA, unknown remains null, all rows included. |

**Predeclared limits.** First run Release regressions and fixed synthetic traces with every query and count checked. Stop for any discrepancy. Then one four-file contrast screen using existing L/A contrast selection (787, 401, 71, 332, covering wins, loss and tie), benchmark selection only. Compare Off, Uniform and Ranked on one build, 12 executions total. This fresh Off control is proposed only for the new experiment. No reruns of the old benchmark for this report.

Use QuangE16, archived Ryzen 7 7735HS configuration, four concurrent processes, two workers per solver, seed 1, same manifest and local checkers. Runner pattern `python -B experiments/csharp/bench/phase2.py --phase <mode> --time 60 --contrast <L-run>/paired.csv <A-run>/paired.csv`. Solver uses `<input> <output> --time 60 --threads 2 --seed 1 --phase <mode>`. Construction ceiling 12 s, search cutoff 57 s, final validation and shutdown inside budget. Record whole process including startup, enforce external timeout 120 s, stop promotion above 110 s.

Require zero invalids, timeouts, missing timings or regression failures. Require at least one actual replacement and a complete-set gain, lower summed WA than matched L and no higher WA than Uniform to justify ranked follow-up. A tie with Uniform gives no evidence for ranking. If Uniform alone wins, review generation separately. Stop at screen regardless. No automatic retuning. Rollback by selecting lns with Off and keeping archived binaries and data intact.

Only after further approval, compare the selected candidate on all 30, give per-file deltas, control for process costs and require lower penalized WA or equal WA within 0.01 with faster runtime, with all safety gates met. Review any individual losses. Use disjoint 200 only after tuning freezes. Keep B0/B1/C1/C2-L and the best accepted candidate. Official checker, competition packaging and execution environment remain unresolved. No judge-facing promotion, commit recommendation or Phase 4 start.

<details>
<summary>Appendix · verification invocation executed from the repository root (local dependency path replaced with a placeholder)</summary>

```powershell
$env:PYTHONPATH='<existing local Python checker dependency directory>'
@'
import csv,hashlib,io,json,sys,subprocess,tempfile,zipfile,concurrent.futures
from pathlib import Path
sys.path.insert(0,"tools")
from checker import check
base=Path("docs/benchmarks/phase3-csharp")
dest=Path(tempfile.mkdtemp(prefix="phase3-review-",dir="runs"))
print(dest,flush=True)
sha=lambda b:hashlib.sha256(b).hexdigest()
def read(p): return list(csv.DictReader(p.open(encoding="utf-8",newline="")))
archive=Path("runs/audit-fd5ae264.zip")
assert sha(archive.read_bytes())=="9d008a74faccb55314adfe8ef1a945e598afc2993038fcff616f69f811a5b30f"
with zipfile.ZipFile(archive) as z, tempfile.TemporaryDirectory() as tmp:
 man=z.read("manifest.csv")
 assert sha(man)=="ad45082ed1e565dfb7f5cbcddefc87c8da218f933e10160a017a680df0b3b724"
 dataset={}
 for row in csv.DictReader(io.StringIO(man.decode())):
  f=row["file"]; b=z.read("dataset/train/"+f)
  assert sha(b)==row["sha256"]
  (Path(tmp)/f).write_bytes(b)
  dataset[f]=json.loads(b)
 assert len(dataset)==30
 tasks=[]; files=[]; builds={}
 for run in read(base/"comparison.csv"):
  source=Path("runs")/run["run"]; copy=base/run["cohort"]/run["mode"]
  meta=json.loads((source/"meta.json").read_bytes())
  exe=source/"binary/Nesting.exe"
  assert sha(exe.with_suffix(".dll").read_bytes())==meta["assembly_sha256"]
  assert sha(Path("tools/checker.py").read_bytes())==meta["checker_sha256"]
  assert sha(man)==meta["manifest_sha256"]
  assert meta["solver_args"][:6]==["--time","60","--threads","2","--seed","1"] and meta["jobs"]==4 and meta["timeout_s"]==120
  for name in ["paired.csv","summary.json","meta.json"]:
   assert (source/name).read_bytes()==(copy/name).read_bytes()
  rows=read(source/"paired.csv")
  assert len(rows)==int(run["files"])
  if len(rows)==30: assert set(r["file"] for r in rows)==set(dataset)
  print(source.name,meta["solver_args"][-1],meta["host"],meta["assembly_sha256"][:12],flush=True)
  for r in rows:
   f=r["file"];out=source/"out"/f
   assert out.with_suffix(".log").is_file()
   tasks.append((run["mode"],run["cohort"],exe,out,r))
  files.extend([source/n for n in ("meta.json","paired.csv","summary.json")])
  files.extend((source/"binary").glob("*"))
  files.extend((source/"out").glob("*"))
  files.extend((source/"rows").glob("*"))
 def validate(task):
  mode,cohort,exe,out,r=task
  f=out.name; data=out.read_bytes()
  x=check(dataset[f],json.loads(data))
  p=subprocess.run([str(exe),"--validate",str(Path(tmp)/f),str(out)],capture_output=True,timeout=110)
  y=json.loads(p.stdout)
  assert p.returncode==0 and x["valid"] and y["valid"] and x["n"]==y["n"]==int(r["n"]) and abs(float(r["WA"])-x["WA"])<0.01 and abs(y["WA"]-x["WA"])<0.01, (mode,f)
  return dict(mode=mode,cohort=cohort,file=f,n=x["n"],WA=x["WA"],python_valid=x["valid"],vector_valid=y["valid"],external_s=r["time_s"],timeout=r["timeout"] if r["time_s"] else "unknown",assembly_sha256=sha(exe.with_suffix(".dll").read_bytes()),layout_sha256=sha(data))
 with concurrent.futures.ThreadPoolExecutor(4) as pool:
  results=list(pool.map(validate,tasks))
 with (dest/"revalidation.csv").open("w",newline="") as stream:
  w=csv.DictWriter(stream,fieldnames=results[0].keys());w.writeheader();w.writerows(results)
 files.extend(p for p in Path("experiments/csharp").rglob("*") if p.is_file() and not set(p.parts)&{"obj","bin","TestResults","__pycache__"})
 files.extend(p for p in base.rglob("*") if p.is_file())
 files.extend([archive,Path("tools/checker.py"),Path("tools/bench.py"),dest/"revalidation.csv"])
 (dest/"SHA256SUMS.txt").write_text("".join(sha(p.read_bytes())+"  "+p.as_posix()+"\n" for p in sorted(set(files))))
 print("verified records",len(results),"missing external timers",sum(not r["external_s"] for r in results),"manifest",sha((dest/"SHA256SUMS.txt").read_bytes()))
'@ | python -B -
```

</details>
