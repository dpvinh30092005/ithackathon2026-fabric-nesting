# AI tool usage

| Date | Tool | Scope | Purpose |
|---|---|---|---|
| 2026-12-08 | Claude Code (Claude Opus 5.5) | planning + scaffold | project setup |
| 2026-12-08 | Claude Code (Claude Opus 5.5, subagents) | solver C++ (geom, collide, validate, place, opt), Python tooling, docs | implementation under human-approved plan; outputs reviewed and benchmarked |
| 2026-12-12 | Claude Code (Claude Opus 5.5, subagents) | test bench UI (tools/ui/, docs/UI.md) | design and spec by the team with Claude; server and page written by subagents, reviewed and run on real data |
| 2026-12-12 | Claude Code (Claude Opus 5.5, subagent) | improvement study (docs/ALGO.md §14, research/imp_*.py, default-off prototype knobs in solver/src/opt, main.cpp, place/portfolio.cpp) | benchmarks and analysis to rank candidate improvements; decisions left to the team |
| 2026-12-13 | Claude Code (Claude Sonnet 5.5, orchestrating subagents) | compression phase (solver/src/opt explore/state, docs/ALGO.md §15) | read the repo, implement and A/B-test the compression phase, write ALGO §15; human reviewed the diff |
| 2026-12-13 | Codex | docs/proposal, scripts/proposal-evidence.ps1 | read supplied BTC registration/rules files; correct proposal claims and dates; add saved-benchmark evidence summary tooling; no new performance claim |
| 2026-12-13 | Codex | S1 proposal, verification appendix, CLI contract script | complete technical B1–B6; distinguish inherited baseline from branch additions; rebuild MSVC solver/tests, run 51936 C++ checks and 7 contract cases; no claim of nesting-score improvement |
| 2026-12-13 | Codex | geometry-guided GLS neighborhood, research/contact_* | implement projection-based collision-escape candidates; run development A/B with independent Python checker, retain negative v1 and evaluate fallback trigger; do not claim gains before holdout confirmation |
| 2026-12-13 | Codex | pole-force GLS and paired benchmarks | derive analytic proposal direction; run 352 checked solver executions across development, 40-file holdout and 100s confirmation; retain default off after non-confirmation; record all negative/positive results |
| 2026-12-13 | Codex | quarter-turn NFP reuse, shape ordering, C++ tests, proposal and offline report | implemented two opt-in modes and measured 240 checked runs; phase-1 time saving distinct from uncertain score effect |
| 2026-12-13 | Codex | offline presentation evidence page and guide | map benchmark/code evidence to presentation, preserve favorable and unfavorable cases, independently recheck four historical layouts; distinguish Vinh live UI from research A/B |
