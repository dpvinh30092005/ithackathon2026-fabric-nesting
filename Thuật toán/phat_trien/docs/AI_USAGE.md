# AI tool usage

| Date | Tool | Scope | Purpose |
|---|---|---|---|
| 2026-12-08 | Claude Code (Claude Opus 5.5) | planning + scaffold | project setup |
| 2026-12-08 | Claude Code (Claude Opus 5.5, subagents) | solver C++ (geom, collide, validate, place, opt), Python tooling, docs | implementation under human-approved plan; outputs reviewed and benchmarked |
| 2026-12-12 | OpenAI Codex | seeded type-priority diversification, portable build, validated offline resume/archive, experiment tooling/tests/docs | local training/holdout experiments against the original solver; every saved layout checked against the contest rules |
| 2026-12-12 | OpenAI Codex | continued experiments: mixed block/item orders, independent workers, stagnation restarts, NFP contact projection moves, Unicode file paths | new disjoint train/holdout samples, comparison to original leader executable at equal budgets; exact geometry validation |
| 2026-12-13 | OpenAI Codex | fabric-dimension audit and training entrypoint guards | verified 1,000 canonical input hashes and dimensions, rechecked 1,204 layouts with the untouched leader checker, reject changed sheet sizes without modifying inputs |
| 2026-12-13 | OpenAI Codex | large-first alternating order experiments requested by user | cyclic large-piece ordering with small pieces deferred to fill earlier holes; fixed 500/500 split of the unchanged 1,000 official inputs, equal-time comparisons, geometry validation and multiset/order tests |
| 2026-12-13 | OpenAI Codex | corrected baseline provenance and disabled original-solver reruns at user's instruction | original source verified unchanged; prior assistant-generated reference layouts frozen and labeled separately from leader-supplied files; only development solver runs authorized going forward |
| 2026-12-14 | OpenAI Codex | user-requested paired original-leader vs NFP-contact evaluation on 800 varied-cloth JSONs | identical per-case input hashes; frozen leader executable SHA pinned; simultaneous single-thread processes; both outputs independently checked on each input's own L/W |
