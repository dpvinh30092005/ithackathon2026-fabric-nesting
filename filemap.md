# filemap

- `docs/benchmarks/phase3e-c2-g/` — fresh Off, Uniform and Ranked diagnostic evidence. Raw process rows, layouts, logs and runtime bundles stay under `runs/`.
- `experiments/csharp/src/{FailureDestroy,Candidate,FailureMode,FailureStats,RetainedState}.cs` — failure-conditioned cluster alternatives in the existing LNS loop. Use `--phase lns-failure-random` or `--phase lns-failure-ranked`. Construction remains the default.
- `experiments/csharp/tests/FailureDestroyTests.cs` — seeded worker traces, all-pairs blocker checks, rollback, quantity and publication fixtures.
- `experiments/csharp/bench/phase2.py --c2-g --contrast` and `bench/phase3_report.py --dest` — guarded four-input screen and matched comparisons in a new directory.

- `docs/benchmarks/phase3-csharp/` — LNS, adaptive repair, vector-contact experiments and equal-budget comparisons.

- `docs/benchmarks/phase2-csharp/` — frozen C1 results, run metadata and reproduction commands for the 531-set C# construction baseline.

- `experiments/csharp/src/` — .NET 8 geometry, checkpoints and constructive solver. Use `input.json output.json [--safe-only] [--threads 2] [--seed 1] [--time 60]`, `--inspect input.json` or `--validate input.json layout.json`. Use `-` for stdout. Construction shares a 12-second cutoff from process entry in the 60-second configuration.
- `experiments/csharp/bench/phase2.py` — replays the pinned 30 inputs with four concurrent processes and saves paired per-file scores, validator results and profile counters under `runs/`. Use `--safe-only` to measure the initial constructor independently.
- `experiments/csharp/tests/` — geometry, pinned-input, clearance and checkpoint tests. Run `dotnet test tests/Nesting.Tests.csproj -c Release` from `experiments/csharp/`. The pinned suite reads `runs/audit-fd5ae264.zip` or the path in `NEST_AUDIT_ZIP`.
- `experiments/sparrow-e0/` — isolated, locked Rust fixed-container separation worker and geometry/separation contract tests. [E0-A setup and verification](experiments/sparrow-e0/README.md) covers offline builds, limits and evidence.
- `experiments/csharp/src/Sparrow*.cs`, `experiments/csharp/tests/SparrowExperimentTests.cs` — opt-in `--phase e0-sparrow` process adapter, original-vector validation boundary and contract tests. The normal constructor remains the default.

