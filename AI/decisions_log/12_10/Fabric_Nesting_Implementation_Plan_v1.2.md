# IT Hackathon 2026 — Fabric Nesting Implementation Plan

**Version:** 1.2 — 2026-12-10 (post-audit revision)  
**Status:** Initial audit received — APPROVE WITH CHANGES; revised strategy recommended. Explicit source-edit authorization and competition/source/dependency permissions remain pending. Official checker compatibility blocks judge-facing promotion.  
**First implementation direction:** C# shared geometry/validation foundation → NFP construction → ALNS → Raster Coordinate Descent  
**Repository:** https://github.com/dpvinh30092005/ithackathon2026-fabric-nesting

## 1. Purpose and evidence

Build a competitive, offline solver for irregular two-dimensional packing with repeated complete product sets, arbitrary rigid rotation and minimum Euclidean separation. Prioritize official total Waste Area (WA), then official runtime. A robust, independently checked C# implementation is the first development direction; replacing the existing C++ submission is conditional on measured results, not a requirement in itself.

Evidence and its status:

| Source | Use | Status |
|---|---|---|
| `02 - Đề thi IT Hackathon 2026.docx`, pp. 1–5 | Official written rules, format, scoring, training data | Primary specification |
| Presentation screenshots 86–92, 2026-12-10 | WA, placement, rigid transforms, checker, input | Clarifications and numerical recommendations |
| Presentation screenshots 93–94 | Raster, SVG, circle pitfalls; offline and anti-hardcoding rules | Clarifications |
| Presentation screenshots 95–96 | Aggregate scoring, penalties, hidden seed | Clarifications |
| Presentation screenshot 97 | AI/tools/source, scope, hardware, website limits | Questions only; no answers established |
| `Pasted text.txt` — local AI agent audit of `QTest1` at `fd5ae264` | Fresh 30-file benchmark, source paths, checker discrepancy, dataset counts | Agent-reported measurements; underlying local artifacts not independently inspected in this revision |
| [Repository algorithm notes](https://github.com/dpvinh30092005/ithackathon2026-fabric-nesting/blob/main/docs/ALGO.md) and [reported results](https://github.com/dpvinh30092005/ithackathon2026-fabric-nesting/blob/main/docs/results.md) | Historical reference for architecture and benchmark | Prior review; agent must verify against checkout |

Other references: [official demo](https://it-hackathon-2026.vercel.app/), [dataset repository](https://github.com/miqua2308/ITHackathon.git). The local agent reports a fresh C++ baseline run; this revision uses its audit rather than independently executing the repository. No C# solver or alternative performance result is established. The written rules remain the development specification; do not silently impose contradictory demo restrictions. Record disagreement and obtain authoritative judge clarification before promotion.

## 2. Requirements and scoring contract

| Item | Contract |
|---|---|
| Fabric | 6000 × 1500 mm as specified; parse `L` and `W` from JSON rather than hardcode |
| Area | 9,000,000 mm² for the specified sheet |
| Shape | Simple polygons (including concave, no holes) or analytic circles |
| Polygon input | 3–256 CCW vertices; collinear edges allowed; adjacent vertices distinct |
| Set | Up to 30 types, 40 physical pieces per complete set |
| Rotation | Any angle in [0, 2π); no reflection, scaling, vertex reordering or deformation |
| Clearance | Minimum Euclidean distance 1 mm between all pieces, regardless of set |
| Fabric boundary | Touching allowed; no 1 mm clearance required at the outer fabric edge |
| Checker epsilon | 1e-6 mm, using double precision and fitted rigid copies |
| Runtime | Finish strictly before 120 s for every input; over-time cases are penalized |
| Output | JSON object containing `placements`; complete sets only |
| Offline | No network access during judged execution; no prebuilt layouts selected by input identity |

For type `i` with quantity `q[i]` and area `A[i]`:

```text
Af = L * W
As = sum(q[i] * A[i])
WA(n) = Af - n * As
U(n) = n * As / Af
```

Use original polygon area (shoelace formula, absolute value / 2) and analytic circle area (`Math.PI * r * r`), not inflated/simplified/raster area. For numerical stability, translate polygon coordinates to a local origin before the shoelace sum; use compensated summation if necessary.

### 2.1 Ranking and correct objective

For each test, `n` is the number of distinct valid complete `set_id` values. If the solution is invalid or exceeds the time limit, the scored result is `n=0` and `WA=Af`. `{"placements":[]}` is legal, but incurs full WA and should be the last resort if no nonempty verified incumbent exists.

Across the suite, minimize:

```text
TotalWA = sum(Af[t] - valid_completed_sets[t] * As[t])
```

On invalid/timeout cases use zero completed sets. If total WA differs by less than 0.01 mm², runtime breaks the tie according to the organizer's still-pending timing procedure. Do not substitute mean sets, mean utilization, per-test rank count, or a weighted WA/runtime score for official total WA. Extra sets on larger-set-area inputs may contribute more to aggregate improvement than extra sets on smaller-set-area inputs.

For a single input, more complete sets always improve mathematical WA; the official 0.01 mm² tolerance still applies when determining a score tie. Among same-`n` intermediate layouts, compactness, accessibility of free space and candidate insertion feasibility are useful search signals, not official score improvements. Validity is an acceptance gate for the incumbent. An invalid search state may exist internally but must never become output.

### 2.2 Bounds and stopping

- Nominal area bound: `floor(Af / As)`. Use as a diagnostic; do not prune or claim optimality if numerical rounding or checker boundary tolerance could change the result.
- A conservative mathematical bound under checker boundary tolerance uses `(L+2*eps)*(W+2*eps) / As` (floored with a justified upward numerical allowance). Shape areas must not be overestimated when using this to prune. If uncertain, keep a looser bound or skip pruning.
- Optional stronger bound: expand each piece by half the accepted minimum separation `(1-eps)/2`; expanded interiors cannot overlap, and they fit within the correspondingly expanded tolerated sheet. Use only a provably conservative lower bound on expanded piece area and upper bound on expanded sheet area. Do not use the convex Steiner formula as an exact concave-offset formula. Approximate bounds without proof may guide search, not certify optimality. Specifically, the existing `tools/bench.py` perimeter-based `ub_gap` is diagnostic only; do not use it for hard pruning, infeasibility claims or early optimality exit. An approximate outward offset area is not a safe lower bound merely because it is conservative for collision search.
- Stop immediately if a certified feasible upper bound is reached. Otherwise use a measured stall policy and deadline; neither establishes mathematical optimality.

### 2.3 Checker interpretation and numerical safety

Use the host's suggested initial internal values: `gap=1.0001 mm`, optional fabric boundary margin `0.0001 mm` for heuristic candidates, `epsilon=1e-6 mm` for official-rule emulation. Keep a configurable boundary margin: it is NOT a compulsory rule and may prevent exact-fit pieces. The zero-margin exact-fit fallback must be checked with the official tolerance. Do not add a full cutting gap at fabric boundaries.

Separate three numerical policies: (1) official acceptance `distance >= 1 - 1e-6`, (2) initial heuristic target `1.0001 mm`, and (3) proxy/quantization error budget. The agent reports NFP grid spacing `0.0001 mm`, equal to the entire suggested extra clearance. Derive a conservative error bound from both shapes, offsets, rounding and rotations before relying on a proxy; otherwise vector-check candidates directly. Make gap/scale/proxy policy part of cache identity. Do not treat the suggested margin as a proof of validity. Use zero fabric margin with original geometry for exact fits; include exact-clearance contacts where appropriate, without deliberately exploiting checker epsilon. Validate contacts with original vectors or analytic circles. Preserve original ordered coordinates for rigid refitting, but perform geometric calculations in a translated local frame; avoid cancellation from large local offsets. Use stable centering and compensated area summation where necessary.

Keep immutable original vertices in their original order. Internally store each polygon as type index + rotation + translation, not accumulated vertex edits. Reconstruct final points from the original local geometry with a single rigid transform in double precision. JSON output must preserve at least nine decimal places of precision (use a tested invariant-culture fixed-nine-or-more-decimal numeric writer, or round-trip doubles with equivalent absolute precision, never strings for coordinates). Validate the serialized/reparsed output; compare against the official checker's reconstructed rigid copies, not only the search proxy. Non-finite coordinates are invalid.

Presentation screenshot 91 and the written rules contain inconsistent wording about the consequence of a missing vertex. Adopt the stricter policy: any incomplete polygon or incomplete set makes a candidate ineligible for submission. Confirm actual checker behavior during audit.

## 3. Baseline: historical reference and reproduction

Historical repository baseline as reported in the preceding research (attributed to commit `022afa6`, Ryzen 7 4800H, 1,000 training inputs). Audit the commit, exact metric definitions, flags, hardware and data before accepting these numbers. They are rounded repository-reported results, not independently reproduced measurements.

| Metric | Phase 1 only | Full baseline (reference) |
|---|---:|---:|
| Valid files | 100% | 100% |
| Total complete sets | 17,871 | 18,374 |
| Mean complete sets | 17.871 | 18.374 |
| Mean utilization | 76.84% | 79.21% |
| Total WA (approx. mm²) | 2,084,480,000 | 1,871,420,000 |
| Mean WA (approx. mm²) | 2,084,480 | 1,871,420 |
| Mean runtime (s) | 5.11 | 57.56 |
| Max runtime (s) | 12.50 | 57.73 |
| Timeouts | 0 | 0 |

Prior review attributes the baseline to C++17, Clipper2, NFP + Bottom-Left Fill (BLF), conservative geometry preprocessing, discrete rotation portfolios, spatial indexing, parallel construction and Guided Local Search (GLS). The full solver reportedly gained 503 sets; 532/1000 instances did not gain a set in Phase 2. The two historical runtime runs had different concurrency settings. Do not use their time ratio as a controlled speedup.

### 3.1 Fresh paired development baseline (local agent audit)

Audit checkout: `QTest1` at `fd5ae264`, matching local `main` and `origin/main` at audit time. The agent built unchanged source in temporary storage; tracked tree reportedly unchanged; untracked `AI/` left untouched. Preserve it. The old commit `022afa6` was unavailable and historical raw CSVs absent; the historical table above remains context only.

| Metric | B0: phase 1 | B1: full C++ |
|---|---:|---:|
| Cases | 30 | 30 |
| Repository checker valid | 30/30 | 30/30 |
| Complete sets | 543 | 553 |
| Mean utilization | 76.71% | 78.42% |
| Total WA (mm²) | 62,886,351.18 | 58,262,356.66 |
| Mean wall time (s) | 10.65 | 57.58 |
| Max wall time (s) | 12.73 | 57.68 |
| Timeouts | 0 | 0 |
| Public demo replay invalid | 16 | 16 |
| Public demo replay importer-blocked (>400 placements) | 14 | 14 |

The same 30 inputs, Ryzen 7 7735HS, GCC 16.2 `-O2`, four concurrent jobs, two solver threads per job, seed 1, 60-second solver budget. Wall time includes process startup/output and excludes the external checker. B1 adds one set on 10 inputs and ties 20; saves 4,623,994.52 mm² (7.35%) at about 5.41× mean runtime. Agent reports 51,925 native checks and 86 Python tests passed. These results are measured by the local agent, not rerun by this document's author; repository-checker WA is provisional, not official judge WA.

### 3.2 Source reuse and audit evidence

| Source path (agent-reported location at audited commit) | Existing functionality or issue |
|---|---|
| `solver/src/io/problem.cpp:37,110` | Original vertices, indexed types, conservative collision proxies, circumscribed 32-gon circle search, offset bound |
| `solver/src/place/portfolio.cpp:66` | 16 BLF variants |
| `solver/src/place/blf.cpp:103,292` | Integer interval shrink excludes exact-fit placements; joint packing and deferred set-ID assignment |
| `solver/src/place/nfp.hpp:25` | NFP integer scale and hole cutoff |
| `solver/src/opt/gls.cpp:47`, `solver/src/opt/explore.cpp:202` | Existing GLS, swaps, vector coordinate descent, angle refinement and n+1 strip shrinking |
| `solver/src/validate/validate.cpp:44` | Original polygons and analytic circles |
| `solver/src/main.cpp:115` | Checkpoint writer may truncate destination after rename failure |
| `tools/checker.py:53` | Area cancellation for large coordinate offsets |
| `tools/bench.py:74,130` | Uncertified perimeter gap bound; default 130 s timeout |

The novel experiments are adaptive multi-piece destroy/repair and raster move evaluation, not generic coordinate descent, joint-set placement, spatial indexing or rotation caching. Reuse approved concepts and infrastructure; avoid blind ports or unrelated changes.

Persist the agent's evidence before temporary storage disappears: audit-results.json, demo-B1.json and corresponding B0 replay results (if present), B0/B1 results.csv, manifest.csv, run_audit.py, commands/build settings and relevant repro fixtures. The reported temporary root is `C:/Users/qtang/AppData/Local/Temp/fabric-readonly-audit-fd5ae264/`. These are local references, not files delivered with this plan. Copy to approved experiment evidence storage after authorization or ask the owner to retain them; if missing, rerun the pinned benchmark instead of inventing results. Revalidate only changed paths and unresolved issues, not the entire completed audit, unless HEAD or configuration differs.

### 3.3 Checker reconciliation — mandatory promotion gate

Track four distinct results: independent written-rule vector validator; repository Python checker; public demo importer/worker replay; authoritative judge checker (pending). Keep validity, n, WA, error and checker version per oracle; classify importer blocks separately from geometric invalidity. Do not declare an official score from the first three. Never silently drop rejected or blocked cases from reports.

Agent-reported discrepancies to reproduce with minimal fixtures:
- Legal 17-degree triangle rejected by public importer; arbitrary rotation is allowed by the brief.
- More than 400 placements blocked by public importer; written rules contain no such cap.
- `set_000048`, placements 3 and 6: demo reports clearance violation; GEOS reportedly measures 1.08145033 mm on demo-imported contours. Preserve input/output and independent distance evidence, not just screenshots.
- Sheet-size rectangle: phase 1 returned n=0; repository checker accepts exact-fit n=1, WA=0.
- Triangle of area 70 mm² translated near local coordinates 10^9: Python checker reported zero used area. Verify stable translated-frame area independently.

Request authoritative offline checker/version or organizer ruling; pin it and run the same serialized outputs through the differential suite. Until then, label all results provisional. Do not limit rotations or placements, or alter geometry to satisfy apparent demo bugs, without explicit rule clarification. Permission to develop after approval is separate from judge-facing acceptance; checker uncertainty blocks promotion, not authorized written-rule experiments. If a confirmed judge implementation conflicts with the written specification, report it and obtain a ruling before adopting any workaround.

C++ remains the immutable comparison candidate, **not a judge-certified fallback**. Each C# run must construct its own valid incumbent from the actual input; do not return precomputed baseline placements. Any runtime use of C++ as a hybrid fallback requires separate approval, offline packaging, shared time budget and authoritative checker compatibility.

## 4. Competing algorithm portfolio

These are hypotheses, not demonstrated improvements. The first implementation prioritizes A then B; C and D are deferred independent experiments. Existing C++ vector coordinate descent is part of B1; B must isolate the value of rasterized move evaluation and not claim coordinate descent itself as novel.

| ID | Approach | Hypothesis | Main risk |
|---|---|---|---|
| A | NFP + Adaptive Large Neighborhood Search (ALNS) | Large coordinated moves unlock an additional complete set where GLS stalls | Repair cost, poor neighborhoods |
| B | Rasterized Coordinate Descent (RCD) | More candidate evaluations per second through cached scanlines/bitsets | Discretization can miss narrow feasible placements |
| C | Genetic / evolutionary ordering + NFP decoder | Discover stronger construction sequences and orientations | Full-layout decoding too expensive |
| D | Complementary pattern packing + integer selection | Repeated multi-type motifs reduce search cost and geometric waste | Rigid clusters can obstruct joint packing |

### 4.1 Shared construction: NFP + BLF

For fixed orientations, the No-Fit Polygon represents forbidden relative translations. Build it using a verified polygon Minkowski/offset procedure with the proper anchor, sign, holes and scale. A concave Minkowski result may have multiple rings and holes; preserve topology and validate against known concave interlocking cases. An inner-fit region or direct exact bounds check enforces fabric containment. For circle proxies use circumscribed polygons or analytic handling; never rely on an inscribed polygon to enforce clearance. Any proxy used to certify free space must be demonstrably conservative; otherwise treat it only as a proposal and apply the vector validator.

Construct candidates from feasible contact points, NFP boundaries/intersections and fabric contacts. Include zero-width/height feasible translation intervals and boundary-only configurations; do not shrink the inner-fit region unconditionally. Add a direct original-vector exact-fit path that does not depend on a nonempty quantized polygon region or a proxy fitting inside the fabric. Preserve feasible small concave pockets; any hole cutoff is a search heuristic, never proof of infeasibility. Use bottom-left or compactness/length scoring with diversity. Initial rotation bank may include 0/90/180/270°, 45° variants and hull-edge-aligned angles; evaluate rather than assume optimal. Add promising neighboring angles on demand. Rotations of circles are redundant. Cache by type and angle, not by physical piece copy.

Use `n`-targeted construction with a fixed quantity vector (`n*q[i]`), or progressively increase counts. Allow pieces from different product sets to interleave. Set identity is an accounting requirement, not a requirement that pieces be adjacent. If every type count equals `n*q[i]`, assign valid set IDs after packing. Never export partial copies. If a construction attempt stops early, retain a previously validated complete-set incumbent or salvage a verified complete subset.

### 4.2 A — ALNS (first improvement implementation)

Start with the best feasible construction `n`. Make the main search objective the feasibility of `n+1` complete sets inside the fixed sheet, not merely prettier arrangements at the same `n`. Create a separate mutable search state; incumbent remains immutable.

Algorithm sketch:

```text
incumbent = best_valid_construction()
while time remains and certified upper bound not reached:
    target = incumbent.n + 1
    working = clone(best working state or incumbent)
    enqueue missing pieces to reach target quantities
    choose destroy operator; remove selected placed pieces
    choose repair operator; reinsert removed and missing pieces
    if all target counts present and geometry valid:
        atomically publish validated candidate if better
        reset search for next target
    else:
        score working state (missing area/count, violations, compactness)
        optionally accept it for diversification, never as incumbent
    update operator rewards; periodically restart from incumbent
return incumbent
```

Destroy operators: rightmost/frontier region, poor local free-space utilization, related neighboring pieces, large/difficult shapes, random removal, concavity-aware cluster. Start with 5–20% removal for ordinary neighborhoods; larger perturbations after measured stalls. Repair operators: NFP BLF, best-fit, regret-2 insertion, randomized order and local angle refinement; add raster-assisted repair when B is ready. Regret is second-best minus best insertion cost; handle zero/one feasible candidate explicitly. Use placed/missing quantity accounting to avoid dropping pieces or double-counting missing queues.

Keep `OperatorStats` indexed by operator enum; use time-normalized improvement rewards or an adaptive weighted selection. Initial rewards may be 20 for an additional valid set, 5 for meaningful internal feasibility/compactness progress, 1 for accepted diversity, 0 otherwise. Start with smoothing and a minimum exploration probability. These are tuning parameters, not proven values. Do not let a same-set compactness reward displace a better official result.

Acceptance: lexicographic feasible output comparison; internal simulated-annealing/threshold acceptance is optional and must use a consistent fixed-target feasibility score. Test `construction + ALNS` alone before combining with raster search. Measure additional valid sets, WA gain, time-to-best and operator hit rate.

### 4.3 B — Rasterized Coordinate Descent (second improvement implementation)

Research lead: [Umetani and Murakami, Coordinate descent heuristics for the irregular strip packing problem of rasterized shapes](https://arxiv.org/abs/2104.04525). Use compressed row and column intervals and/or `ulong` bitsets to evaluate candidate translations cheaply; support disconnected scanline runs for concavities.

Initial resolution candidates: 4 mm coarse, 1 mm intermediate, 0.5 or 0.25 mm for selective local refinement. Do not allocate all high-resolution masks and orientation combinations eagerly. At 1 mm the raw sheet bitset is about 1.125 MB before row padding; finer grids scale quadratically in memory. Generate masks lazily, bound cache memory, use region-limited fine refinement and benchmark interval vs bitset representations.

Implement shift-aware bitset intersection with correct carry and row clipping; coordinate descent alternates x/y searches, includes candidate jumps to contacts, and optionally local rotation proposals. Separate search masks from original geometry. For fast rejection, a coarse conservative raster may falsely reject feasible candidates; a nonconservative raster may propose invalid candidates. Neither may certify a submission alone. Verify candidate clearance using original vectors and analytic circles before incumbent publication. Model half-gap dilation or a consistent relative-gap mask; don't accidentally double the required gap. Maintain occupancy correctly when removing a shape (rebuild dirty rows or use counts, especially if overlap is allowed internally).

Compare raster-only construction and raster-assisted ALNS repair against the same NFP+ALNS budget. If raster pruning misses near-boundary feasible positions, retain exact/NFP contact search as an escape path.

### 4.4 C — Genetic ordering (deferred experiment)

Encode type priorities/order, orientation choices and optional placement policy. Use a cached NFP decoder. Prefer compact repeated-type chromosomes over hundreds of individual genes. Seed with existing constructive portfolio orders. Initial population 12–24, elites 2–4, mutation 15–30%; test bounded decoding and stop by shared deadline. Compare for fixed target `n` using feasibility then occupied length; validate successful layouts and record WA. No claim of improvement until measured. If rebuilding full layouts is expensive, defer this experiment.

### 4.5 D — Complementary patterns (deferred experiment)

Generate geometry-derived multi-type patterns from each input, search interlocking shapes/orientations and translational periods. Preserve original transform per component. Unlike fixed same-set tiling, a motif can mix types across sets. Pattern count vector `a[i,j]`, usage `x[j]`, complete-set constraint `sum_j(a[i,j]*x[j]) = n*q[i]`, objective `max n`. An integer selection model alone does not prove fit: place all patterns in the sheet and validate every original component. OR-Tools CP-SAT (if permitted) or bounded custom integer search is optional; use offline dependencies only. Benchmark as specialized strategy, not default. Prior report suggests simple pair clustering/set tiling underperformed joint packing; confirm this before investing further.

## 5. C# design and integration

### 5.1 Project layout (post-audit decision)

Use one executable and one test project, not a multi-project rewrite:

```text
experiments/csharp/
  src/
    Nesting.csproj
    Program.cs
    Problem.cs
    Geometry.cs
    Deadline.cs
    Validator.cs
    SpatialIndex.cs
    Output.cs
    Nfp.cs
    Blf.cs
    Alns.cs
    Raster.cs
    RasterDescent.cs
    Portfolio.cs
  tests/
    Nesting.Tests.csproj
    GeometryTests.cs
    ConstructionTests.cs
    SearchTests.cs
    RasterTests.cs
  bench/
    compare.py
  README.md
```

Reuse `tools/bench.py`, existing checker fixtures and the C++ executable where compatible; adapt via an experiment-side wrapper instead of changing baseline behavior. Record approved reuse in `THIRD_PARTY.md`, AI assistance in `docs/AI_USAGE.md` and new paths in `filemap.md`. Preserve user changes and untracked `AI/`.

Agent reports local .NET 8 and 10 SDKs, vendored C++ Clipper2 1.5.4 (Boost) and nlohmann/json 3.12.0 (MIT), no project-wide license found and no vendored C# Clipper2. This does not grant source reuse or establish judge runtime support. Choose the approved .NET runtime (8 or 10) and specifically approved C# geometry library/version before editing. Use `System.Text.Json`, `System.Numerics` where appropriate, and tested C# Clipper2 only if permitted and available offline. Optional packages need separate justification. Pin dependency versions and licenses; release build, offline packaging and no dependency fetch during judged runs.

### 5.2 Parse once, convert to indexed immutable geometry

Example starting point (illustrative C#, not tested repository code):

```csharp
using System.Text.Json;
using System.Text.Json.Serialization;

public sealed record Input(
    [property: JsonPropertyName("L")] int Length,
    [property: JsonPropertyName("W")] int Width,
    [property: JsonPropertyName("pieces")] PieceInput[] Pieces);

public sealed record PieceInput(
    [property: JsonPropertyName("id")] string Id,
    [property: JsonPropertyName("quantity")] int Quantity,
    [property: JsonPropertyName("vertices")] double[][]? Vertices,
    [property: JsonPropertyName("radius")] double? Radius);

public readonly record struct Point2(double X, double Y);
public readonly record struct Pose(int TypeId, double Angle, double X, double Y);
public readonly record struct RotationKey(int TypeId, int AngleId);
public readonly record struct NfpKey(int A, int AngleA, int B, int AngleB);
public readonly record struct RasterKey(int TypeId, int AngleId, int ResolutionId);
```

```csharp
using var stream = File.OpenRead(inputPath);
var input = JsonSerializer.Deserialize<Input>(stream)
    ?? throw new InvalidDataException("Missing input");
var typeIndex = new Dictionary<string, int>(StringComparer.Ordinal);
for (int i = 0; i < input.Pieces.Length; i++)
    typeIndex.Add(input.Pieces[i].Id, i);
// Validate dimensions, counts, finite coordinates, shape discriminant, etc.
// Build immutable PieceType[] with original points, local geometry and area.
// Use arrays indexed by TypeId inside hot loops; no repeated string lookup.
```

For each piece type, precompute area, local-origin transform, centroid (if useful), perimeter, AABB, convex hull, edge vectors/edge AABBs, bounding circles and candidate angles. Do not assume centroid is inside a concave polygon. Any inner circle used for rejection must be certified contained in the shape. Store quantities in `int[]`. Preserve a separate original-geometry buffer for output and validation. Area/bounds functions and model validation should be the first testable deliverables.

Use per-input lazy caches, immutable cached arrays and explicit memory budgets:

```csharp
Dictionary<RotationKey, RotatedShape> rotationCache;
Dictionary<NfpKey, NfpGeometry> nfpCache;
Dictionary<RasterKey, RasterShape> rasterCache;
```

Types above are design placeholders to implement. NFP keys must also distinguish scale, margin and proxy policy if caches mix those settings. Canonical angle IDs avoid floating-point-key instability. Shared caches require thread-safe publication (e.g. bounded `ConcurrentDictionary<Key, Lazy<Value>>` or precompute); avoid redundant expensive factory execution and remove failed/cancelled entries safely. Each worker owns mutable placement and spatial state. Cache by input geometry/type in the current run, never by test identity to retrieve a saved solution.

### 5.3 Spatial index and collision pipeline

Use a uniform grid with a starting 128 mm cell size; benchmark 64/128/256. Sparse dictionary `(cellX,cellY) -> placed IDs` is simple; a dense flattened grid may be faster for the fixed sheet. Insert each piece into every covered cell; query candidate AABB expanded by required clearance, deduplicate IDs with integer stamps, update cells on removal/move. Never reject or skip a pair based on an uncertified proxy.

Broad phase: grid → AABB minimum separation → optional certified bounding-circle bounds. Narrow phase:

- Polygon/polygon: detect boundary intersections and containment (including full containment with no intersecting edges); otherwise compute minimum segment-to-segment Euclidean distance. Support concave and collinear cases.
- Circle/circle: center distance minus both radii; compare to the required gap (squared center-distance test may avoid square roots).
- Circle/polygon: test center containment and edge distance minus radius, including intersecting/contained cases.
- Boundary: polygon extrema against rectangle, circle center ± radius. No compulsory fabric-edge cutting gap.

Use `double` for geometry; avoid `System.Numerics.Vector2` (single precision) in checker-facing calculations. For narrow phase use robust segment intersection/orientation predicates and finite checks; do not confuse integer proxy precision with the official epsilon. An edge BVH or precomputed edge AABB pruning can accelerate expensive 256-vertex cases. Use a separate final validator, ideally with a broad phase independently tested against an all-pairs oracle on small inputs.

### 5.4 Output and checker compatibility

For each type bucket with exactly `n*q[i]` poses, assign IDs `1..n`, each with `q[i]` copies of that type. A set can be spatially distributed. Polygons serialize all original vertices transformed once via `Q = T + Rot(theta)*P` (or equivalent local-origin transform); circles serialize only `center`. Output shape:

```json
{"placements":[{"set_id":1,"piece_id":"R1","vertices":[[0,0],[60,0],[60,80],[0,80]]}]}
```

This illustrates the schema only; it is a valid complete output only if the input requires exactly one such piece per set. Never include debug fields or logs in the JSON stream unless the official interface explicitly permits them. Use stderr or separate benchmark artifacts for diagnostics. Match actual invocation/output conventions discovered in audit.

Independent validator should check IDs/types, exact counts per set, shape discriminant, all vertices and order, finite coordinates, rigid transform (best-fit rotation+translation using centered complex/dot-cross correlation), exact fitted geometry bounds and all pair clearances. Reparse serialized output and run this validator on the geometry that will be submitted. A single fault rejects the candidate and triggers the previous verified checkpoint; no export of malformed or partial layout. When available, official checker is the acceptance oracle in tests. Do not assume a website upload is the only checker mechanism.

### 5.5 Solver contracts and incumbent

```csharp
public interface INestingSolver
{
    string Name { get; }
    NestingResult Solve(NestingProblem problem, SearchContext context);
}
```

`SearchContext` contains the global monotonic deadline, cancellation token, seeded RNG, worker budget and shared immutable geometry. `NestingResult` holds immutable poses, completed sets, validation status, WA, utilization, elapsed/time-to-best and diagnostics. The coordinator owns a synchronized incumbent; publish only after serialization, reparse, independent rigid refit, vector validation and complete count verification. Prefer the higher complete-set count; same-count compactness can guide internal search. Official runtime comparison is between completed runs, not between candidate discovery timestamps.

Initialize with legal empty JSON. Serialize each proposed improved incumbent into immutable bytes, reparse those exact bytes, rigid-refit and validate them, then publish bytes and metadata as a single immutable snapshot. For file I/O, stage to a same-directory temporary file, flush/close, validate the staged content and atomically replace the destination using a tested platform-appropriate API. Never delete or truncate the old output if replacement fails; retain the last known-good bytes and report failure. Test failed writes, failed rename, cancellation during candidate validation and competing workers. Keep in-memory and disk checkpoint status explicit. If stdout-only, emit one final valid object; checkpoint internally. Write the already validated bytes at finalization, not a newly reconstructed unvalidated layout. Reserve measured time for serialization, checking, file publishing, worker shutdown and process overhead. Do not start expensive new work when the remaining deadline cannot support it.

## 6. Deadline management and adaptive portfolio

Use `Stopwatch` monotonic time and cooperative cancellation starting at program entry. Process startup/JIT may precede the stopwatch; the external benchmark measures whole-process wall time. If judge timing differs, adapt after clarification. Initial internal search schedule (proposed caps, not fixed delays):

| Stage | Cumulative wall-clock target | Notes |
|---|---:|---|
| Parse + preprocessing | 2 s | Size-dependent; lazy caches |
| Initial construction | 12 s | Publish first nonempty verified solution ASAP |
| ALNS / adaptive search | 77 s | Target additional complete sets |
| Raster / GLS-style refinement | 107 s | Optional; shared budget, not mandatory |
| Final validation + serialization | 110 s | Reserve based on measured worst-case latency |
| External safety buffer | 10 s | Target completion at or before 110 s; hard official limit 120 s |

These times are starting hypotheses. Run quick and quality modes (e.g. 15, 60, 110 s process targets) to measure quality/time tradeoffs. Baseline historical ~57.56 s does not justify always using the full allowance. Prefer early exit if the same score is reliably achieved. Set a conservative global search cutoff, check deadline in expensive loops and cache construction, bound worker shutdown, and reserve measured time for output, validation and process overhead. One worker must not run a private 110 s budget after others have already used the deadline. No blocking join past the reserved deadline; if noncooperative native calls are unavoidable, isolate/limit them or do not start them near cutoff.

Parallelize independent constructions only if hardware/thread budget allows; share immutable geometry and a validated incumbent. Avoid oversubscription when benchmark jobs run concurrently. For reproducibility, seed worker RNGs deterministically from an experiment seed and worker index, not test filename. The organizer's hidden seed and generator must not be sought or exploited. Candidate behavior may depend on actual geometry and quantities, not input identity.

## 7. Test and benchmark plan

### 7.1 Validation tests (before search optimization)

| Case | Expected |
|---|---|
| Empty placements | Valid, n=0, full WA |
| One/multiple complete sets; shuffled output order | Valid if geometry and counts match |
| Missing/extra piece, unknown type, partial set, missing vertex | Reject conservatively |
| Mirror, scaling, changed vertex order, NaN/Infinity | Reject unless coordinates genuinely satisfy an allowed rigid transform; non-finite always reject |
| Arbitrary rotation, large local offset, near-collinear polygon | Valid when rigid transform and geometry match |
| Distances 0, 0.999998, 0.999999, 0.9999995, 1.0, 1.0001 mm | Reject 0 and 0.999998; mathematically accept the remaining values under the written epsilon, subject to numerical representation at the exact threshold; avoid borderline generation in production |
| Containment and crossing polygons, concave pocket placement | Reject actual intersections/containment, allow genuinely separated pocket |
| Circle-circle, circle-polygon, tangency and thin gap | Analytic checks agree with checker |
| Exact fabric edge, just outside tolerance, circle near boundary | Honor no edge gap and checker tolerance |
| All pieces fit alone but no complete set fits | Valid fallback; prove optimal only with a valid bound |
| 256 vertices, 30 types, 40 pieces/set, >400 total placements | No artificial solver cap; benchmark time/memory; website limit pending |
| Tiny shapes with many repeated copies; large output; cancelled search | Deadline-safe validated output |
| Mixed-set interleaving and regrouping | Correct quantities in each exported set |
| JSON roundtrip and rigid refit | No precision-induced invalidity |
| Rectangle exactly L × W, circle exactly touching opposite sheet edges | Exact-fit branch retains feasible boundary contacts; rectangle witness n=1, WA=0 |
| 70 mm² triangle translated near 10^9 local coordinates | Stable area equals 70 mm²; report checker mismatch separately |
| 17° rigid triangle, >400 placements, reported `set_000048` gap case | Reproduce and classify public demo discrepancies; no solver cap or angle restriction under written rules |
| Forced rename/write failure, cancellation during validation | Previous validated checkpoint remains intact; no destination truncation |

Use deterministic geometric unit tests, randomized property checks (translation/rotation invariance within tolerance), checker differential tests and adversarial synthetic examples. Test degenerate edge contacts and overlapping masks under removal. Do not use approximate output as an acceptance oracle. The agent observed a 400-placement public-demo importer cap, not an established contest limit; do not impose it internally. Add separate analytic-circle-only and mixed circle/polygon fixtures, since the audited training corpus contained no circles.

### 7.2 Data and controlled experiments

- Development: the exact pinned 30-file audit manifest, rather than a new sample when comparing with B0/B1; include known difficult reference cases only as regression inputs, not special-case solver branches.
- Evaluation: 200 stratified cases disjoint from development; reserve unseen synthetic fixtures separately. Use validation/evaluation splits for tuning to limit overfitting.
- Final: all 1,000 published training inputs plus an independently generated synthetic holdout; hidden official cases remain unknown. The brief describes 6–16 types, 8–40 pieces/set and 52–75 vertices; the agent instead counted 6–16 types, 9–40 pieces/set, 4–96 vertices/polygon and zero circles on dataset commit `74dc598ba24ae50e4b483cc6d452a932927db66c`. Use the observed pinned dataset profile for benchmark stratification, the written full constraints for solver support; independently reproduce counts if the dataset changes. Include mixed circles, unusual angles, deep concavities, exact-fit shapes, impossible sets and unfamiliar dimensions within applicable rules.
- Pin source commit, build flags, dependencies, OS/hardware, fixed core/thread allocation, dataset hashes for benchmark provenance ONLY, seeds and time budget. Same machine and same checker versions for all solver candidates; record independent, repository, demo and official results separately. Official checker currently unresolved. Pass `--timeout 120` explicitly to the existing runner (reported default 130); verify external process termination and scored penalties. Reproduce the 60-second audit configuration first, then compare equal 15/60/110-second process targets as applicable. Measure cold end-to-end process time separately from microbenchmarks; run representative stochastic repeats. Use identical per-test runtime limits and record all failed attempts, not just best seeds. No network during solver run.

Ablations (measure independently before combining):

| ID | Candidate |
|---|---|
| B0 | Original C++ phase 1 |
| B1 | Original C++ full solver |
| C0 | C# safe constructive baseline |
| C1 | C# NFP constructive portfolio |
| C2 | C1 + ALNS |
| C3 | C1 + raster/RCD |
| C4 | C2 + raster-assisted repair/RCD |
| C5/C6 | Optional GA and pattern experiments, only after core milestones |

Run equal-budget comparisons (e.g. 15/60/110 s targets as appropriate) and compare against the original baseline's normal configuration. Record paired WA deltas by test. A hybrid must earn its complexity by outperforming its components; do not presume that combining all algorithms helps.

Raw result fields: `test_id, input_hash, solver, commit, seed, budget_s, threads, checker_id, checker_version, importer_status, valid, timeout, n, set_area, scored_wa, utilization, wall_ms, time_to_best_ms, peak_memory, error`. Unavailable judge metrics must be null/pending, not substituted with repository metrics. Report demo import blocks separately; apply full-area penalties for actual scored failures under the relevant scoring oracle. Input identity/hash is for benchmark records only. Optional diagnostics: collision checks, cache hit rates, cache bytes, operator attempts/improvements, best-incumbent timeline. Use a benchmark runner outside submission logic; calculate totals including full-area penalties. Report total/mean WA, paired wins/ties/losses, validity, timeout count, utilization, sets, mean/P95/max runtime, memory and time-to-best. Preserve raw results, not just rounded summaries.

### 7.3 Acceptance and target metrics

| Metric | Historical full baseline | Initial target (hypothesis) | Stretch (hypothesis) |
|---|---:|---:|---:|
| Validity | 100% (repository checker only) | 100% (judge target) | 100% (judge target) |
| Mean utilization | 79.21% | 82% | 85% |
| Total WA on 1,000 same-size tests | ~1.87142 B | ≤1.62 B | ≤1.35 B |
| Mean runtime | 57.56 s | ≤45 s | ≤30 s |
| Max runtime | 57.73 s | ≤110 s | ≤60 s |
| Timeouts | 0 | 0 | 0 |

The immediate 30-file provisional comparator is B1 = 58,262,356.66 mm² at 57.58 s mean under the pinned audit conditions. Lower WA on the same cases is evidence of improvement under the same checker only; do not compare the 30-file total to historical 1,000-file totals. Targets are not guarantees or prerequisites to claiming any improvement. Official victory: lower independently measured total WA (outside the 0.01 tie tolerance), or tied WA and faster official runtime. A lower-WA solver may win while taking longer; do not discard it solely for missing the aspirational mean-time target. For production promotion also require zero observed invalid outputs and timeouts in the validation suite, a measured whole-process maximum of 110 s (engineering safety gate), judge compatibility and no prohibited behavior. If a lower-WA candidate exceeds 110 s but is below 120 s, report the trade-off and optimize/review before production promotion; do not call it an official timeout. These observations do not prove future hidden-case validity. Retain the best approved candidate if experiments regress.

## 8. Implementation sequence and deliverables

| Phase | Work / exact planned files (under `experiments/csharp/`) | Exit criteria |
|---|---|---|
| 0 — Approval / evidence | Audit received; check HEAD, preserve artifacts, resolve edit permissions and request checker ruling | Explicit approval and permissions before code edits; checker status recorded |
| 1A — Foundation | `src/Nesting.csproj`, `Program.cs`, `Problem.cs`, `Geometry.cs`, `Deadline.cs` | Build, parse pinned inputs, translated-frame area, transforms and bounds tests |
| 1B — Exact validator / checkpoint | `src/Validator.cs`, `SpatialIndex.cs`, `Output.cs`; `tests/Nesting.Tests.csproj`, `GeometryTests.cs` | Differential fixtures, rigid-refit serialized bytes, exact counts, all-pairs parity, failure-safe checkpoint |
| 2 — NFP construction | `src/Nfp.cs`, `Blf.cs`; `tests/ConstructionTests.cs` | Safe first incumbent, exact-fit path, concave-hole/circle cases; C0/C1 vs B0/B1 |
| 3 — ALNS | `src/Alns.cs`; `tests/SearchTests.cs` | Fixed n+1 target, quantity-preserving repair; paired WA results (C2) |
| 4 — Raster descent | `src/Raster.cs`, `RasterDescent.cs`; `tests/RasterTests.cs` | Bounded memory, correct removal occupancy, vector validation; C3 independent ablation |
| 5 — Hybrid | `src/Portfolio.cs`, `bench/compare.py` | C4 vs independent components under equal budgets; 200-case disjoint evaluation |
| 6 — Final | All 1,000, synthetic holdouts, offline packaging and documented submission interface | Zero observed invalid/timeout, ≤110 s whole-process target, authoritative checker gate, total judge WA comparison |
| Optional | GA and pattern selection | Only after core milestones and measured benefit |

Implementation preference: small additive commits, tests at every phase, no unnecessary refactors, no UI unless required. Do not alter the original C++ algorithm to make its benchmark artificially worse. Do not automatically push, merge or submit. At each phase record commands, changed files, pass/fail results, unresolved issues and the next decision. If a phase fails, retain working checkpoints and report the blocker rather than masking it with fabricated data.

## 9. Pending organizer clarification / go-no-go

The presentation Q&A (screenshot 97) contains questions, not confirmed permission. Project owner must confirm permission for AI-assisted implementation and any reused source/third-party libraries before authorizing implementation. Source availability does not imply contest reuse permission. The original brief allows geometry libraries and internal representations generally; specific AI/tool/framework rules remain open. Determine licenses and attribution obligations independently.

Also confirm: CLI vs required website/app, final-round reuse restrictions, judge OS/CPU/RAM/core count, language/.NET runtime support, compiler/dependency packaging, source vs JSON submission, exact timing start/end and whether checker time is included, official offline checker availability, and the reported >400-piece website issue. Until clarified, do not assume extra cores or network; treat 120 s as whole-process maximum and keep solver independent of the website. Hardware/UX uncertainties need not block authorized local experiments, but unresolved AI/source/dependency permissions block implementation; unresolved authoritative checker, judge packaging, timing or submission requirements block judge-facing promotion. The agent reports no project-wide license: obtain owner permission for reuse and verify third-party licenses; do not infer permission from public visibility. If AI assistance is disallowed, stop agent implementation and follow the organizer's rules.

## 10. Research leads and decisions

- General search terms: irregular strip packing, fixed-bin irregular packing, nesting repeated shapes, No-Fit Polygon, Minkowski sum, raster coordinate descent, overlap minimization, ALNS destroy-and-repair, regret insertion, evolutionary nesting, cutting-stock pattern generation.
- Raster coordinate descent: https://arxiv.org/abs/2104.04525
- Clipper2 reference: https://www.angusj.com/clipper2/Docs/Overview.htm
- OR-Tools CP-SAT (optional): https://developers.google.com/optimization/cp/cp_solver

These are implementation/research leads, not proof of performance on the competition dataset. Revalidate relevant APIs, source paths and algorithms during audit; cite evidence in the audit report. If external references are unavailable in the agent environment, identify the missing evidence instead of inventing it.

**Decision:** pursue C# NFP construction plus ALNS first, then integrate raster coordinate descent only after independent measurements. Keep C++ as the reference and potential production fallback. Optimize for extra valid complete sets rather than for cosmetic packing improvements; stop safely under the deadline. The audit has been incorporated, but implementation authorization, competition permissions, authoritative checker identity and measured C# improvements remain pending. Settings remain tunable and claims require evidence.
