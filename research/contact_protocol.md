# Geometry-guided contact neighborhood — experiment protocol

## Hypothesis fixed before the development benchmark

The baseline GLS searches positions using 32 global random samples, 32 focused samples and adaptive coordinate descent. It may miss short diagonal displacements that resolve the current collision. Add a deterministic geometric neighborhood before those samples; do not merely raise their counts.

`contactMoves=1` selects the two highest weighted current collisions, projects the collision rings on both polygons' edge normals (plus x/y), constructs translations that separate each pair's projection intervals by 0.0001 mm, clamps to the container IFP, deduplicates, and evaluates at most the eight shortest translations with the existing all-neighbor weighted objective. For concave rings, projection separation is sufficient but not necessary for pair separation. IFP clamping may destroy it; all candidates are therefore re-evaluated. Only an objective improvement is accepted, exactly like the original move search. Random/CD fallback remains. `contactMoves=0` is the default and adds no RNG calls.

This is a new move neighborhood relative to baseline commit 434f6bc, not a claim of worldwide novelty. It is unrelated to the already-tested small-step compression schedule.

## Frozen evaluation

`contact_plan.json`: dataset hashes, deterministic stratified selection by quartile of garment-set area. Development: 12 files. Untouched holdout: 40 different files. Seeds: 17 and 29. Selection does not use earlier scores. Both arms explicitly disable compression; same executable, compiler, threads and budget. Within each pair, AB/BA order alternates; two concurrent pairs, two solver threads each.

Screen on development at 20 s/file, no tuning on holdout. If the mechanism is functional and development is promising, evaluate once on holdout with the same settings; a negative result remains a result. At 20 s the test cannot establish gains at default 100 s; a longer-budget confirmation is separately necessary. Retain default off until gains survive confirmation.

Every output is checked by the independent Python checker via `bench.run_one`, which scores invalid/timeouts as failure. Preserve CSV, per-run logs/layouts, executable hash, source-diff hash and plan hash. `contact_report.py` reports paired WA/sets, per-seed gain and a file-cluster descriptive bootstrap (seeds of one file are not independent files). No claims of statistical significance from one selected development sample.

## Commands

Use Python 3.11 with numpy, Shapely and pytest (local packages under build/pydeps in this workspace).

```
python research/contact_bench.py prepare
python research/contact_bench.py run --split dev --output runs/contact_dev_v1 --time 20 --threads 2 --jobs 2
python research/contact_report.py runs/contact_dev_v1
```

Do not recreate the plan after inspecting outcomes. Do not overwrite prior run directories. Tests must pass before promotion. Build artifacts and dependency installs stay gitignored under build/.

## Development revision after v1 (before any holdout access)

V1 completed 48 checked runs: WA worsened by 3,344,055.96 mm? (7.27%), sets 428 -> 423. Reject unconditional pre-sampling contacts. Many geometric moves improved local overlap but changed successful search paths and consumed budget. This does not mean every locally improving move helps final packing.

V2 changes ONLY the trigger: retain all original random/CD steps first; generate geometric translations only if the original move search cannot strictly improve the current objective. This is a fallback neighborhood for a local dead end, not a replacement for the baseline neighborhood. Keep the same two conflicts/eight proposals and development files/seeds/budget. No holdout inspected. A run directory/build hash distinguishes V1 from V2.

## Second mechanism queued after V2 development (holdout still untouched)

Projection-separation proposals can be conservative for concave parts: even a tiny interlock may require a full convex projection displacement. Add `contactMoves=2`, an analytic pole-proxy force neighborhood, rather than retune baseline counts. For colliding pairs, differentiate the baseline smooth pole overlap sum. If d=|c_a-c_b|, delta=r_a+r_b-d and eps=0.01*max_diameter, f(delta)=delta above eps, otherwise eps?/(2eps-delta). Its derivative is 1 or eps?/(2eps-delta)?. The negative gradient points away from nearby obstacle poles and is scaled by GLS weights and the proxy square-root chain rule.

Offer up to eight translations: four radii (0.5%, 2%, 8%, 25% of piece diameter) along the aggregate force and the strongest pair force, IFP-clamped and deduplicated. Evaluate on the true collision-gated objective; the gradient is a proposal, not a feasibility test. Keep original random/CD fallback, original counts, no rotation changes. Skip undefined coincident-centre radial terms. Default remains mode 0. Same 12 development files, two seeds, 20 s; no promotion from development alone. If this mechanism is also nonpositive, retain it as an experimental flag and do not claim superiority.

## Execution caveat for exploratory runs

The two development runs were used for exploration; unit tests and compilation of a later candidate overlapped portions of them. AB/BA pairing reduces but does not eliminate host-load effects. Their exact WA deltas therefore describe these executions, not clean estimates of an algorithm's effect. Do not use cross-run baseline differences as algorithm gains. Confirmation must use the untouched holdout, unchanged binary and no concurrent builds/tests. The force-development run also had lightweight analysis/test commands early on; final confirmation should be isolated.

An incumbent set-count integral was added as an explicitly **post-hoc secondary diagnostic**, not a promotion criterion and not evidence selected before V1/V2. The primary endpoint remains final WA under the same budget. The diagnostic cannot rescue a failed final-WA comparison.

## Frozen longer-budget check after completed holdout

Holdout at 20 s: 1451 -> 1452 sets, WA 156,098,725.265 -> 155,275,829.287 (-0.5272%). Seeds disagree in sign; file-cluster bootstrap includes zero, so no promotion. Without modifying the algorithm, measure 100 s on 12 members of the already-measured holdout, selected by the smallest SHA256("budget100:"+filename), seeds 17/29. Selection and hashes in `contact_plan_100.json`. This is a budget-robustness check, **not new unseen data**, and not a license to tune on the holdout. Same force binary; no build/test during timed measurement. Remain default off absent a clear gain.

## Final outcome

100 s check completed: baseline 484 sets, candidate 483; candidate waste +201,517.706 mm^2 (+0.4515%). Holdout win at 20 s did not confirm at the real budget. No default promotion. Further algorithm research requires a new declared study and fresh final evaluation data; these holdout results must not become a per-file policy.
