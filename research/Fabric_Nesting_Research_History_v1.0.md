# Fabric Nesting Research History

**Version 1.0 · Drafted 15 December 2026 · Consolidated 17 December 2026**

[Implementation Plan v1.5](../AI/decisions_log/12_15/Fabric_Nesting_Implementation_Plan_v1.5.md) · [D3-L0 record](lookahead.md) · [Historical v1.4](../AI/decisions_log/12_14/Fabric_Nesting_Implementation_Plan_v1.4.md) · [Historical v1.3](../AI/decisions_log/12_13/Fabric_Nesting_Implementation_Plan_v1.3.md)

## 1. Document control and purpose

This catalog preserves 49 investigation and decision records, including controls and proposals. It explains what was tried, what failed, which controls still matter and what could justify review. QTest1 at consolidation is `8081cb6b6950b04d6d4ce9c06e4231d6f5fcc5f9` plus the nine pending L0 paths identified by [preflight](../runs/20261215_d3-l0-c/preflight.json). Subsequent documentation edits leave the tested code unchanged. No checkpoint is authorized here.

**An intermediate failure does not invalidate an entire research direction.** Preserve the actual verdict. Separately assess whether another stage requires the capability, could compensate for the observed limitation, or could reuse the mathematical formulation, geometry, state management or fixtures to improve performance, accuracy or reliability. Require a specific partner, measurable hypothesis, bounded comparison and separate approval. Close an independent inferior substitute when a stronger implementation already covers it and no credible enabling or complementary role remains. Preserve its evidence.

## 2. Dispositions and evidence

| Disposition | Decision rule |
|---|---|
| PROMOTED | Satisfied acceptance for the named role, such as inclusion in the local baseline. No judge qualification is implied. |
| CONTINUE AS FOUNDATION | An identified dependent stage needs an enabling capability despite limited standalone results. |
| RETAIN AS COMPLEMENTARY MECHANISM | A named partner can address an observed weakness. Verify the interaction separately. |
| PRESERVE REUSABLE COMPONENTS | Keep specified tools, mathematics or tests without promoting a failed policy. |
| COMPLETED — RESEARCH EVIDENCE | The investigation supplied useful information and ends here. |
| DEFERRED | Evidence, priority or permission is insufficient. |
| CLOSED | End the tested mechanism or reject entry to a dependent checkpoint. |
| SUPERSEDED | A stronger accepted implementation or strategy replaces this role. |

**How to read a record.** Each ID inherits the date, branch or snapshot, source, protocol and evidence references of its key in §3 and the applicable ledger in §4, subject to explicit exceptions. WA is in mm², length in mm and time in seconds unless otherwise labeled. The recorded decision concerns the configuration named. The analysis separates limitations, reusable assets, consumers and reopening conditions. The final line records disposition and promotion.

| Evidence code | Verification status and sufficiency |
|---|---|
| M | Saved measures or logs inspected and key arithmetic or artifacts independently checked. Sufficient for the stated local outcome only. |
| S | Inspected implementation or source contract. Sufficient for implementation facts. |
| H | Historical report or agent account. Sufficient to retain the reported disposition and avoid duplication. Measurements lack independent confirmation beyond any named M checks. |
| P | Planning or decision evidence. Sufficient for a deferral or entry decision only. No experimental efficacy established for the proposal. |

A combination limits each code to its own kind of evidence. No benchmarks were repeated. Mathematical ceilings and models are identified separately. Failure explanations and potential downstream uses are reviewer interpretations unless measured. Unreported timing, seeds, workers, gates, binary identity or validity are **Not independently verified**. For components without scored output, WA and sets are **Not applicable**. Missing metrics are **Not measured** here. Proposals marked **Not executed** have no experimental result. See §11 for specific exceptions.

## 3. Chronology and source keys

| Key | December 2026 | Lineage, protocol and evidence |
|---|---|---|
| R | 8 · Task 3 | [Prototypes](results.md) §§1–8, `e16e934` research lineage. Windows, Python 3.11.9, Shapely 2.1.2, pyclipper 1.4.0, MinGW 15.2. Exploratory geometry and density screens. Original development branch unverified. |
| T | 8–9 · Tasks 5–8 | [ALGO](../docs/ALGO.md) §§4–7,13 and [training results](../docs/results.md). Construction `a32e01a`, optimizer `56240b0`, results `3360d71`. Tuning sample 50, selection seed 11, four jobs × four workers, 20 s unless stated. |
| A | 10 · audit | QTest1 `fd5ae2647698e876e6db535065989b3f5433c83e`, [archive](../runs/audit-fd5ae264.zip), [paired ledger](../docs/benchmarks/phase2-csharp/paired.csv), [Phase 1B validation](../runs/csharp-phase1b-validation.csv). |
| C | 11 · C# Phases 1–2 | QTest1 on A, checkpoint `45563e1`, [C1](../docs/benchmarks/phase2-csharp/README.md), [metadata](../docs/benchmarks/phase2-csharp/meta.json), [sources](../experiments/csharp/src). .NET 8 Release, same 30 and concurrency as A for full runs, 12 s construction, 120 s external. |
| I | 12 · improvement study | Integrated main `434f6bc`, [ALGO](../docs/ALGO.md) §14, [results](results.md) §9. T tuning setup. Repeated 20 s baseline 936–939 sets, WA 97.49–98.55 million. Seek repeatable gains beyond variation on fresh cases. Solver study reports zero checker invalids. |
| L | 12–13 · C# Phase 3 | QTest1 on `45563e1`, checkpoint `26606a9`, [checkpoint](../docs/benchmarks/phase3-csharp/CHECKPOINT.md), [modes](../docs/benchmarks/phase3-csharp/README.md), [review](../docs/benchmarks/phase3-csharp/Phase3-review.md), [comparison](../docs/benchmarks/phase3-csharp/comparison.csv). Same protocol as C, search ends near 57 s. |
| G | 13 · Phase 3E | QTest1 `dbbf610` plus changes recorded at `78ad7d6`, [C2-G](../docs/benchmarks/phase3e-c2-g/README.md) and [profile](../docs/benchmarks/phase3e-c2-g/profile.csv). Four selected contrasts, three fresh arms, 60 s, seed 1, two workers. |
| E | 13–14 · external worker | QTest1 `78ad7d6` plus pending E0 files committed in `8081cb6`. [Report](../experiments/sparrow-e0/README.md), [lock](../experiments/sparrow-e0/Cargo.lock), [final tests](../runs/20261214-111009_b-main-reference/regression.txt). Synthetic contracts only. |
| B | 14 · rebaseline | QTest1 `78ad7d6e1827f34822895ee46f78891b07893461`, integrated main `434f6bc5833145448ac225f3c35411438c35858e`, same solver tree `feb89d9542e7033681fe82bb4654991e7358dd93`. [Freeze](../runs/20261214-111009_b-main-reference/freeze.json), [records](../runs/20261214-111009_b-main-reference/records.csv), [report](../runs/20261214-111009_b-main-reference/REPORT.md). |
| D | 14 · D1 and D2 | QTest1 B plus successive isolated changes committed in `8081cb6`. GCC 16.2 Release, B's 048/329/071/332. Serial component pairs, one worker, seed 1 after capture. [D1](joint_compact.md), [P0](directional_profile.md), [P1](penalty_screen.md) each bind a distinct freeze. |
| N | 15 · D3 | QTest1 at §1 plus unstaged implementation. [L0](lookahead.md), [build logs](../runs/d3-l0-20261215/), [screen](../runs/20261215_d3-l0-c/REPORT.md). Separate Lead authorizations for planning, A/B and C in the task correspondence. |

## 4. Reference baseline ledger

