# AI tool usage

| Date | Tool | Scope | Purpose |
|---|---|---|---|
| 2026-12-08 | Claude Code (Claude Opus 5.5) | planning + scaffold | project setup |
| 2026-12-08 | Claude Code (Claude Opus 5.5, subagents) | solver C++ (geom, collide, validate, place, opt), Python tooling, docs | implementation under human-approved plan; outputs reviewed and benchmarked |
| 2026-12-12 | Claude Code (Claude Opus 5.5, subagents) | test bench UI (tools/ui/, docs/UI.md) | design and spec by the team with Claude; server and page written by subagents, reviewed and run on real data |
| 2026-12-12 | Claude Code (Claude Opus 5.5, subagent) | improvement study (docs/ALGO.md §14, research/imp_*.py, default-off prototype knobs in solver/src/opt, main.cpp, place/portfolio.cpp) | benchmarks and analysis to rank candidate improvements; decisions left to the team |
| 2026-12-14 | Claude Code (Claude Opus 5.5, subagent) | robustness on statement-only instances (docs/ALGO.md §14.14: solver/src/geom/fit, NFP vertex cap, fallback angles, no-fit proof, one-set floors in place/portfolio, tests) | implementation and benchmarks on the synthetic and training sets; decisions left to the team |
| 2026-12-15 | Claude Code (Claude Opus 5.5, subagent) | headroom and ML analysis (docs/ALGO.md §14.15, research/headroom_*.py; 30 short solver runs on 10 files for seed noise) | analysis of existing bench results; no solver code changed; decisions left to the team |
| 2026-12-15 | Claude Code (Claude Opus 5.5, subagent) | phase-2 speed profile (docs/ALGO.md §14.16: gprof and counter profiles, inline exact fmin/fmax in collide/state/gls, bounded overlap proxy `collide::addOverlapBelow`, test knobs `--p1-threads`/`--p1-cap` in main.cpp) | profiling, result-preserving speed-ups proven byte-identical at fixed work, measurements; decisions left to the team |
| 2026-12-15 | Claude Code (Claude Opus 5.5, subagent) | ESICUP held-out benchmark (tools/esicup_convert.py, tools/tests/test_esicup_convert.py, solver smoke run on the converted files) | converter and tests written by a subagent; no solver code changed; decisions left to the team |
| 2026-12-15 | Claude Code (Claude Opus 5.5, subagent) | phase-2 compression study (docs/ALGO.md §14.17: empty-IFP fix `fitContainer`/`minFitLength` in opt/explore, step/split/adoption knobs and `State::splitCost`, tests `opt_step0`/`opt_compress`, research/p2c_compare.py) | implementation, sparrow comparison (read only, no code copied), A/B benchmarks on the training, synthetic and ESICUP sets; decisions left to the team |
