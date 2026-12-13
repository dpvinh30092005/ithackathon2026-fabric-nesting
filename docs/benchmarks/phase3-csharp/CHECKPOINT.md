# Phase 3A–3D manual commit checkpoint

**Ready for independent architecture review as an experimental checkpoint.** C2-L is the strongest measured C# quality configuration. Its saved layouts passed both local checkers. The benchmark reporting defect below must be resolved before using recovered runs to certify runtime or timeout compliance.

## Repository and scope

- Branch `QTest1`, HEAD `45563e1691246242f59d73e0fc2a6cdb5af4e022`, index empty. Local upstream `origin/QTest1` resolves to the same SHA, with 0 ahead and 0 behind. The branch configuration uses remote `origin` and merge ref `refs/heads/QTest1`. These are local observations.
- Phase 3A introduces worker-local state, stable piece slots, exact missing counts and lazy rebuild of the grid and feasible-region caches after removal or movement. Immutable published poses let workers start from validated incumbents. See SearchState.cs, Blf.cs, Nfp.cs, Output.cs and SearchTests.cs.
- Phase 3B adds fixed-policy LNS with random, frontier and cluster removal, BLF and best-fit repair, and repeated attempts to add exactly one complete set. The construction-only repeat arm supplies a matched-budget control. The opt-in restart and ejection modes are exploratory and do not have full-suite results. See Alns.cs, Construction.cs and Program.cs.
- Phase 3C adds adaptive operator weights, regret-2, diversification, selective rotations and a mixed-worker screen. Phase 3D adds bounded original-vector contacts and analytic circle tangencies. Serialized vector validation remains the publication gate.
- Phase 3 harness changes add configuration dispatch, run recovery, per-file records, paired reports and the C1 pocket profile. Changes to AI_USAGE.md and filemap.md document this scope. Clipper2 1.5.4 and its license, the original C++ solver, the Python checker and frozen C1 evidence have no diff. Use the frozen C1 revision for historical reproduction. The default C# phase remains construction.
- Preserve C2-L as `--phase lns --time 60 --threads 2 --seed 1` with the 12-second construction ceiling. The measured assembly is archived separately from the later Phase 3 assembly. The [review report](Phase3-review.md) records both hashes and the exact pinned input and checker provenance.

## Evidence for review

- [Phase 3 report with regression and source findings](Phase3-review.md)
- [Benchmark configurations and timing interpretation](README.md)
- [Aggregate results](comparison.csv), [per-file comparison](full/paired-arms.csv), [pairwise WA](pairwise.csv) and [operator totals](operators.csv)
- [Original diagnostics](diagnostic/paired-arms.csv), [mixed-worker screen](contrast/paired-arms.csv) and [C1 pocket profile](c1-pocket-profile.csv)
- [Both-checker revalidation ledger](revalidation.csv) and [historical SHA-256 inventory](SHA256SUMS.txt)

The prior Release run passed all 47 tests. Both local checkers passed 140 saved records, including reused diagnostic rows. No search or solver test was rerun during commit preparation. All 548 historical inventory entries matched before the documentation update. The original README bytes are in `runs/phase3-review-u90wtpo7/README-at-verification.md`. All benchmark summaries, metadata, raw rows, serialized layouts, input archives and binaries retain their existing bytes.

## Defects and review decisions

| Finding | Decision |
|---|---|
| Recovery sets `timeout=False` where the external result was lost, and the runner exit check substitutes 0 for missing wall time. | The C2-L data establish valid layout quality. Six cases have measured time and no observed timeout. The other 24 have unknown external wall time, exit status and timeout status. Preserve the legacy machine-readable evidence and consult the corrected ledger. Repair the reporting semantics before treating recovery as a timing gate. |
| C2-L and C2-A used older assembly hashes than the final source. | Freeze the archived bundles. The current Release assembly matches C2-F and the mixed screen. Treat 535 sets as evidence for the archived C2-L bundle and configuration. A cross-arm comparison on one final binary and a complete timing record are needed for promotion. |
| Internal `time_best_s` measures the latest accepted checkpoint, including eligible compactness improvements, and operator counters attribute a publication to the repair arm. | Use the counter for checkpoint timing, with the report's caveat. Direct evidence cannot isolate the effect of contact fallback on complete-set gains. |
| C2-A and C2-F trail C2-L on WA. Mixed workers missed the diagnostic gate. C2-L trails B0 by 2,631,053.47 mm². | Retain all arms as experimental evidence. The gap blocks a performance claim, while the verified C1 improvement supports a historical checkpoint. |
| Authoritative checker and competition deployment remain unresolved. | Local acceptance is provisional. Judge-facing promotion requires authority and environment verification. |

These findings permit a manual experimental checkpoint after review. Timing and deployment certification remain open.

## Exclude from the commit