A samples 30 cases with seed 20261210, dataset `74dc598ba24ae50e4b483cc6d452a932927db66c`, manifest SHA-256 `ad45082ed1e565dfb7f5cbcddefc87c8da218f933e10160a017a680df0b3b724`. Ryzen 7 7735HS, four concurrent processes, two workers each, seed 1, 60 s request. External wall includes startup and output, excludes external checks. A used GCC 16.2 -O2. [Phase 3 hashes](../docs/benchmarks/phase3-csharp/Phase3-review.md) group C1-R with C2-L, C2-A separately and C2-F with mixed. Build differences limit causal comparison.

| ID and protocol | Sets | WA | Mean wall | Validation and use |
|---|---:|---:|---:|---|
| B0 · A | 543 | 62,886,351.18 | 10.65 | 30 local, construction |
| B1 · A | 553 | 58,262,356.66 | 57.58 | 30 local, full |
| C1 · C | 531 | 67,001,015.78 | 9.210 | 30 local, construction |
| C1-R · L | 531 | 67,001,015.78 | 57.271 | 30 local, repeat |
| C2-L · L | 535 | 65,517,404.66 | Unknown | 30 local, six externally timed |
| C2-A · L | 534 | 65,851,192.68 | 57.351 | 30 local, adaptive |
| C2-F · L | 533 | 65,736,328.84 | 57.322 | 30 local, contact refinement |

B uses two four-case waves, 60 s, two workers and seed 1. Each arm passed the native, Python and C# checks on all four.

| Input | B1-R construction → final | B-Main construction → final | B1-R wall | B-Main wall |
|---|---|---|---:|---:|
| 000048 | 7 → 8 | 7 → 8 | 57.544 | 57.534 |
| 000329 | 33 → 35 | 33 → 35 | 57.546 | 57.535 |
| 000071 | 25 → 25 | 25 → 25 | 57.567 | 57.560 |
| 000332 | 14 → 14 | 14 → 14 | 57.570 | 57.536 |
| Total sets and mean wall | 82 | 82 | 57.557 | 57.541 |

Both scored 7,956,953.31 mm². B1-R is the archived binary replay. B-Main-60 is the frozen integrated reference. The C2-G Off arm and L0's G are unrelated controls. Never pool these totals with T, G, D or N.

## 5. Investigation records

Each heading below is a permanent ID. Its key links the investigation to §3. Reconsideration conditions justify requesting review only.

### R-GEO

**Outward simplification and query costs** · R · H/S

Enabling BLF required cheaper geometry without losing containment. Implemented [offset study](bounds_simplify.py), [pair bench](cpp_bench/collide_bench.cpp), [Minkowski timing](nfp_cost.py) and [NFP checks](test_nfp.py).

**Outcome.** Versus full inflation, 0.25% area budget reduced mean vertices 41.4 → 14.0. Filtered C++ pair tests 1.54 → 0.48 µs, Python NFP 30.0 → 1.74 ms. Zero mismatches in 5,999 sampled offsets. Useful microbenchmark.

**Limits and reuse.** Sample agreement cannot prove containment. Sliver and bow-tie failures informed R-BLF. Preserve adversarial pairs for geometry checks. Review if a new proxy bounds error and measures total cost.

**COMPLETED — RESEARCH EVIDENCE** · Outward simplification used in C++, prototype timings stay local.

### R-BLF

**Order, rotation and placement criteria** · R · M/S

Independent constructive baseline. [Python BLF](blf_proto.py) varied original and minimum-box angles, orders, left and right criteria, simplification and perturbations.

**Outcome.** [V1](blf_v1_table.md) covered 12 × 14 configurations, one invalid pre-fix job on 615. [V2](blf_v2_table.md) ran 12 × 15 × 3 order seeds, zero invalid. In4 density 75.58%, right 77.39%, set order 74.33%, length 76.54%, ±3° 74.88%. Mixed outcome.

**Limits and reuse.** More angles did not reliably improve this greedy choice. Keep orientation and order controls for portfolios. Review if new scoring offsets extra scans under equal budgets.

**COMPLETED — RESEARCH EVIDENCE** · Selected policies inherited.

### R-PAIR

**Same-type glued pairs** · R · H/S

Dependent on R-BLF. Combine two occurrences before placement to improve density using the v1 canonical orientation arms.

**Outcome.** R §4.1 reports 72.7% strip density for both paired policies versus 74.9% for can:2 and 73.4% for can:4. Paired arms reported zero invalid. Failed density hypothesis.

**Limits and reuse.** A compact local box can remove placement freedom. Keep as a negative control for I-BLOCK. Review if member independence and different demand interactions are demonstrated.

**CLOSED** · No promotion.

### R-PORT

**Joint multi-start construction** · R · M/S

Complementary policies might cover different cases. [Six-policy N search](run_blf_n.py) tested 12 diverse plus 20 random inputs against individual policies.

**Outcome.** R §5 gives best-of-six mean n/ub_gap 0.800 and utilization 76.4%. In4/right alone about 0.79. Useful diversification. The ratio uses a diagnostic bound.

**Limits and reuse.** No exact optimum follows. Reuse the variant stream as the strong comparator for N. Review if added diversity improves a timed portfolio beyond noise.

**CONTINUE AS FOUNDATION** · Multi-start principle integrated.

### R-TILE

**Rigid complete-set tiling** · R · H/S

Independent substitute for joint packing. [Tile](tiling_test.py) blocks of one to four sets with a 1 mm seam under three policies.

**Outcome.** [Twelve cases](tiling.md) versus R-PORT, zero wins, four ties, eight losses of up to three sets. Failed.

**Limits and reuse.** Repeated seams constrain interleaving. Retain block-length arithmetic and examples for D3-M. Review only with a mechanism that restores cross-boundary placement.

**CLOSED** · No promotion.

### R-GLS

**Overlap separation proof of concept** · R · M/S

Dependent on BLF starts. [Python GLS](gls_proto.py) tested shrinking with weighted conflicts and local search.

**Outcome.** [Nine starts](gls_summary.md), seed 0, nine concurrent processes, 900 s each. Mean density gain 8.0 percentage points, 3.6 on starts ≥75%, zero reported gap violations. Feasible prototype.

**Limits and reuse.** Small 72–102-piece jobs at noncompetition budgets leave timing open. Keep separation and collision fixtures for T-GLS. Review new search policies on validated whole sets.

**CONTINUE AS FOUNDATION** · Concept integrated in C++.

### T-GLS

**Shrink, disruption, sharing and fine rotation** · T · H/S

Complement BLF via [exploration](../solver/src/opt/explore.cpp) and [GLS](../solver/src/opt/gls.cpp). T1–T9 varied shrink rule, retry, sharing, continuous refinement, cheaper moves and append depth.

**Outcome.** ALGO §13 reports mean n 18.700 T1, 18.760 T5/T5b, 18.720 T6 free rotation and 18.700 T9 despite lower excess. Selected shared retry policy. Individual gains within reported noise.

**Limits and reuse.** No isolated certainty for each parameter. Preserve ordinary retries and worker-local state as controls for D1/D2. Review only a distinct mechanism with repeated matched evidence.

**PROMOTED** · Local solver strategy only.

### T-STALL

**Early stopping after stagnation** · T · H

Independent efficiency proposal. Compare logged hypothetical 10/15/20 s stops against uninterrupted 60 s trajectories on T’s 50.

**Outcome.** ALGO §13.3 reports 945 sets, all valid. Estimated losses 7/6/1 sets with mean savings 38.0/31.5/22.9 s on firing files. Quality guard failed.

**Limits and reuse.** These are within-trajectory projections. A plateau need not be terminal. Keep time-to-gain logs for deadline studies. Review if paired runs preserve WA and improve tails.

**CLOSED** · Default off.

### T-FULL

**Full training reference** · T · H

