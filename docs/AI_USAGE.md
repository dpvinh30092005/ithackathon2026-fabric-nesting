# AI tool usage

| Date | Tool | Scope | Purpose |
|---|---|---|---|
| 2026-12-08 | Claude Code (Claude Opus 5.5) | planning + scaffold | project setup |
| 2026-12-08 | Claude Code (Claude Opus 5.5, subagents) | solver C++ (geom, collide, validate, place, opt), Python tooling, docs | implementation under human-approved plan; outputs reviewed and benchmarked |
| 2026-12-10 | Codex | C# experiment, phases 1A and 1B | Authorized geometry foundation, independent validator, serialized checkpoints and tests against the pinned C++ outputs. |
| 2026-12-11 | Codex | C# constructive solver | Safe packing, NFP and BLF portfolio, construction tests and paired benchmark. |
| 2026-12-13 | Codex | C# Phase 3 experiment | Mutable repair state, LNS and ALNS, selective vector contacts, targeted tests and benchmark comparison. |
| 2026-12-13 | Codex | C# Phase 3E research | Implemented and tested failure-conditioned destroy selection inspired by [GeoNest](https://arxiv.org/html/2609.38863v1). Compared fresh Off, Uniform and Ranked on four pinned inputs. No external solver code imported. |
| 2026-12-13 | Codex | E0-A0–A2 | With user-confirmed reuse and AI clearance, integrated unmodified Sparrow and Jagua via an isolated Rust worker, added opt-in C# supervision and tested synthetic contracts. See [E0-A](../experiments/sparrow-e0/README.md) and [notices](../THIRD_PARTY.md). No E0-B quality screen. |
| 2026-12-12 | Claude Code (Claude Opus 5.5, subagents) | test bench UI (tools/ui/, docs/UI.md) | design and spec by the team with Claude; server and page written by subagents, reviewed and run on real data |
| 2026-12-12 | Claude Code (Claude Opus 5.5, subagent) | improvement study (docs/ALGO.md §14, research/imp_*.py, default-off prototype knobs in solver/src/opt, main.cpp, place/portfolio.cpp) | benchmarks and analysis to rank candidate improvements; decisions left to the team |
| 2026-12-14 | OpenAI Codex | D1-A isolated C++ research targets, fixtures and [report](../research/joint_compact.md) | Implemented coordinated horizontal compaction and ran the approved four captures and eight component evaluations. Documented timing failures and the decision to close D1-A. Production solver unchanged. |
| 2026-12-14 | OpenAI Codex | D2-P0 isolated profiling, replay fixtures and [report](../research/directional_profile.md) | Measured four matched pairs of baseline searches and checked ten conflicting states with offline probes. No production optimization policy changed. |