- `README.md` — build/run/check instructions, headline results (public face of the repo)
- `CLAUDE.md` — commands and rules for agents
- `docs/SPEC.md` — problem statement, architecture, geometry decisions, definition of done
- `docs/PLAN.md` — ordered tasks with tier, dependencies, status
- `docs/ALGO.md` — chosen algorithm (task 3)
- `docs/data-report.md` — dataset statistics (task 2)
- `docs/results.md` — benchmark results (task 8)
- `docs/img/` — example layout SVGs rendered by `tools/viz.py` for `docs/results.md`
- `docs/proposal/S1.md` — draft of the registration proposal (task 9)
- `docs/proposal/S1_vi.md` — final Vietnamese proposal (form S1: A, B1–B6), replaces S1.md; numbers traced in hidden `src:` comments
- `docs/proposal/S1_en.md` — English version of `S1_vi.md` (same sections, tables, figures from `img/en/`, references [1]–[30]); hidden `src:` comments kept verbatim
- `docs/proposal/S1_vi.docx`, `docs/proposal/S1_en.docx` — Word proposals built on the official form (Mẫu S1 only, guidance removed, A2 filled, B1–B6 from the Markdown); `S1_vi.pdf`, `S1_en.pdf` — Word PDF exports for review (all four written by `tools/proposal/build_docx.py`)
- `docs/proposal/figures.md` — proposal figures: captions in Vietnamese and English, data sources, key numbers, selection rules (written by `tools/proposal/make_figures.py`)
- `docs/proposal/img/` — proposal figures: `vi/figNN_<name>.png` and `en/figNN_<name>.png` (300 dpi, same figures in Vietnamese and English) and the shared `fig06_min_gap.csv` (cache of exact minimum gaps per output)
- `docs/proposal/style_guide.md` — writing rules for the S1 proposal (impersonal academic Vietnamese, Proposition/Proof form, hedging, terminology), with the sources consulted
- `docs/proposal/research_notes.md` — sourced notes for S1: proposal structure per section, industry/Vietnam facts, recent nesting literature, novelty gaps
- `docs/AI_USAGE.md` — AI tool usage declaration log
- `docs/REFERENCES.md` — references (papers, code) with verified DOI/arXiv links, grouped by solver phase
- `design/DESIGN.md` — Vercel Geist design tokens + guidelines (third-party, light theme); source of truth for UI
- `THIRD_PARTY.md` — third-party code and licences
- `solver/` — C++ core (src/geom, src/collide, src/place, src/opt, src/validate, src/io, third_party)
- `tools/` — Python checker, stats, bench, viz, tests
- `scripts/` — build and helper scripts
- `scripts/build.ps1` — configure + build Release (Ninja, CLion MinGW) into `build/`
- `CMakeLists.txt` — targets `nest`, `nest_tests`, static lib `clipper2`; binaries + `libwinpthread-1.dll` to `build/`
- `solver/src/main.cpp` — CLI entry: phase 1 portfolio → validated publish → phase 2 `opt::improve` (strict validate before each write), watchdog, summary line; opt-in `--dump-shapes <file>` writes each type's orig / colShape / nfpShape and exits
- `solver/src/geom/` — vec, polygon ops (area, centroid, distance, point-in-polygon), safe miter offset + outward simplification with optional vertex cap (`offset`), inscribed poles
- `solver/src/geom/fit` — rotated-bbox extent, `fitSlack`, `scanFit` (fallback angle for a piece that fits the sheet at no policy angle; Lipschitz proof that it fits at no angle), ALGO §14.14
- `solver/src/collide/` — placed `Shape`, `collide()` (AABB → poles → filtered edges → containment), pole-based `overlapProxy` (phase-2 hot loop), uniform `Grid` (not thread-safe)
- `solver/src/validate/` — strict validator (gap ≥ 1.0001 on original shapes, rigid-fit self-check, bounds, sets) + `dropViolatingSets`
- `solver/src/io/problem` — input model: per-type orig/col/nfp shapes (nfpShape capped at 48 vertices), angle policies + fallback angles, `noFit` (ub_gap = 0), A_set, ub, ub_gap, `coarseCopy` (convex ≤ 12-vertex shapes)
- `solver/src/io/layout` — write output JSON (%.12f) and parse it back for `--validate`
- `solver/src/place/deadline.hpp` — shared `Deadline` (steady_clock + cancel flag)
- `solver/src/place/nfp` — `Kinds` (type × angle), NFP via staged Minkowski union, thread-safe lazy `NfpCache`
- `solver/src/place/blf` — `Layout`, NFP bottom-left-fill with incremental strip regions, `assignSets`
- `solver/src/place/portfolio` — 16 variants, per-variant N-search, `runPortfolio` (keeps strip layouts for phase 2; one-set floors on coarse and exact shapes first, coarse N-search on heavy inputs, ALGO §14.14)
- `solver/src/opt/state` — phase-2 `State` (pieces in a strip, overlap weights), `Params` + `setParam` (`--param k=v`), deterministic `Rng`
- `solver/src/opt/gls` — `searchPosition` (sampling + coordinate descent), `separate` (guided local search until overlap-free)
- `solver/src/opt/explore` — strip-shrink explorers, `improve` (multi-thread workers, sharing, stall), publishes N via callback; GeoNest-style failure-aware repair prototype `faRepair` / `faKick` (NFP `Inserter`, pockets), off by default (`--param faMode`, ALGO §14.13)
- `solver/tests/test_main.cpp` — C++ unit tests (`nest_tests`), grouped by module
- `tools/tests/layout_gen.py`, `tools/tests/test_cpp_validator.py` — random layouts; C++ validator vs checker.py agreement
- `solver/third_party/Clipper2/` — Clipper2 1.5.4 include/src + LICENSE
- `solver/third_party/nlohmann_json/` — nlohmann/json 3.12.0 `nlohmann/json.hpp` + LICENSE.MIT
- `tools/requirements.txt` — Python deps
- `tools/checker.py` — contest checker (rigid fit, sheet bounds, 1 mm gap via STRtree + GEOS distance, set completeness); CLI + `check(input, output)`
- `tools/stats.py` — dataset statistics over `data/raw/train` → `docs/data-report.md`
- `tools/tests/test_checker.py` — pytest suite for the checker (statement examples, failure cases, large real-piece layouts, runtime)
- `tools/bench.py` — run the solver over many files (parallel, timeout), validate with checker, CSV + summary (headline: total waste area WA, the contest metric) in `runs/<ts>_<label>/`, `--compare` against an earlier run (WA delta per file, n gained/lost)
- `tools/gen_instances.py` — deterministic generator of statement-valid synthetic instances (held-out set, nothing from training data), 9 families tagged in file name / piece ids (circles, mixed, concave, high-vertex, many types, few large, strips, other sheets, no-fit → n = 0). Held-out set: `python tools/gen_instances.py --seed 2026 --count 60 --out data/synth/`; bench it with `python tools/bench.py --data data/synth --all ...`
- `tools/tests/test_gen_instances.py` — generator validity (simple, CCW, ≤ 6 decimals, limits), determinism per seed, nest.exe + checker smoke on a circle+concave instance
- `tools/esicup_convert.py` — converts the public ESICUP / sparrow strip-packing instances (`data/external/esicup/`) to contest inputs in `data/external/esicup_contest/` (scale to W = 1500, L = 6000, one set = full demand, `_L2`/`_L3` variants when < 1 set fits at 80 %, skips duplicates and no-fit instances); held-out benchmark only
- `tools/tests/test_esicup_convert.py` — converter tests: checker loader parses the output, empty layout valid, `_L2` variant, duplicate / no-fit skips, determinism
- `tools/proposal/make_figures.py` — proposal figures fig01–fig10 from bench runs, inputs, `nest --dump-shapes`, research CSVs and git log (`--run`, `--run-p1`, `--out`, `--lang vi|en|all`; all text from one string table, English figures checked for leftover Vietnamese); picks example files by rule
- `tools/proposal/build_docx.py` — builds `docs/proposal/S1_{vi,en}.docx` + PDF from `S1_{vi,en}.md` on the official form `01 - Hồ sơ đăng ký IT Hackathon.doc` (opened read-only via Word COM; needs Windows + Word, pywin32, python-docx)
- `tools/viz.py` — layout → SVG (y flipped, colour per set, violations in red), `--html` demo page
- `tools/tests/test_bench_viz.py` — tests for bench/viz (fake solver, timeout, compare incl. WA deltas and old-CSV compatibility)
- `docs/UI.md` — test bench UI spec: runner, API, page design
- `tools/ui/server.py` — test bench UI backend: stdlib HTTP server, job store in `runs/ui/`, solver runner with live stderr parse, JSON API, static page
- `tools/ui/static/` — test bench page (index.html, app.css tokens from design/DESIGN.md, app.js)
- `tools/ui/static/fonts/` — optional local Geist woff2 files
- `tools/tests/test_ui_server.py` — tests for the UI server (fake solver: live fields, cancel, timeout, upload sanitizing, 413, restart, path traversal)
- `tools/tests/fixtures/` — statement example input and n=1 / n=2 outputs
- `tools/tests/` — pytest tests (`test_checker.py`, `test_placeholder.py`)
- `research/` — task 3 Python prototypes (BLF, NFP, GLS PoC), C++ collision micro-bench; raw numbers in `research/results.md`. Not part of the solver.
- `research/imp_logs.py`, `imp_compare.py`, `imp_time.py` — improvement study (ALGO §14): solver-log timelines, run comparison by total WA, sets published after a time cut
- `research/imp_pairs.py`, `imp_blocks.py` (+ `imp_pairs.csv/.out`, `imp_blocks_*.csv/.out`) — ALGO §14 candidate A: pair-block densities and Python BLF with pair blocks / perturbed orders
- `research/fa_compare.py` — ALGO §14.13: compare bench runs on any data set (total WA, sets, excess with per-file L, `--min-base-n`, `--same-n0`)
- `research/headroom_features.py` (→ `headroom_features.csv`) — ALGO §14.15: generic statement features and offset areas (round 0.5, Steiner, miter 0.501) per training file
- `research/headroom_oracle.py` (+ `headroom_oracle.out`) — ALGO §14.15 item 1: oracle (best run per file) vs mean run over groups of existing bench runs, same-config noise, per-config means, seed noise from runs `*_headroom_seed1..3`
- `research/headroom_variants.py` (+ `headroom_variants_abE0.out`) — ALGO §14.15 item 2: phase-1 variant win counts, fixed subsets, cross-validated selectors (cost-sensitive tree, logistic regression; numpy only), phase-1 time
- `research/headroom_bound.py` (+ `headroom_bound.out`) — ALGO §14.15 items 3–4: WA decomposition against the area bound, fraction of set n + 1 outside the sheet by A_set quartile, colShape slack
- `research/p2c_compare.py` — ALGO §14.17: phase-2 compression A/B: total WA, sets, continuous score WAc with paired standard error, mean excess of the first unsolved N
- `.gitattributes` — LF everywhere, CRLF for `.ps1`
- `data/raw/` — training dataset (gitignored)
- `data/external/` — downloaded public benchmark data (gitignored): `esicup/` raw sparrow files, `esicup_contest/` converted by `tools/esicup_convert.py`
- `data/synth/` — held-out synthetic set from `tools/gen_instances.py --seed 2026 --count 60` (regenerate, do not commit)
- `out/`, `runs/` — solver outputs and bench runs (gitignored)