Dependent on T-GLS. Compare complete solver at 60 s, four jobs × four workers with phase one alone, eight jobs × two workers.

**Outcome.** [Results](../docs/results.md) report 1,000/1,000 valid each, no timeouts. Full 18,374 sets, WA ≈1.87142 billion, mean 57.56 s. Construction 17,871, ≈2.08448 billion, 5.11 s. Positive historical association.

**Limits and reuse.** Worker allocations differ. Raw logs and cited revision are unconfirmed. Retain workload context. Review against pinned current controls before drawing new claims.

**COMPLETED — RESEARCH EVIDENCE** · Historical reference.

### B0

**Frozen C++ construction** · A · M/H

Independent baseline, [portfolio](../solver/src/place/portfolio.cpp) with phase one only. Comparator for B1 and C1.

**Outcome.** §4 totals reconciled against 30 C# validations. Local pass. Public demo reportedly blocked 14 imports and rejected 16.

**Limits and reuse.** Checker equivalence unknown. Retain archive and starts for differential checks. Review with authoritative checker evidence.

**COMPLETED — RESEARCH EVIDENCE** · Frozen control.

### B1

**Frozen full C++ reference** · A · M/H

Extend B0 with strip shrink and GLS. Same 30 and requested budget.

**Outcome.** §4 totals give ten extra sets and 4,623,994.52 less WA, 10 wins and 20 ties reported. Local pass, same demo issue as B0.

**Limits and reuse.** Wall time rose with quality. Retain archived binary and next targets for B1-R and L0. Review with a new matched control if source changes.

**SUPERSEDED** · B-Main is the working reference.

### I-PAIR

**Pair density and row supply** · I · H/S

Revisit R-PAIR using [pair geometry](imp_pairs.py) before building composites. Compare inflated 180° pairs with singletons across 11,593 types.

**Outcome.** ALGO §14.3 reports weighted box density 0.700 → 0.718 but hull 0.877 → 0.849. Near-rectangular types contribute 4.5% of set area. Mixed proxy outcome.

**Limits and reuse.** Limited row coverage and poorer hull cannot establish solver gain. Preserve box/hull screens for I-BLOCK and future cross-type reviews. Require downstream evidence.

**COMPLETED — RESEARCH EVIDENCE** · No promotion.

### I-BLOCK

**Rigid groups and perturbation control** · I · H/S

Dependent on I-PAIR. [Python block BLF](imp_blocks.py) at n₀+1, in4/area/right on 50, glued minimum-box pairs versus ordinary and perturbed orders.

**Outcome.** Mean excess baseline 4.66%, selected pairs 5.59%, all pairs 8.61%. Three block additions 4.00% versus three perturbations 3.97%. No differentiated benefit.

**Limits and reuse.** No production composite implementation demonstrated. Keep matched perturbations as D3-M controls. Review only with a concrete difference in flexibility or type interaction.

**CLOSED** · No promotion.

### I-RESTART

**Stall-triggered restart epochs** · I · H/S

Alternative to continued disruption. Reuse next strip or regenerate BLF, reset sharing after 5 s or 15 s.

**Outcome.** ALGO §14.4 reports 936 and 937 sets at 20 s, 943 at 60 s versus 945 and 942. Inconclusive within variability.

**Limits and reuse.** Some files improved from different starts. No robust aggregate case. Preserve epoch and trace controls. Review with predictive evidence beyond elapsed stall time.

**CLOSED** · Default off.

### I-HOLE

**Backfill holes from x=0** · I · H/S

Alternative to appending at the frontier. Use appendBack=100000 with or without two appended starts, against ordinary BLF and T9.

**Outcome.** ALGO §14.5 reports 937 sets in each 20 s arm. Initial excess 7.25% → 7.21% on 18 common later targets. No material support.

**Limits and reuse.** Large pieces still constrained. Ruin-and-recreate was not executed here. Preserve pocket counterexamples for repair studies. Review if coordinated removal exposes a feasible complete set.

**CLOSED** · No promotion.

### I-TIME

**Increase default time allowance** · I · H/S

Budget change independent of algorithm. Compare publications after 57.5 s in 100 s runs to earlier results on the same trajectories.

**Outcome.** ALGO §14.6 reports two late sets on 50, ≈0.55% lower WA and zero late sets on weakest ten. Default changed to 100 s in `434f6bc`.

**Limits and reuse.** Limited generalization, no same-budget algorithm win. Keep deadline traces and default control. Review with judge timing, concurrency and tail evidence.

**PROMOTED** · Local CLI default only.

### I-START

**Extra starts and shortest-first selection** · I · H/S

Complement T-GLS with 32 variants and startSort=1 against default 16 and unsorted starts. Fresh samples then full 1,000 at 20 s, four jobs × four threads.

**Outcome.** ALGO §14.12 reports 18,261 → 18,265 sets, WA 1.92292 → 1.91961 billion, 60/884/56 W/T/L, median phase one 3.15 → 4.36 s, all valid. Failed switch criterion of roughly ≤5 losses.

**Limits and reuse.** Small net gain did not separate from churn. Retain start policies as controls. Review only with replicated benefit and fewer reversals.

**CLOSED** · Defaults unchanged.

### CS-1A

**Independent parser and geometry** · C · S/H

Foundation for a C# challenger and differential checking. Implemented [Problem](../experiments/csharp/src/Problem.cs) and [Geometry](../experiments/csharp/src/Geometry.cs) with normalized coordinates and analytic circles.

**Outcome.** Local acceptance reported in v1.3 §3 against written geometry. Phases 1A/1B together reported 26 Release tests. No independent 1A count.

**Limits and reuse.** No optimization measurement. Preserve independent local transforms and numerical fixtures for CS-1B and S2. Review on an oracle mismatch.

**CONTINUE AS FOUNDATION** · Validation support only.

### CS-1B

**Vector oracle and checkpoint** · C · M/S

Dependent on 1A. [Validator](../experiments/csharp/src/Validator.cs), spatial index and [Output](../experiments/csharp/src/Output.cs) verify serialized rigid copies and retain incumbents.

**Outcome.** [369 fixtures](../runs/csharp-phase1b-fixtures.csv) agreed with Python on status and n. All 60 B0/B1 layouts accepted. Local pass.

**Limits and reuse.** Official equivalence unknown. Preserve differential oracle and fault patterns for S1, S2, E0 and L0. Revisit on authoritative disagreement or new geometry.

**RETAIN AS COMPLEMENTARY MECHANISM** · In use for independent local checking.

### C0

**Safe constructive fallback** · C · M/S

Independent baseline. [Construction.Safe](../experiments/csharp/src/Construction.cs) uses guillotine free boxes and reserved gaps under `--safe-only`.

**Outcome.** Two separate 30-file runs in §5.1 reached 406 and 410 sets. Both valid locally, much weaker than B0 and C1.

**Limits and reuse.** Bounding boxes lose interlocking space. Preserve complete checkpoints and failure fallback. Require a differentiated safety benefit to revisit as optimizer.

**SUPERSEDED** · Fallback retained.

### C1-DEV

**Phase 2 development builds** · C · M

Improve C0 with diversified NFP BLF. Implemented profile, intermediate builds and sample comparisons before freezing C1.

**Outcome.** See §5.1 for each saved result versus C0/B0. Profile four cases, 60 sets and 9,997,119.19 WA, four valid. Other sample results vary. Exploratory only.

**Limits and reuse.** Build and sample differences confound causal attribution. Keep [phase2 runner](../experiments/csharp/bench/phase2.py) and binary metadata. Review only for provenance recovery.

**SUPERSEDED** · Final C1 supersedes intermediate builds.

### C1

**Phase 2 optimized C# construction** · C · M/S

