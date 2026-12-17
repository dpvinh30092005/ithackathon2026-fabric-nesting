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
| 2026-12-15 | OpenAI Codex | D3-L0 A/B, [verification record](../research/lookahead.md) | Implemented opt-in two-placement lookahead, synthetic fixtures and an offline comparison runner. Verified native regressions, serialized layouts and build isolation. No six-case experiment or production activation. |
| 2026-12-15 | OpenAI Codex | [D3-L0-C](../research/lookahead.md#d3-l0-c-closeout) | Ran the approved six-case matched construction screen once, reconciled validation and recorded the NO-GO. No production activation. |
| 2026-12-17 | OpenAI Codex | [Plan v1.5](../AI/decisions_log/12_15/Fabric_Nesting_Implementation_Plan_v1.5.md) and [Research History v1.0](../research/Fabric_Nesting_Research_History_v1.0.md) | Consolidated historical evidence, updated the L0 closeout and documented decisions and approval boundaries. Documentation only, with no new benchmark runs. |
