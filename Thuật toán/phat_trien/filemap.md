# filemap

- `research/check_paired_layout_gaps.py`, `research/visuals/paired_leader_contact_set_000651_gap_audit.json` — all-pairs millimetre gap measurements on the exact two saved layouts shown in the comparison image

- `tools/stage_leader_contact_ascii.py`, `D:\Hackathon\leader_contact_20261214\` — byte-identical ASCII-path input mirror for paired legacy leader execution; the Vietnamese-path failed attempt is separately labeled

- `../doi_chung_co_dinh/` — fixed saved assistant-generated reference layouts; input/layout hashes recorded; never regenerated or presented as leader-supplied placement files

- `research/compare_leader_visual.py`, `runs/largefirst_leader_visual_20261213/` — compare saved measurements only; old leader references are assistant reruns, not supplied leader layouts; original solver execution removed at user's instruction
- `research/render_leader_largefirst.py`, `research/visuals/leader_vs_largefirst_*` — original leader vs alternating large-first layout, equal budgets, checker reports and PNG/SVG previews

- `scripts/train-largefirst.ps1`, `research/largefirst_split_20261213.json` — 500 tuning and 500 evaluation inputs for alternating large pieces first, deferred small-piece filling
- `tools/finish_largefirst.py` — finish the active authorized batch, lock the tuning winner before holdout, and save validated best results/report
- `build/nest_largefirst.exe` — experimental binary with `--large-first <area ratio>` and `--large-batch <copies per type per cycle>`; current recommended binaries kept separately
- `research/report_largefirst.py`, `docs/LARGE_FIRST_20261213.md`, `runs/largefirst_20261213/` — measured large-first experiments and report
- `research/render_largefirst.py`, `research/visuals/largefirst_*` — actual positive-case comparisons, drawn from validated measured layouts
- `runs/largefirst_20261213/largefirst_new_records.json`, `research/changes_largefirst.patch` — per-case attribution and code handoff patch relative to the untouched leader archive

- `tools/audit_dimensions.py`, `runs/fabric_dimension_audit_20261213.json`, `docs/FABRIC_DIMENSION_AUDIT_20261213.md` — canonical dimensions/hash audit and revalidation of 1,204 saved layouts with the untouched leader checker
- `tools/tests/test_dimension_guard.py` — training refuses a changed sheet before executing the solver and leaves inputs unchanged
- `tools/generate_multisize_dataset.py`, `data/generated_multisize/`, `research/generated_multisize_{manifest,split}.json` — 1,000 same-shape leader-schema cases with 14 explicit fabric-size strata
- `tools/make_multisize_benchmark_split.py`, `research/multisize_benchmark_split.json`, `scripts/train-multisize.ps1`, `docs/MULTISIZE_DATASET_20261213.md` — balanced 100-case stratified screening and multi-size train instructions
- `tools/report_multisize.py`, `docs/MULTISIZE_BENCHMARK_20261213.md`, `runs/multisize_20261213/` — WA, sets, and per-cloth-size screening summaries
- `tools/create_leader_comparison_table.py`, `data/leader_vs_contact_20261214/`, `research/leader_vs_contact_{manifest,split}_20261214.json` — 800 previously unused cases, 400/400 paired JSON inputs
- `tools/compare_two_solvers.py`, `tools/report_paired_comparison.py`, `D:\Hackathon\leader_contact_20261214\runs_paired\`, `docs/LEADER_VS_CONTACT_20261214.md` — simultaneous original-leader/contact solves on byte-identical inputs, 1,600 checker-validated outputs, WA/time reports by split and cloth size
- `research/render_paired_leader_contact.py`, `research/visuals/paired_leader_contact_*` — holdout visual from the largest paired WA gain, with both saved layouts rechecked

- `research/render_contact_example.py`, `research/visuals/nfp_contact_set_000835*` — actual leader/contact holdout layouts (11 vs 12 complete sets), PNG/SVG previews and checker reports

- `../README.md`, `../kiem_tra_ban_sao.json` — new bundle structure and verification of the untouched leader archive, source, samples and rule images
- `scripts/train-round2.ps1`, `research/round2_split.json` — continued experiments on 50 new tuning and 50 new holdout inputs
- `research/report_round2.py`, `docs/ROUND2_TRAINING.md`, `runs/round2_summary.json` — continued-experiment results generated from measured CSVs
- `research/changes_round2.patch`, `research/round2_production_sample.json` — code handoff patch and fixed two-input 16-thread/120-second smoke sample
- `../Chay.ps1` — run the NFP contact configuration and check the output
- `solver/src/opt/gls` — optional NFP contact projections clipped to inner-fit bounds, followed by original geometry collision checks
- `solver/src/opt/explore` — optional independent heterogeneous workers and stagnation restarts, retaining the validated incumbent
- `solver/src/place/blf` — optional mixed short-block and individual-copy orderings in expanded portfolios

- `README.md` — build/run/check instructions, headline results (public face of the repo)
- `CLAUDE.md` — commands and rules for agents
- `docs/SPEC.md` — problem statement, architecture, geometry decisions, definition of done
- `docs/PLAN.md` — ordered tasks with tier, dependencies, status
- `docs/ALGO.md` — chosen algorithm (task 3)
- `docs/data-report.md` — dataset statistics (task 2)
- `docs/results.md` — benchmark results (task 8)
- `docs/img/` — example layout SVGs rendered by `tools/viz.py` for `docs/results.md`
- `docs/proposal/S1.md` — draft of the registration proposal (task 9)
- `docs/AI_USAGE.md` — AI tool usage declaration log
- `design/DESIGN.md` — Vercel Geist design tokens + guidelines (third-party, light theme); source of truth for UI
- `THIRD_PARTY.md` — third-party code and licences
- `solver/` — C++ core (src/geom, src/collide, src/place, src/opt, src/validate, src/io, third_party)
- `tools/` — Python checker, stats, bench, viz, tests
- `scripts/` — build and helper scripts
- `scripts/build.ps1` — configure + build Release (Ninja, CLion MinGW) into `build/`
- `scripts/build-portable.ps1` — incremental direct g++ build with a supplied/portable compiler; no CLion or CMake required
- `scripts/python.ps1` — run Python tooling using local workspace dependencies
- `scripts/train.ps1` — run/resume offline tuning, holdout or full-dataset experiments
- `tools/experiment.py` — fixed disjoint samples, generic heuristic configurations, checkpoints verified against executable/data/options, ranking by WA
- `tools/keep_best.py` — revalidated offline best-layout archive across runs; never read by the solver
- `tools/tests/test_solver_resume.py`, `tools/tests/test_keep_best.py` — incumbent/input preservation and archive validation regressions
- `docs/EXPERIMENTS_20261212.md` — local experiment results, limitations, recommended commands
- `research/selected_120.json` — deterministic 10-input subsample of holdout for the 120-second smoke benchmark; experiment selection only
- `research/report_20261212.py` — generate the local experiment report from measured CSVs
- `research/render_comparison.py`, `research/comparison_set_000750.png` — actual-layout preview comparing 8 and 9 complete sets
- `research/baseline_set_000750.svg`, `research/best_set_000750.svg` — vector previews of the measured layouts
- `research/changes_20261212.patch` — source/text changes relative to the original project archive for review and handoff
- `CMakeLists.txt` — targets `nest`, `nest_tests`, static lib `clipper2`; binaries + `libwinpthread-1.dll` to `build/`
- `solver/src/main.cpp` — CLI entry: phase 1 portfolio → validated publish → phase 2 `opt::improve` (strict validate before each write), watchdog, summary line
- `solver/src/geom/` — vec, polygon ops (area, centroid, distance, point-in-polygon), safe miter offset + outward simplification (`offset`), inscribed poles
- `solver/src/collide/` — placed `Shape`, `collide()` (AABB → poles → filtered edges → containment), pole-based `overlapProxy` (phase-2 hot loop), uniform `Grid` (not thread-safe)
- `solver/src/validate/` — strict validator (gap ≥ 1.0001 on original shapes, rigid-fit self-check, bounds, sets) + `dropViolatingSets`
- `solver/src/io/problem` — input model: per-type orig/col/nfp shapes, angle policies, A_set, ub, ub_gap
- `solver/src/io/layout` — write output JSON (%.12f) and parse it back for `--validate`
- `solver/src/place/deadline.hpp` — shared `Deadline` (steady_clock + cancel flag)
- `solver/src/place/nfp` — `Kinds` (type × angle), NFP via staged Minkowski union, thread-safe lazy `NfpCache`
- `solver/src/place/blf` — `Layout`, NFP bottom-left-fill with incremental strip regions, `assignSets`
- `solver/src/place/portfolio` — 16 variants, per-variant N-search, `runPortfolio` (keeps strip layouts for phase 2)
- `solver/src/opt/state` — phase-2 `State` (pieces in a strip, overlap weights), `Params` + `setParam` (`--param k=v`), deterministic `Rng`
- `solver/src/opt/gls` — `searchPosition` (sampling + coordinate descent), `separate` (guided local search until overlap-free)
- `solver/src/opt/explore` — strip-shrink explorers, `improve` (multi-thread workers, sharing, stall), publishes N via callback
- `solver/tests/test_main.cpp` — C++ unit tests (`nest_tests`), grouped by module
- `tools/tests/layout_gen.py`, `tools/tests/test_cpp_validator.py` — random layouts; C++ validator vs checker.py agreement
- `solver/third_party/Clipper2/` — Clipper2 1.5.4 include/src + LICENSE
- `solver/third_party/nlohmann_json/` — nlohmann/json 3.12.0 `nlohmann/json.hpp` + LICENSE.MIT
- `tools/requirements.txt` — Python deps
- `tools/checker.py` — contest checker (rigid fit, sheet bounds, 1 mm gap via STRtree + GEOS distance, set completeness); CLI + `check(input, output)`
- `tools/stats.py` — dataset statistics over `data/raw/train` → `docs/data-report.md`
- `tools/tests/test_checker.py` — pytest suite for the checker (statement examples, failure cases, large real-piece layouts, runtime)
- `tools/bench.py` — run the solver over many files (parallel, timeout), validate with checker, CSV + summary in `runs/<ts>_<label>/`, `--compare` against an earlier run
- `tools/viz.py` — layout → SVG (y flipped, colour per set, violations in red), `--html` demo page
- `tools/tests/test_bench_viz.py` — tests for bench/viz (fake solver, timeout, compare)
- `tools/tests/fixtures/` — statement example input and n=1 / n=2 outputs
- `tools/tests/` — pytest tests (`test_checker.py`, `test_placeholder.py`)
- `research/` — task 3 Python prototypes (BLF, NFP, GLS PoC), C++ collision micro-bench; raw numbers in `research/results.md`. Not part of the solver.
- `.gitattributes` — LF everywhere, CRLF for `.ps1`
- `data/raw/` — training dataset (gitignored)
- `out/`, `runs/` — solver outputs and bench runs (gitignored)
