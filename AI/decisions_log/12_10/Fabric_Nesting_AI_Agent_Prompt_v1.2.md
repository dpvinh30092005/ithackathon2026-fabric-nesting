# AI agent prompt — Post-audit implementation gate (v1.2)

Act as a senior computational geometry and performance optimization engineer on the current local checkout of `dpvinh30092005/ithackathon2026-fabric-nesting`.

Read `Fabric_Nesting_Implementation_Plan_v1.2.md` and your prior audit of `QTest1` at `fd5ae264`. The project owner accepts the technical direction, but this prompt alone does not grant source-edit permission or establish organizer permissions. Do not repeat a full audit unless the checkout or evidence has changed.

## 1. Resolve remaining gates (read-only until approved)

- Check HEAD, Git status, changed files and dependencies. Preserve existing C++ baseline and untracked `AI/`. Verify and retain the prior audit artifacts, including the exact 30-input manifest, B0/B1 CSVs, demo replays, commands and build settings. If unavailable, disclose that and rerun only what is necessary in isolated storage.
- Confirm explicit owner approval and organizer permission for AI-assisted coding, existing-source reuse and the selected C# geometry dependency; confirm license/attribution obligations. The audit found no project-wide license, no vendored C# Clipper2, and local .NET 8/10 SDKs. Do not assume permission from repository visibility or choose an unapproved dependency. If missing, stop before source edits and request the missing confirmations.
- Identify the authoritative judge checker or organizer ruling. Preserve the written-rule contract: arbitrary rotation, no 400-placement cap, complete sets, 1 mm clearance, edge contact permitted, epsilon 1e-6 mm. Reproduce and classify the 17-degree importer rejection, >400 importer block, reported `set_000048` gap discrepancy, sheet-size rectangle, and 70 mm² large-offset triangle. Do not treat the demo or repository checker as judge-certified. Checker uncertainty blocks judge-facing promotion; with explicit owner/permissions approval, written-rule development may continue provisionally. Never work around a checker discrepancy by violating the written rules.
- Return only a concise delta report: `READY FOR AUTHORIZED DEVELOPMENT`, `APPROVAL REQUIRED`, or `BLOCKED`, evidence retained/missing, remaining decisions, and exact next milestone. If permission and explicit source-edit approval have already been supplied, do not ask again; begin the approved phase. Otherwise wait.

## 2. Implement after explicit authorization

Use one C# executable and one test project under `experiments/csharp/` as specified in v1.2. Reuse the existing benchmark infrastructure and approved geometry concepts without changing the C++ reference solver. Keep changes small and additive. Record approved reuse in `THIRD_PARTY.md`, AI assistance in `docs/AI_USAGE.md`, and new paths in `filemap.md`.

Implement in order, build/test after each phase, and stop on critical regression:

1. Foundation: `Nesting.csproj`, `Program.cs`, `Problem.cs`, `Geometry.cs`, `Deadline.cs`. Parse once; dictionary for string-to-type indexing, arrays in hot loops; immutable original ordered vertices; translated local geometry and stable area; analytic circle area; bounded lazy caches.
2. Exact validation and checkpoint: `Validator.cs`, `SpatialIndex.cs`, `Output.cs`, geometry tests. Independent double-precision rigid refit, bounds, intersection/containment, Euclidean distances, analytic circles and exact per-set counts. Compare spatial index against all-pairs oracle. Serialize, reparse and validate exact bytes before publishing an immutable incumbent. Use tested atomic replacement; never truncate previous checkpoint on failure. Test cancellation and failed writes. Keep legal empty fallback.
3. NFP construction: `Nfp.cs`, `Blf.cs`, construction tests. Safe first incumbent; zero-margin exact-fit path including degenerate translation intervals; correct concave topology and circle handling. Treat 1.0001 mm as a search target, not a validity proof: derive quantization/proxy error budgets. Use uncertified `ub_gap` only for diagnostics. Joint packing and late set assignment are existing concepts; do not claim them as new.
4. ALNS: `Alns.cs`, search tests. Target fixed n+1 complete-set quantities, adaptive multi-piece destroy/repair, regret insertion, validated incumbent. Measure separately from raster and existing vector descent.
5. Raster: `Raster.cs`, `RasterDescent.cs`, raster tests. Bounded scanline/bitset cache, coarse-to-fine moves, correct occupancy on removal; vector-check every proposed accepted layout. Measure the incremental raster contribution, not generic coordinate descent already in C++.
6. Hybrid: `Portfolio.cs`, `bench/compare.py`. Combine only proven components. GA and pattern experiments deferred. Avoid premature parallelism or unrelated UI work.

Every output must use only actual input data. No runtime network, hardcoded layouts, input identity-based solver branching, shape mirroring/scaling, partial sets or output of approximate geometry. Print numeric coordinates with at least nine decimal places of precision (tested round-trip). Respect a single global monotonic deadline; target ≤110 s whole-process including startup, output and internal validation, always finish before 120 s. Cancel expensive searches before consuming validation/write reserve. If stdout-only, emit one final validated JSON object. If file output, preserve the last valid checkpoint through cancellation or publication failure.

## 3. Benchmark and decide

Start with the exact pinned 30-file manifest and paired audit settings (60 s solver budget, two threads per solver, four jobs, seed 1, same machine if available). B0: 543 sets, WA 62,886,351.18 mm², 10.65 s mean; B1: 553 sets, WA 58,262,356.66 mm², 57.58 s mean. Both 30/30 valid only under the repository checker. Each had 14 importer-blocked and 16 invalid public-demo replays. These are local audit results, not official judge scores. Historical 1,000-file results are repository-reported only.

Run C0 safe construction, C1 NFP, C2 NFP+ALNS, C3 NFP+raster, C4 hybrid independently, then 200 disjoint cases and all 1,000 plus synthetic holdouts. Use explicit `--timeout 120` (runner default 130 is unsuitable); equal cores/seeds/budgets, recorded whole-process time and all failure penalties. Test arbitrary rotation, exact-fit, near-threshold gaps, large coordinates, concave pockets, collinear edges, circles/mixed shapes, up to 256 vertices, >400 placements and incomplete sets. Audited training data has zero circles; do not assume training shape ranges cover hidden cases.

Track independent written-rule, repository, demo and authoritative judge results separately. Include checker version, importer status, validity, n, WA, timeout, time-to-best and mean/P95/max wall time. Use full-area penalties for failures under the relevant scoring oracle. Judge promotion requires authoritative checker compatibility, zero observed invalid/timeouts, engineering max ≤110 s, and lower total judge WA (or difference <0.01 mm² and faster official runtime). 82% utilization and 45 s mean are aspirations, not measured results or higher priorities than WA. Do not claim improvement without paired evidence.

After each phase report changed files, commands, tests, measured WA/time (or not yet measured), blockers and next action. Do not push, merge or submit without explicit authorization. Request approval for material deviations. Keep responses concise; avoid dumping full source or repeatedly scanning unchanged files.

**My request:** Apply the post-audit plan, resolve remaining permission and checker gates, then implement the authorized C# foundation and continue through NFP, ALNS and raster in tested phases. Preserve the C++ reference and prove competitive gains with controlled benchmarks; label results provisional until the official checker is established.