### D1-A isolated research

- `solver/src/opt/joint_constraints.{hpp,cpp}` and `joint_compact.{hpp,cpp}` — displacement graph, contact windows and isolated candidate validation
- `solver/tests/test_joint_compact.cpp` — mathematical, geometric and cancellation fixtures
- `research/joint_compact.cpp` and [experiment record](research/joint_compact.md) — reference snapshot capture and matched GLS evaluation, closed without promotion

### D2-P0 isolated profiling

- `research/directional_profile.{hpp,cpp}` and [measurement report](research/directional_profile.md) — baseline timing, weighted event replay and offline translation probes
- `solver/tests/test_directional_profile.cpp` — P01–P08 fixtures for observation and replay

### D3-L0 restricted construction

- `solver/src/place/blf.cpp` — private D3_LOOKAHEAD hooks, isolated branch copies and one-successor construction
- `research/lookahead.hpp` and `research/lookahead.cpp` — experimental interface, counters and fixed-target control/treatment drivers
- `research/lookahead_run.py` — frozen manifest, Windows supervision, independent checks and accounting
- `solver/tests/test_lookahead.cpp` and [verification record](research/lookahead.md) — deterministic L0-A/B fixtures, frozen L0-C protocol and NO-GO closeout

### D3-M1-A complementary construction