Replacement candidate for B0 using [BLF](../experiments/csharp/src/Blf.cs), [NFP](../experiments/csharp/src/Nfp.cs) and C0 incumbent. Verified local correctness, time and WA separately.

**Outcome.** §4, 35 tests reported, both validators 30/30. Local time and correctness passed. WA worse by 4,114,664.60 versus B0. Demo 14 blocked and 16 rejected. Quality failed.

**Limits and reuse.** Different runtime cannot erase WA loss. Preserve C# construction as L and E control. Require differentiated capability to revisit production replacement.

**SUPERSEDED** · C# research default only.

### C1-R

**Repeated construction** · L · M/S

Extend C1 via changed initial targets and order across repeated passes. Compare to C1 on the pinned 30.

**Outcome.** §4, 30 ties at much higher mean wall. Diagnostic four yielded 53 sets and 9,487,213.73 WA. No quality gain.

**Limits and reuse.** Repeated effort alone gave no useful result here. Preserve as a compute-allocation control. Review if new diversity predicts distinct starts.

**CLOSED** · No promotion.

### C2-L

**Basic large-neighborhood repair** · L · M/S

Dependent on C1. [SearchState](../experiments/csharp/src/SearchState.cs) and [Alns](../experiments/csharp/src/Alns.cs) cycle random, frontier and cluster removal at 5/10/20%, BLF or best-fit reinsertion and retained partials.

**Outcome.** §4, four gains and no losses versus C1, WA −1,483,611.13. Still 2,631,053.47 worse than B0 and 7,255,047.99 worse than B1. Local quality gain only.

**Limits and reuse.** 24 recovered runs lack external timing and exit evidence. Preserve repair state and strongest historical C# quality control for ablations. Require complete new evidence for promotion.

**PRESERVE REUSABLE COMPONENTS** · No production promotion.

### C2-A

**Adaptive neighborhoods** · L · M/S

Alternative to C2-L. Learn destroy/repair weights, regret-2, restarts and limited ±2.5°/±7.5° rotations.

**Outcome.** §4, three gains vs C1, one fewer set and 333,788.03 more WA than LNS. No lead over C2-L.

**Limits and reuse.** Different builds and bundled changes obscure operator effects. Keep [operator counts](../docs/benchmarks/phase3-csharp/operators.csv) for mechanism review. Require attributable contributions.

**CLOSED** · No promotion.

### C2-F

**Selective original-vector contacts** · L · M/S

Complement C2-A. [VectorContacts](../experiments/csharp/src/VectorContacts.cs) probes original geometry and analytic contacts after ordinary candidates fail on small remaining deficits.

**Outcome.** Four diagnostics 54 sets and 8,731,245.28 versus A’s 53 and 9,487,213.73. Passed expansion screen on 549. §4 full WA beats A by 114,863.84 despite one fewer set, trails L by 218,924.19.

**Limits and reuse.** Contact recovery is possible but lacks competitive advantage here. Preserve exact-contact fixtures for D2-F. Review only after evidence of relevant C++ proxy misses.

**PRESERVE REUSABLE COMPONENTS** · No promotion.

### C2-A2

**Mixed repair, also called C2-M** · L · M/H

Combine one fixed and one adaptive worker with shared publication. [Contrast](../docs/benchmarks/phase3-csharp/contrast/paired-arms.csv) selected three L/A disagreements and one tie. Must beat both.

**Outcome.** Four valid, 67 sets, WA 8,847,941.90, mean 57.4195 s. Beat A by 265,822.65 but lost to L by 67,965.38. Failed gate. No 30-file expansion.

**Limits and reuse.** Limited selected sample. Preserve shared-incumbent controls. Require measured complementary wins under matched allocation.

**CLOSED** · No promotion.

### C2-G

**Failure-conditioned destroy and ranking** · G · M/S

Complement basic LNS via [failure lists](../experiments/csharp/src/FailureDestroy.cs). Off vs Uniform distinct lists vs Ranked by area, count and ID on 787/401/071/332. Require real replacements and complete-set WA gain.

**Outcome.** 12 fresh outputs passed both checks, max 57.522 s. Off 67 and 8,779,976.52. Uniform and Ranked each 65 and 9,549,893.20, +769,916.69. 59/53 replacements. NO-GO.

**Limits and reuse.** Identical Uniform/Ranked final hashes and missed Off gains on 071/332. Narrow treatment cannot assess all GeoNest ideas. Preserve trace and ablation design. Reconsider only with evidence of a different blocking mechanism. Historical test assembly unmatched, see §11.

**CLOSED** · No promotion.

### CS-3

**Phase 3 optimizer closeout** · L/G · M/H

Assess whether repair justifies replacing C++ after Phase 2. [Revalidation](../docs/benchmarks/phase3-csharp/revalidation.csv) and §4 cover C1-R, L, A, F. Contrast and G remain separate.

**Outcome.** Implementation completed locally. C2-L best historical C# WA, C2-F best fully timed Phase 3 WA. All full arms trail B0 and B1. Replacement failed.

**Limits and reuse.** Mixed builds and incomplete timing limit causal claims. Keep independent geometry, fault, repair and oracle assets. Revisit only with unique complementary capability and bounded matched evidence.

**SUPERSEDED** · C++ remains integration base.

### E0-A

**Isolated Sparrow fixed-container separation** · E · M/S/H

Complement C# incumbent via [supervisor](../experiments/csharp/src/SparrowProcess.cs), anchored conversion and Rust worker. Sparrow 0.3.0 revision `6186a79ecc33ba74a4b559b74eb68910c830e073`, Jagua-rs 2.0.0 spp. Require safe cancellation and reconstructed original validity.

**Outcome.** Final 97 C# passes, 10 Rust passes reported. A17 seed 1 reached two sets from one in 394 evaluations. 1,000 reconstructed rings valid despite pose drift >10⁻⁶ mm. Integration PASS only.

**Limits and reuse.** 11,000 sampled pairs gave 3,635 extra proxy conflicts and zero sampled misses. Exact fit rejected. Circumscribed 128-gon disks and f32 transforms require true-radius and original-ring reconstruction. Preserve process supervision and conversion tests. Revisit with a specific separation gap and full cost evidence.

**COMPLETED — RESEARCH EVIDENCE** · Opt-in only.

### E0-B

**Further Sparrow comparison** · E · P

Dependent proposal to test fixed-target feasibility impact against a matched solver. E0-A supplies worker and fault fixtures.

**Outcome.** Not executed. No comparative quality verdict.

**Limits and reuse.** Conversion, false exclusions and supervision cost remain unknown at scale. Require a justified target, matched overhead and original-geometry controls.

**DEFERRED** · No promotion.

### JAGUA

**Standalone geometry engine** · E · P

Possible independent replacement for existing C++ collision queries. E0 embeds Jagua behind Sparrow only.

**Outcome.** Not executed standalone. No isolated speed or WA measurement.

**Limits and reuse.** Existing grid and poles overlap the idea. Revisit if timed query and update costs justify a distinct engine with independent validation.

**DEFERRED** · No promotion.

### B-MAIN-60

**Integrated C++ rebaseline** · B · M

Compare the integrated snapshot with archived B1-R on §4’s four inputs and freeze a comparison identity.

**Outcome.** Eight successful exits and four score ties. Mean 57.541 vs 57.557 s. Reference parity PASS. [Bounds witness](../runs/20261214-111009_b-main-reference/bounds-check/results.json) separately exposes oracle disagreement.

**Limits and reuse.** Single seed and four inputs establish no universal advantage. Preserve binaries, captures and validators for D and corrected controls. Rebaseline under a new ID after relevant corrections.

**PROMOTED** · Frozen local reference only.

### D1-A

**Coordinated horizontal compaction** · D · M/S