- The unrelated deletion of `AI/skill/SmartPark-Coding-Skill-v1.0.md` and the three untracked planning or skill files under `AI/`. Leave them in place for their owner.
- `runs/` in full, including `audit-fd5ae264.zip`, run-local binary bundles, paired raw records, logs, layouts and the initial review directory. Keep the archive available to reviewers with workspace access. A clone carries the compact exports and checksums only.
- Generated `bin/`, `obj/`, `TestResults/`, Python caches, temporary checkpoint files and local dependency or IDE state. Existing ignore rules cover generated directories and run artifacts.

## Suggested commit message

> Checkpoint C# Phase 3 complete-set repair experiments
>
> Add worker-local repair state, immutable validated incumbents, basic and
> adaptive LNS, and selective original-vector contacts. Keep construction
> as the default and publish only independently validated complete sets.
>
> Preserve the 30-input benchmark comparison, configuration provenance,
> regression results and architecture review. Archived C2-L reaches 535 sets
> with 65,517,404.66 mm² WA. External timing remains unknown on 24 cases,
> the B0 quality target remains unmet, and organizer validation is pending.

## Exact commit inventory

Include these 54 paths in the manual commit.

```text
docs/AI_USAGE.md
docs/benchmarks/phase3-csharp/CHECKPOINT.md
docs/benchmarks/phase3-csharp/Phase3-review.md
docs/benchmarks/phase3-csharp/README.md
docs/benchmarks/phase3-csharp/SHA256SUMS.txt
docs/benchmarks/phase3-csharp/c1-pocket-profile.csv
docs/benchmarks/phase3-csharp/comparison.csv
docs/benchmarks/phase3-csharp/contrast/C2-A2/meta.json
docs/benchmarks/phase3-csharp/contrast/C2-A2/paired.csv
docs/benchmarks/phase3-csharp/contrast/C2-A2/summary.json
docs/benchmarks/phase3-csharp/contrast/paired-arms.csv
docs/benchmarks/phase3-csharp/diagnostic/C1-R/meta.json
docs/benchmarks/phase3-csharp/diagnostic/C1-R/paired.csv
docs/benchmarks/phase3-csharp/diagnostic/C1-R/summary.json
docs/benchmarks/phase3-csharp/diagnostic/C2-A/meta.json
docs/benchmarks/phase3-csharp/diagnostic/C2-A/paired.csv
docs/benchmarks/phase3-csharp/diagnostic/C2-A/summary.json
docs/benchmarks/phase3-csharp/diagnostic/C2-F/meta.json
docs/benchmarks/phase3-csharp/diagnostic/C2-F/paired.csv
docs/benchmarks/phase3-csharp/diagnostic/C2-F/summary.json
docs/benchmarks/phase3-csharp/diagnostic/C2-L/meta.json
docs/benchmarks/phase3-csharp/diagnostic/C2-L/paired.csv
docs/benchmarks/phase3-csharp/diagnostic/C2-L/summary.json
docs/benchmarks/phase3-csharp/diagnostic/paired-arms.csv
docs/benchmarks/phase3-csharp/full/C1-R/meta.json
docs/benchmarks/phase3-csharp/full/C1-R/paired.csv
docs/benchmarks/phase3-csharp/full/C1-R/summary.json
docs/benchmarks/phase3-csharp/full/C2-A/meta.json
docs/benchmarks/phase3-csharp/full/C2-A/paired.csv
docs/benchmarks/phase3-csharp/full/C2-A/summary.json
docs/benchmarks/phase3-csharp/full/C2-F/meta.json
docs/benchmarks/phase3-csharp/full/C2-F/paired.csv
docs/benchmarks/phase3-csharp/full/C2-F/summary.json
docs/benchmarks/phase3-csharp/full/C2-L/meta.json
docs/benchmarks/phase3-csharp/full/C2-L/paired.csv
docs/benchmarks/phase3-csharp/full/C2-L/summary.json
docs/benchmarks/phase3-csharp/full/paired-arms.csv
docs/benchmarks/phase3-csharp/operators.csv
docs/benchmarks/phase3-csharp/pairwise.csv
docs/benchmarks/phase3-csharp/revalidation.csv
experiments/csharp/bench/phase2.py
experiments/csharp/bench/phase3_report.py
experiments/csharp/bench/pocket_profile.py
experiments/csharp/bench/recovery.py
experiments/csharp/src/Alns.cs
experiments/csharp/src/Blf.cs
experiments/csharp/src/Construction.cs
experiments/csharp/src/Nfp.cs
experiments/csharp/src/Output.cs
experiments/csharp/src/Program.cs
experiments/csharp/src/SearchState.cs
experiments/csharp/src/VectorContacts.cs
experiments/csharp/tests/SearchTests.cs
filemap.md
```