- `research/motif.hpp` and `research/motif.cpp` — token accounting, bounded partner selection, witness checks and certification
- `solver/src/place/blf.cpp` — isolated D3_MOTIF sequence bridge and checked insertion
- `solver/tests/test_motif.cpp` and [verification record](research/motif.md) — synthetic fixtures, parity, independent validation and review proposals
- `research/motif_driver.cpp` and `research/motif_run.py` — opt-in five-arm process, frozen manifest, supervision and separate ordering/contact gates. See [B0 protocol](research/motif.md#d3-m1-b0).

### Implementation plan and research history

- [Implementation Plan v1.5](AI/decisions_log/12_15/Fabric_Nesting_Implementation_Plan_v1.5.md) — active architecture, correctness requirements, research decisions and approval gates
- [Research History v1.0](research/Fabric_Nesting_Research_History_v1.0.md) — investigation records, evidence limits, reusable components and reconsideration criteria

### S1 publication · 18 December 2026

- [publication.hpp](solver/src/io/publication.hpp) and [publication.cpp](solver/src/io/publication.cpp) — checked sibling staging and same-directory CLI output replacement.
- [test_publication.cpp](solver/tests/test_publication.cpp) — isolated fault, concurrency, cancellation and watchdog fixtures.
- [S1-publication.md](docs/S1-publication.md) — defect reproduction, implementation, verification, platform limits and reference identity.

### S2 capacity qualification · 18 December 2026

- [capacity.hpp](solver/src/io/capacity.hpp) — original-geometry interval area, separated expansion capacity and initial target hint.
- [test_capacity.cpp](solver/tests/test_capacity.cpp) — arithmetic, parser, cancellation, exact-fit and target-selection checks.
- [check_capacity.py](solver/tests/check_capacity.py) — synthetic witness generation, decimal reference and independent serialized checks.
- [S2-bounds.md](docs/S2-bounds.md) — source inventory, mathematical proof, evidence and unresolved qualification limits.

### 18 December 2026 · S2-Q

- [S2-Q.md](docs/S2-Q.md) — local scoring, serialized clearance and boundary-contact qualification.
- [test_s2q_scoring.py](tools/tests/test_s2q_scoring.py) — translation, complete sets, penalties and strict comparison regressions for checker and bench.
- [test_s2q_boundary.cpp](solver/tests/test_s2q_boundary.cpp) — standalone contact probe using existing BLF, IFP, proxies and native certification.
- [check_s2q.py](solver/tests/check_s2q.py) — synthetic inputs, decimal oracle and independent serialized reader checks.