Complement ordinary GLS with a fixed-y shortest-path solve for ≤16 movers. [Driver](joint_compact.cpp) and [constraints](../solver/src/opt/joint_constraints.cpp). Four captures using two construction workers, then eight matched evaluations, 100 ms compaction inside 1 s.

**Outcome.** [Accounting](../runs/20261214-120346_d1-a/accounting.json) shows excess 476.286 → 491.620, zero material wins and zero new crossings. Required lower total and two material gains or an unmatched crossing. Control crossed twice, treatment once. FAIL quality and timing.

**Limits and reuse.** Three capture construction exceptions and late 329 return. Validation ended at 1141.527 ms, confounding attribution. Frozen extents limit three starts. Preserve contact bands, constraint fixtures and snapshots for replay. Require new reachable coordinated movement evidence.

**CLOSED** · No promotion.

### D1-E

**End-to-end compaction** · D · P

Dependent comparison with B-Main conditional on D1-A success, as proposed in v1.4 §7.

**Outcome.** Not executed. Entry gate failed.

**Limits and reuse.** No WA conclusion. Retain matched control requirements. A new hypothesis needs fresh component justification.

**CLOSED** · No promotion.

### D1-B

**Additional movement dimensions** · D · P

Possible follow-up to overcome fixed-y constraints versus D1-A. No automatic continuation.

**Outcome.** Not executed. Fixed-y limitations alone do not imply an affordable solution.

**Limits and reuse.** Keep interval and graph tests. Require evidence that extra degrees of freedom unlock useful moves within cost limits.

**DEFERRED** · No promotion.

### D2-P0

**GLS profiling and deterministic replay** · D · M/S

Dependent on D1 snapshots. [Observer](directional_profile.cpp) compared four ordinary and four instrumented trajectories. 2.9 s soft and 3 s hard search, progress marks every 32 moves.

**Outcome.** [Summary](../runs/20261214-123400_d2-p0/summary.json) records 10,632 moves, 2,441,408 evaluations, median matched wall overhead +1.36% below 5%, matching common checkpoints. PASS profiling. Narrow collision 30.60% plus penalty 48.53% gives 79.13% estimated search share.

**Limits and reuse.** One wave, deadline totals differ. Three processes exceeded 3 s overall including setup. Preserve weights, RNG, state fingerprints and probes for evaluator diagnosis. Revisit if cost profile changes.

**COMPLETED — RESEARCH EVIDENCE** · Research instrumentation only.

### D2-V1

**Directional vector coverage** · D · M/P

Hypothesis that ordinary GLS misses useful translations. P0 diagnostic only, ten selected snapshots versus ordinary V0. Two axes × 256 plus entry, unchanged orientation and neighbors.

**Outcome.** 5,130 position evaluations, one material gain ≥5% of entry cost versus required three on two inputs, zero eliminations. Diagnostic gate FAIL. V1 implementation not executed.

**Limits and reuse.** The gain occurred after an already improving move. Failure-only trigger would miss it. Keep line scans as controls. Require broader actionable coverage or a distinct trigger mechanism.

**DEFERRED** · No promotion.

### D2-R1

**Rasterized move acceleration** · D · M/P

Potential complement to evaluation. P0 compared time share to a 40% relevance screen. Proposed raster updates would compete with the existing evaluator.

**Outcome.** Relevance PASS at 79.13%. Raster implementation not executed. Model requires about 1.94× affected-work speed for 1.5× overall with 5% overhead.

**Limits and reuse.** Actual replaceable share, update cost, memory and vector recovery unknown. Keep P0 cost model and original checks. Require credible inclusive throughput and accuracy evidence.

**DEFERRED** · No promotion.

### D2-P1

**Within-pair penalty screening** · D · M/S

Dependent on P0. [Offline prefix analysis](penalty_screen.cpp) compared ordinary decisions over 128 moves per case with ≤256 samples per input, 3 s trajectory and 1 s analysis allowances.

**Outcome.** [Summary](../runs/20261214-125227_d2-p1/summary.json) gives 20 matching marks, 1,023 samples and zero false rejections. Median estimated all-work term saving 27.68% vs 80%, pooled 25.86%, exact pooled term ceiling 42.14%. NO-GO.

**Limits and reuse.** Under proportional costs and 5% added overhead, modeled 1.082×, ceiling model 1.183× vs 1.5×. No measured solver speedup. Keep order and near-bound fixtures. Revisit only with a materially different cost argument.

**CLOSED** · No promotion.

### D2-F

**Selective C++ vector recovery** · D · P

Possible complement to conservative geometry per v1.4 §6. Compare against native proxies. C2-F provides fixtures only.

**Outcome.** Not executed in C++. No measured recoverable target rate.

**Limits and reuse.** Require original-vector evidence of a relevant proxy-only exclusion and bounded recovery cost. Distinguish this precision question from fused evaluation.

**DEFERRED** · No promotion.

### D2-FUSE

**Fused collision and penalty evaluator** · D · M/P

Alternative to P1 using common squared distances. P1’s secondary replay counted repeated operations against ordinary traversal.

**Outcome.** 74,650 repeated calculations, 36.83% of sampled terms. No fused implementation or measured acceleration.

**Limits and reuse.** Early-clear speculative storage and changed rounding remain risks. Keep traversal counters and parity tests. Require exclusive time evidence and a viable bound including overhead.

**DEFERRED** · No promotion.

### D3-P

**Construction direction review** · N · H/P

Planning compared restricted lookahead, flexible motifs and retained branching against existing BLF and historical blocks. The subsequent Lead instruction explicitly approved amended L0-A/B only.

**Outcome.** Planning completed. No benchmark or algorithm verdict. Original standalone planning report unavailable in the repository.

**Limits and reuse.** The approval and [frozen design](lookahead.md) support scope. Preserve control selection and nonduplication criteria. Require a new approved question for another planning checkpoint.

**COMPLETED — RESEARCH EVIDENCE** · No promotion.

### D3-L0-A

**Isolated pose alternatives** · N · M/S

Enabling stage for B. Private [BLF](../solver/src/place/blf.cpp) object preserves ordinary greedy selection, shared immutable kinds, lazy NFP cache and independent trial state.

**Outcome.** [A log](../runs/d3-l0-20261215/a-verified.log) 537/537 checks across four groups. Symmetry, unsupported orientations, cancellation and ordinary trajectory tested. Local PASS.

**Limits and reuse.** Tiny symmetric displacements may be pruned. Identity and pruning have different semantics. Preserve alternative enumeration and copy tests for possible M or B use. Review changed state ownership independently.

**PRESERVE REUSABLE COMPONENTS** · Research only.

### D3-L0-B

**Single-successor decision and certification** · N · M/S

Dependent on A. [Driver](lookahead.cpp), [caps](lookahead.hpp), [fixtures](../solver/tests/test_lookahead.cpp) and [runner](lookahead_run.py). Greedy versus at most one alternative, non-overlapping type transitions and deterministic replay.

**Outcome.** Final 696 checks including A, 51,925 post-change native checks, 76 focused Python tests, 30 fixture verdicts and 24 synthetic runner checks passed. Synthetic 81.0062 → 60.0001 mm, but P also reached 60.0001. Correctness PASS.

**Limits and reuse.** Synthetic advantage over greedy cannot prove portfolio value. Standard packaging unresolved. Keep replay, cancellation and separate winning layouts for future controls. Review if mutation or certification semantics change.

**PRESERVE REUSABLE COMPONENTS** · Research only.

### D3-L0-C

**Matched fixed-target construction** · N · M/S

Standalone policy against diversified P with ordinary G diagnostic. [Complete record](lookahead.md) and [outcomes](../runs/20261215_d3-l0-c/outcomes.csv). Six pinned historical n₀+1 cases, seed 1, one worker, 10/11.5/12 s search/export/process, 15 s watchdog, no GLS.

**Outcome.** 18 valid arms, 108 offline passes, maximum 10.199 s. Zero material wins and one loss. Six gates passed, five failed. L vs P excess +4.00%, sheet WA +4.43%. NO-GO. See §5.2.

**Limits and reuse.** Sparse deviations, objective ties and fewer completed variants coexist. The 679 regression survives same-index comparison. Keep matching, enumeration and evidence tools. Any combination needs new causal evidence and approval.

**CLOSED** · No promotion.

### L0-E

**Full-solver lookahead** · N · P

Dependent on C passing every prospective [gate](../runs/20261215_d3-l0-c/screen/accounting.json).

**Outcome.** Entry rejected. Not executed. No full-solver result.

**Limits and reuse.** No transfer claim. Preserve intended comparison principle. Reconsider only as a separately justified hypothesis with new evidence.

**CLOSED** · No promotion.

### D3-M

**Flexible cross-type complementary motifs** · N · P

Proposed independent or complementary direction relative to diversified BLF, rigid I-BLOCK and ordinary perturbations. D3-M-P is a proposed feasibility review.

**Outcome.** Not executed. Neither a feasibility decision nor implementation is authorized.

**Limits and reuse.** Potential reuse of candidate identity, type counts and matched benchmarking. Require credible flexibility beyond glued pairs and a measurable complete-demand benefit before further consideration.

**DEFERRED** · No promotion.

### D3-B

**Bounded beam construction** · N · P

Proposed retained branches versus single-prefix BLF. L0-A isolation could help, while L0’s scorer is optional.

**Outcome.** Not executed. L0 did not test persistent multiple prefixes.

**Limits and reuse.** Require evidence of valuable lost paths and bounded memory, replay and opportunity costs. Keep state and cancellation fixtures. No automatic follow-up.

**DEFERRED** · No promotion.

### 5.1 Phase 2 development ledger

Each link points to the saved run ledger. The sibling `meta.json` identifies the command and binary where recorded. All listed rows passed local validation. The four-case samples are separate from full runs. The [profile](../runs/20261211-152855_phase2-profile/results.csv) precedes these runs.

| 11 December run | Cases | Sets | WA | Mean wall |
|---|---:|---:|---:|---:|
| [153130 C0](../runs/20261211-153130_phase2-C0/paired.csv) | 30 | 406 | 113,684,399.11 | 1.096 |
| [153151 C1](../runs/20261211-153151_phase2-C1/paired.csv) | 30 | 520 | 72,540,079.42 | 11.324 |
| [153649 C1](../runs/20261211-153649_phase2-C1/paired.csv) | 30 | 528 | 70,874,974.72 | 12.184 |
| [154045 C0](../runs/20261211-154045_phase2-C0/paired.csv) | 30 | 410 | 112,953,623.33 | 0.863 |
| [154103 C1](../runs/20261211-154103_phase2-C1/paired.csv) | 30 | 529 | 70,269,564.92 | 12.173 |
| [231850 C1 sample](../runs/20261211-231850_phase2-C1-sample/paired.csv) | 4 | 72 | 8,213,424.60 | 12.518 |
| [231919 C1](../runs/20261211-231919_phase2-C1/paired.csv) | 30 | 529 | 68,450,081.15 | 10.150 |
| [232224 C1 sample](../runs/20261211-232224_phase2-C1-sample/paired.csv) | 4 | 71 | 8,500,251.14 | 8.833 |
| [232336 C1 sample](../runs/20261211-232336_phase2-C1-sample/paired.csv) | 4 | 72 | 8,213,424.60 | 9.454 |
| [232418 C1 frozen](../runs/20261211-232418_phase2-C1/paired.csv) | 30 | 531 | 67,001,015.78 | 9.210 |

### 5.2 L0-C closeout ledger

| Arm | Completed | Summed excess | Area-weighted mean | Extracted sets | Penalized sheet WA |
|---|---:|---:|---:|---:|---:|
| G | 6 | 1665.040 | 366.626 | 60 | 37,293,093.35 |
| P | 76 | 1540.950 | 340.563 | 69 | 32,807,597.13 |
| L | 70 | 1602.548 | 355.414 | 67 | 34,261,890.70 |

No fixed target crossed. The [per-case table](lookahead.md#fixed-target-results) records four exact strip ties. The 19.122 gain on 388 missed its 60.846 threshold. The 80.719 loss on 679 exceeded 36.201. P and L both finished 679 index 17, where L was 254.380 longer. P also found one additional sheet set on each of 364 and 679 at indices L did not complete. These are separate outcomes.

[Telemetry](../runs/20261215_d3-l0-c/treatment.csv) gives 16 accepted changes on three cases across 793 completed comparisons, 397 ties and 232 prefix plateaus. Three more changes occurred in cancelled work. [Matched variants](../runs/20261215_d3-l0-c/matched_variants.csv) give 7 shorter, 55 equal and 4 longer L strips. Across attempts, measured copy time was 0.456 s and estimated copied payload at least 386.7 MB. The observations do not establish a single cause or any full-solver result.

## 6. Cross-experiment findings

1. A set changes WA by its own area. C2-F saved more WA than C2-A despite one fewer set. A shorter overlength strip can yield fewer complete sets. Always preserve both winners.
2. A locally dense pair can consume useful interlocking space. R-PAIR, I-BLOCK and I-HOLE constrain claims about grouping. None evaluated flexible cross-type coordination.
3. One matched process budget can admit different amounts of search. D1-A shows the cost of late certification. L0-C shows why jointly completed indices and equal-budget results answer different questions.
4. A hot evaluator may already reject most candidates early. P0 identifies cost, P1 bounds a particular saving, and neither measures the speed of an unbuilt replacement.
5. Successful validation and integration remain valuable independently of optimization. The C# oracle checks C++ and the E0 conversion tests identify proxy risks despite lack of solver promotion.

## 7. Reusable component inventory

| Asset | Owner and use constraint |
|---|---|
| Original geometry, differential validator, publication faults | CS-1A/B and [C# tests](../experiments/csharp/tests). Retain independence from C++ acceptance. |
| Draft repair state, operator counts, analytic contacts | C2-L/A/F. Reuse traces or fixtures without assuming C++ has the same bottleneck. |
| Offline supervision, conversion, drift and containment tests | E0-A. Reconstruct original geometry before certification. |
| Interval constraints, graph tests and captured starts | D1-A and [start manifest](../runs/20261214-120346_d1-a/component-starts.json). Preserve policy, pose and domain. |
| Progress hashes, weight rows, sampled costs and arithmetic witnesses | D2-P0/P1. Preserve operation order, sample denominators and unchanged control. |
| Alternative poses, identity, symmetry and state copies | D3-L0-A/B. Keep shared geometry and cache ownership distinct from mutable prefixes. Near-pose pruning grants no validation equivalence. |
| Deterministic replay, cancellation, matched drivers and dual certified winners | D3-L0-B/C. Price every branch and keep independent checks outside search time. |

## 8. Research dependency and complementarity matrix

| Earlier work → consumer | Relationship | Constraint on any claim |
|---|---|---|
| CS-1B → B-Main and L0 | Established dependency in local differential verification | Official equivalence remains open. |
| E0-A → alternative separation | Existing worker and plausible complement | Conversion must preserve useful feasible poses within budget. |
| D1-A → P0 | Established snapshot dependency | Reuse of starts requires no compactor activation. |
| D1-A → coordinated motion | Unverified future opportunity | Show that relaxed constraints remove an observed blockage. |
| D2-P0 → P1 and future diagnostics | Established replay dependency | Preserve common prefixes and charge observation cost. |
| D2-V1 evidence → move selection | Existing coverage evidence | A failure-only trigger missed the sole material opportunity. |
| D2-R1 → raster search | Unverified future opportunity | Account for updates, memory and exact recovery before inferring speed. |
| D2-P1 → fused evaluator | Existing numerical fixtures, unverified benefit | Repeated arithmetic alone cannot justify implementation. |
| D3-L0 → D3-M | Plausible complement | Candidate enumeration and identity transfer without adopting the failed scorer. |
| D3-L0 → D3-B | Existing isolation and replay fixtures | Persistent branching incurs unmeasured costs. |
| I-PAIR and I-BLOCK → D3-M | Existing negative controls | A duplicate rigid grouping proposal is unjustified. Compare ordinary order diversity. |
| B-Main-60 → integration | Established comparator and validation safeguards | Corrections require a distinct matched reference. |
| C# rewrite → production replacement | Redundant on current evidence | Preserve independent checks without maintaining two production solvers. |

## 9. Historical anti-pattern register

| Pattern to avoid | Evidence and safeguard |
|---|---|
| Replacing a stronger baseline without a differentiated benefit | [CS-3](#cs-3) requires a unique capability or credible matched gain. |
| Treating an intermediate metric as WA | [I-PAIR](#i-pair) and [D1-A](#d1-a) require complete construction outcomes. |
| Comparing only to weak greedy construction | [L0-B](#d3-l0-b) shows diversified P recovered the synthetic benefit. |
| Ignoring portfolio losses while selecting winning variants | [L0-C](#d3-l0-c) requires both aggregate and paired evidence. |
| Adding complexity after failure without a new mechanism | [C2-A2](#c2-a2) and [C2-G](#c2-g) stopped at their declared gates. |
| Accepting approximate geometry as authoritative | [E0-A](#e0-a) requires original-ring and analytical checks. |
| Presenting modeled acceleration as measured runtime | [D2-P1](#d2-p1) reports term fractions and assumptions separately. |
| Repeating pair or block mechanisms under new names | [I-BLOCK](#i-block) requires evidence beyond simple perturbations. |
| Rejecting an interdependent family after one failure | [D1-A](#d1-a) supplied starts to [P0](#d2-p0) even after closure. |
| Duplicating tools already available | [CS-1B](#cs-1b) and [L0-A](#d3-l0-a) supply distinct correctness and state fixtures. |

## 10. Reconsideration criteria

Keep the original hypothesis, gates and result immutable. Record whether the mechanism is inferior and redundant, a prerequisite, a plausible complement, a source of reusable assets or a candidate only after new evidence. Require a named consumer, a specific observed failure it could offset, a measurable outcome, a matched control, bounded resources and a way to isolate each contribution. If those are missing, retain the existing disposition. A separate decision by the Technical Lead is required for planning, execution and expansion. In particular L0-E remains rejected, D3-M-P is unapproved and D3-B is deferred.

## 11. Evidence index and verification limits

The links in §§3–5 identify the primary reports and raw paths. Paths under `runs/` require the preserved local evidence and can be absent in a fresh clone. The original inspection used the saved files, hashes and arithmetic, with no solver reruns. The external competition brief and supplementary reading guide are identified by hash in v1.5.

| Evidence | Reconciliation and limits |
|---|---|
| R | [168 v1 jobs](blf_results.json), [540 v2 jobs](blf2_results.json), [192 portfolio rows](blf_n_results.json) and nine `research/gls_*_0.json` records support the reported counts. Recomputed portfolio ratio 0.80036, utilization 76.44%, mean GLS gain 8.0166 points. Microbenchmarks remain historical reports. |
| T and I | `docs/results.md` cites `022afa6`. The prior audit could not establish that revision. The original full1000, s14 and abE0/abE1 run directories and pair/block exports are unavailable here. Preserve the published summaries as H. ALGO §14.12 supersedes the conditional switch suggestion in §14.10. |
| A and C | Archive SHA-256 `9d008a74faccb55314adfe8ef1a945e598afc2993038fcff616f69f811a5b30f`. Phase 1B and Phase 2 rows agree on B0/B1 totals. C1 assembly SHA-256 `85ce563496884ac4a4407df1f4ad6894ba8efb66276e6f27fd58176a2883e239`. Earlier C1 numbers in §5.1 are distinct runs. |
| L | [548 hashes](../docs/benchmarks/phase3-csharp/SHA256SUMS.txt) reconciled as 508 exact, 34 reproduced with CRLF in memory, five historical blobs at `26606a9` and one [saved review README](../runs/phase3-review-u90wtpo7/README-at-verification.md). All 140 revalidation rows show both local passes. [C2-L summary](../docs/benchmarks/phase3-csharp/full/C2-L/summary.json) records zero observed timeouts. The [review](../docs/benchmarks/phase3-csharp/Phase3-review.md) establishes only six timed cases. The other 24 exit, wall and timeout outcomes remain unknown. |
| G | [128 hashes](../docs/benchmarks/phase3e-c2-g/SHA256SUMS.txt) at initial inspection gave 124 exact, three historical blobs at `78ad7d6` and one unresolved test assembly. The reported 66 tests remain historical. The 12-arm score evidence independently supports the NO-GO. |
| E and B | [129 checksums](../runs/20261214-111009_b-main-reference/SHA256SUMS.txt) matched. The B ledger gives 82 sets and 7,956,953.311169 WA per arm. E0’s 97-test regression includes earlier coverage. Do not sum overlapping test counts. Path-independent Rust binary reproducibility remains unverified. |
| D | [D1 freeze](../runs/20261214-120346_d1-a/freeze.json), [P0 freeze](../runs/20261214-123400_d2-p0/freeze.json), [P1 freeze](../runs/20261214-125227_d2-p1/freeze.json). Respect successive source changes. Their CMake hashes match LF prefixes through lines 84/107/126 respectively of the inspected implementation. P0’s state hash matches `runs/20261214-125227_d2-p1/state.cpp.before`. |
| N | [124 checksums](../runs/20261215_d3-l0-c/SHA256SUMS.txt) matched. [Freeze](../runs/20261215_d3-l0-c/screen/freeze.json), [validation ledger](../runs/20261215_d3-l0-c/validation.csv) and [accounting](../runs/20261215_d3-l0-c/screen/accounting.json) reconcile. Eleven requirements include ten mapped gates and separate invalid/late handling. Six passed. Hash stability is a provenance check. Standard production packaging remains unverified. |

**Unresolved G artifact.** The historical manifest expects `experiments/csharp/tests/bin/Release/net8.0/Nesting.Tests.dll` SHA-256 `d6fe205df6e51152e62b605a53068cb645971cf0a76625bcf3ff07e75af22774`. The local assembly observed during consolidation began `7701bc2c64a7`. No matching test binary was located. Retain the discrepancy. No rebuild or replacement was performed.

**Scope of the record.** S1 and S2 remain unresolved correctness obligations in v1.5. No production qualification follows from synthetic or local outcomes. The written checker, demo, repository validator and independent validator have different evidentiary roles. Timing, release permissions and packaging require authoritative resolution.

## 12. Maintenance

<a id="maintenance"></a>

Before moving to another implementation direction after any investigation, the checkpoint owner must complete these steps.

1. Assign a stable ID and date. Record the original hypothesis, relationship to previous work, implementation status and actual mechanism.
2. Freeze the comparator, source revision plus working hashes, binaries, toolchain, inputs, budgets, workers, seeds, validators, gate definitions, raw outputs and checksum manifest.
3. Record every favorable and unfavorable result, including cancelled, invalid, missing, late and unlaunched work. Mark estimates, historical claims and unknowns.
4. Evaluate the experimental verdict separately from production eligibility, configuration closure and broader architectural value.
5. Identify transferable components and downstream dependencies. Document the mechanism and measurable hypothesis for any proposed combination.
6. Assign the current disposition, record its evidence sufficiency and preserve all failed gates.
7. State specific reopening conditions, risks and required review. No automatic continuation.
8. Update the active implementation plan if architectural decisions changed.
9. Link the catalog entry from the detailed research document and check links in both directions. Keep earlier records immutable. Add dated amendments or a new version when evidence changes a conclusion.

The 15–17 December consolidation leaves historical reports unchanged. Their references point outward from this catalog. The updated [L0 report](lookahead.md) links back to its record.

## 13. Dated amendments for complementary construction

### D3-M-P

17 December 2026 · **COMPLETED — RESEARCH EVIDENCE**. The earlier D3-M disposition records the pre-approval state. The Lead authorized the feasibility assessment and subsequently approved amended Level A only. The [architecture summary and original report fingerprint](motif.md#authority-and-change-boundary) refer to the external D3-M-P report, SHA-256 `61E7F63CBF6F2CA37FF5065FEC6CBC480644EED5078045FA120270C9F6340AA3`.

The review at QTest1 `a53b9ef1acd19418a3c68e83a105fc8a6bf0fd70` identified the partial-demand limitation of ordinary fixed-prefix BLF. It compared one nonlocal cross-type contact, order-only selection and repeated allocation against R-PAIR, R-TILE, I-PAIR, I-BLOCK, I-HOLE, I-START and D3-P/L0. A protected ordinary witness and identical selected-order control can isolate explicit contact enforcement. Independent output transforms alone would repeat part of I-BLOCK. Planning used archived development observations and proposed a bounded screen. No treatment, timing, set gain or WA improvement was measured. No production promotion.

### D3-M1-A

17 December 2026 · **CONTINUE AS FOUNDATION** for the specific proposed M1-B construction comparison, subject to independent acceptance. Local capability PASS. The Lead provisionally accepted this evidence for preparation. No competitive verdict or production authorization.

[Detailed mechanism](motif.md#what-the-prototype-does) and [fixtures](motif.md#deterministic-results) at the same base plus [the original working and binary hashes](motif.md#sha-256-of-final-files). GCC 16.2 Release -O2, synthetic fixed N. O and M chose the same nonlocal token, checked NFP contact, witness and order. M inserted the verified contact once and finished residual demand with ordinary BLF. O used ordinary B placement. The native gap was 1.0001 mm. M reproduced R in four cases, O in zero. Strip O/M in mm was 131.0061/100.0001 for upright and rotated square pockets, 123.2414/100.0001 for the disk and 232.0121/201.0061 for two sets. Valid sheet counts tied at 1, 1, 1 and 2. No real-data comparison. No projection to runtime or WA.

[Evidence and limits](motif.md#regression-matrix) include 32 ordinary cold/warm parity comparisons, 3,184 final assertions, 51,925 native and 696 L0 checks, 76 pytest tests, 369 differential cases with 85 stricter native gaps and 12 stricter bounds, zero unexpected disagreements and 78/78 independent verdicts across 16 motif and ten L0 files. Original fixture executable SHA-256 `F170C3442B7D8D1638E765373A2E7FBCCAA0E0675E559A6EAB3B46186BBCEA15`. The numeric-ID negative case failed native reparsing as expected. The brief calls IDs names and shows strings. Numeric permission is unresolved. The standard winpthread packaging issue remains open. Neither issue was corrected.

Retain the residual ledger, bounded selector, witness checks, controlled replay, insertion and tests independently of a later standalone result. The [B0 protocol](motif.md#d3-m1-b0) preserves selection and tests whether any pose advantage survives equal budgets versus P, O and U. B1 awaits separate approval. A failed result must stand. Multiple same-anchor poses do not justify M2. Require observed competition at distinct useful anchors or a demonstrated blocked later opportunity and a matched ablation before revisiting allocation. No change to L0, D3-B, S1/S2 or integration.

<a id="d3-m1-b1"></a>
### D3-M1-B1 · 18 December 2026 · standalone M and O closed

The [verified closeout and per-case ledger](motif.md#d3-m1-b1) resolve the earlier pending B1 status. The Lead accepted winner-only retention before the single 30-launch wave. The interruption consumed zero launches. [Protocol](../runs/d3-m1-b0-20261217/protocol.json) SHA-256 `ac774eacc88e41a8dd81bb094e473e4d66a51ef129048e878eed1a32a4bf0f1a`. The [201-entry manifest](../runs/d3-m1-b1/SHA256SUMS) and [archive](../runs/d3-m1-b1-evidence.zip) agree. All 258 completions had native certification. Only 60 retained winner files received independent serialized checks. Three checkers per file plus three original-sheet checks on the crossing strip give 183 passing verdicts. No coordinate claims for non-winners.

**M NO-GO.** Against P, zero attributable material wins, +0.102% aggregate excess and tied penalized WA. All 59 common O/M indices changed partner placement with matching order and preserved M witness. Fifty strip lengths tied. Incremental and alternative-control gates failed. **O NO-GO** independently, with zero attributable material wins against P, +0.087% aggregate excess and +1.746% penalized WA. Both lost U's crossing. Preserve the [frozen gate verdicts](../runs/d3-m1-b1/review/gates.json), original prospective gates and the Level A infrastructure. Demand identities, stable residual sequences, checked insertion, contact and witness fixtures, independent validation and matched accounting remain useful separately.

**U exploratory control.** Relative to P, aggregate excess −28.995%, area-weighted excess −36.600%, four more extracted sets and penalized WA −9.580%. Four material strip wins including the full 000972 crossing, one neutral and a material loss on 000250. One fewer extracted set on 000787 despite a shorter strip. At 57 common indices U was shorter/equal/longer 27/11/19 times. No predeclared U promotion gate or production change.

<a id="d3-u-p"></a>
### D3-U-P · 18 December 2026 · feasibility only

The [source-backed proposal](motif.md#d3-u-p) favors a fixed mixed 16-slot portfolio under the actual variable-target search and GLS clock. One stable order rotation needs no compatibility ranking or contact insertion. Replacement risks losing ordinary winners. Adaptive allocation lacks a measured need. Proposed development cases 000065, 000076, 000168 and 000286 are disjoint from both discovery screens and the B-Main quartet. Entry requires separate approval, corrected matched reference, deterministic parity, traceable starts and a new freeze. No new experiment, holdout access or implementation. S1/S2 remain unresolved. M2 and D3-B remain deferred.

### S1 acceptance and S2 qualification · 18 December 2026

The Lead accepted the [S1 publication checkpoint](../docs/S1-publication.md) within its demonstrated local NTFS scope. The [S2 correctness report](../docs/S2-bounds.md) separates conservative original-area and gap-aware count ceilings from the legacy starting estimate. It records a translated exact-fit counterexample, a six-decimal tolerance witness, a concave-channel failure of the convex perimeter diagnostic and the remaining equality-boundary search limitation. Nineteen targeted cases produced 57 independent reader verdicts, including deliberate rejections. No accepted count exceeded the corrected ceiling.

These are correctness findings. Retain the historical B-Main, B0 and B1 evidence, L0 and other negative results, closed standalone M/O and the accepted U2 feasibility design. U1 remains rejected and U3, M2 and D3-B deferred. Future comparisons need a separately approved reference identity with matched bounds and budgets. No promotion, refreeze or new competitive run.

## 18 December 2026 · S2-Q local scoring and contact qualification

[Qualification and evidence](../docs/S2-Q.md) follow accepted S2. The preserved local checker gave WA 64 on the translated witness. The corrected version gives 0, with unchanged validity and count across 57 saved verdicts. The written gap endpoint and the conservative construction misses are characterized separately. Seven fixture-only contacts passed every reader. The live Python checker identity changes, leaving original B0/B1, B-Main, M1, U feasibility and earlier negative evidence intact. No competitive launch, corrected baseline or promotion. Independent review precedes any new matched control.
