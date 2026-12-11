# Fabric Nesting — Minimal Local Research Workbench

**Version:** 1.0 | 2026-12-11  
**Status:** Approved direction; implementation pending  
**Companion plan:** `Fabric_Nesting_Implementation_Plan_v1.2.md` (solver plan; unchanged)  
**Repository:** https://github.com/dpvinh30092005/ithackathon2026-fabric-nesting  
**Primary goal:** Choose an input JSON, run an available solver, preserve its actual output JSON, obtain checker results, and inspect the layout for research. Build independently of the ongoing C# solver work.

## 1. Non-negotiable principle: checker first, visualization second

The organizer's checker is the only authority for official competition results. A picture, SVG, browser calculation, repository checker, or independent C# validator cannot substitute for an authoritative result. Local checkers are useful for provisional development evidence, not certification. The workbench is a diagnostic tool, not a replacement judge or a submission-format converter.

### Source-derived requirements

| Source | Requirement / warning | Workbench decision |
|---|---|---|
| Official brief, pp. 1–2; screenshots 86–91 | WA rewards complete sets; arbitrary rotation, no reflection; original vertex order; 1 mm inter-piece clearance; fabric-edge contact allowed | Respect the original JSON and leave geometry decisions to checkers |
| Official brief, p. 2–3; screenshots 89–90 | Double precision, epsilon 1e-6 mm; checker rigid-refits ordered vertices before containment and clearance checks | Raw output preview can differ from fitted geometry; no browser validity claim |
| Official brief, p. 5; screenshots 93–94, **Được phép, Bắt buộc, Cấm & Các bẫy hình học** | A bitmap at 1 mm/pixel can have boundary error greater than the cutting gap | No pixel-based overlap, distance or WA certification |
| Same section | SVG Y-axis points down; problem Y-axis points up | Display-only coordinate transformation; preserve submitted coordinates and order |
| Same section | Approximating circles by polygons creates geometric discrepancies | Use actual input radius for SVG circles; do not reconstruct radius from output |
| Same section | JSON final coordinates required; checker uses vector geometry, not images | Download original output bytes; SVG is never a submission artifact |
| Same section | No precomputed answers selected by test identity; no network during solver execution | Offline solver; no cached-answer shortcut; hashes only for provenance and comparisons |
| Official brief, p. 5; screenshots 95–96 | Lowest total WA, then runtime if difference < 0.01 mm²; invalid/over-time test receives full sheet WA | Preserve failures in aggregate comparisons; do not rank on appearance or estimated counts |
| Screenshot 97 | Questions about tools, reuse, website scope, timing and >400 placements | Questions, not confirmed policy; do not impose an artificial 400-placement limit |

The brief recommends at least nine decimal places of coordinate precision and a safety margin above epsilon; the presentation suggests a search gap of 1.0001 mm. The actual checker threshold in the written rules is 1 - 1e-6 mm. These are distinct. Neither the renderer nor the workbench may round, snap, expand, shrink, repair or otherwise rewrite submitted coordinates. The general invalid-output rule is used conservatively for local development, including missing vertices, pending any organizer clarification.

### Checker provenance and status model

| Source | Role | Display label |
|---|---|---|
| Confirmed organizer/judge checker | Official validity, n, WA, utilization and errors | `Official — valid/invalid` only with attributable result |
| Public demo/importer/checker | Separately recorded observation until authority and version are confirmed | `Demo — accepted/rejected/import blocked/unavailable` |
| `tools/checker.py` | Existing local comparison reference | `Repository checker — provisional` |
| C# Phase 1B validator | Independent local geometry check | `C# validator — provisional` |
| Browser/SVG | Research preview and optional descriptive counts | `Visualization only — not checked` |

Display each source independently: not run, unavailable, running, valid, invalid, import blocked, execution error, or unverified manual result as applicable. A checker failure to run is not a geometry rejection. A solver timeout is a separate execution failure. An official result is attributable only if its source and corresponding input/output are established; otherwise label it as unverified. Never infer official validity from local agreement. If sources disagree, show both results and an explicit discrepancy warning; do not select whichever result is favorable. Store raw reports alongside normalized metrics. An organizer-confirmed result overrides local metrics for official scoring; until then official status is **pending**, not passed or failed.

**Known audit discrepancies to preserve:** public demo rejected a legal 17° triangle and blocked 401 placements; disputed `set_000048` contours were reported 1.08145033 mm apart by an independent calculation. These are agent-reported observations, not rulings. Do not adapt geometry or truncate output to satisfy unconfirmed demo restrictions. Do not automate scraping or require the online demo to complete a local run. For V1, allow manual opening of the organizer demo and optional attachment of its result with source, timestamp and hashes; do not call an undocumented API. Add a judge-checker adapter only after the official interface is available and confirmed.

## 2. V1 scope (minimum viable workbench)

- Select an existing JSON from an allowlisted dataset directory, or upload a custom input JSON.
- Show input dimensions, piece IDs, quantities, source and hash; use existing input inspection for area/upper-bound diagnostics if available.
- Choose an available compiled solver: C++ B0 (construction), C++ B1 (full), C# C1 (Phase 2), and add future modes only when actually implemented. Disable unavailable modes; do not simulate execution.
- Configure supported arguments (time budget, seed, threads); start one local run at a time, show elapsed time/status, and allow cancellation.
- Save the exact input snapshot, output JSON, logs, run metadata and checker reports under a unique run ID. Allow download of original output bytes.
- Run available local validators on the saved input/output pair; display results and errors above the visualization. Official result remains pending without confirmed judge evidence.
- Render original output via SVG, with zoom/pan, fit-to-sheet, coloring by piece type or set ID, and selection/labels.
- Import archived output JSON without rerunning its solver. Compare two runs on the same input hash, using the same checker source/version and compatible timing conditions for quantitative ranking.
- Display explicit invalid/timeout/cancelled/missing-output states; preserve readable diagnostic output without promoting it to a valid result.

**Out of scope for V1:** database, authentication, cloud deployment, React, editing geometry by dragging, automatic benchmark tuning, batch runner, pixel-based clearance, free-space heatmaps, live checkpoint streaming, and automatic official submissions. Add research overlays and live improvement charts only after V1 works; no optimizer changes in this task.

## 3. Minimal interface

```text
Input: [Dataset dropdown] [Upload custom JSON] [Input details]
Solver: [B0 / B1 / available C# mode] [Time] [Seed] [Threads]
        [Run] [Cancel]   Execution status / elapsed wall time

CHECKER RESULTS (primary)
  Official: Pending / confirmed result
  Repository: provisional n / WA / utilization / errors
  C# validator: provisional n / WA / utilization / errors
  Demo: optional separate report; discrepancy warning if applicable
  [Download output.json] [Open logs] [Attach organizer report]

LAYOUT PREVIEW — RESEARCH ONLY, NOT A VALIDITY CHECK
  [A / B comparison] [Color by type/set] [Zoom] [Labels]
  SVG sheet with selectable pieces and original coordinate details
```

Do not place a green success indicator on a layout merely because it rendered. Show checker errors even if no geometry can be rendered. For unknown piece IDs or malformed coordinates, display skipped-record counts and reasons; never silently drop a piece and label the rest valid. If no checker result exists, show no official n/WA/U values. Optional estimated metrics from the standalone viewer belong in a clearly labeled, collapsed diagnostic section, not the score cards. Prefer removing estimated WA from the integrated MVP altogether.

## 4. Architecture and parallel development

Use ASP.NET Core Minimal API plus vanilla HTML/CSS/JS and SVG. Reuse the supplied `fabric_nesting_viewer.html` as a UI starting point, not as a checker. Reuse the existing repository tools and Phase 1B CLI; invoke compiled binaries in separate processes, not embedded solver code. Inspect the actual checkout to establish CLI arguments, build paths, dependency/runtime availability and checker schemas before implementing adapters. No assumption that the previous illustrative CLI syntax is current.

```text
repository/
  solver/                         # existing C++: read-only for workbench task
  experiments/csharp/             # ongoing solver agent: read-only for workbench task
  tools/
    checker.py                    # reuse if available; no edits needed
    viz.py                        # optional independent SVG comparison
    workbench/
      Workbench.csproj
      Program.cs                  # routes, configuration
      Services/
        DatasetService.cs
        SolverService.cs
        ValidationService.cs
      wwwroot/
        index.html
        app.js
        styles.css
      README.md
      tests/                      # minimal automated integration/renderer tests
  data/raw/train/                  # discover actual path; preserve pinned training files
  data/custom/                     # optional fixtures; separate from training
  runs/manual/<run-id>/            # ignored local artifacts, no benchmark overwrites
```

Work on a dedicated branch such as `workbench/minimal` in a separate Git worktree based on a suitable existing commit. Do not switch branches or run builds in the active solver agent's worktree. The workbench may point to explicitly configured, stable Release executables (or copied build artifacts) from either solver. If the C# binary is not ready, implement and test with C++ or archived outputs first. Do not change solver code, shared root configuration, benchmark runners, or shared documentation while the other agent is editing them; propose coordination changes separately. No push/merge without authorization. Avoid simultaneous performance benchmarks with the solver agent; CPU contention invalidates runtime comparisons.

## 5. Execution and data contract

1. Select/upload input; retain a byte-for-byte immutable snapshot and SHA-256. Input IDs/names/hashes are provenance, never solver answer-selection keys.
2. Allocate a new run directory. Capture solver identity (mode, commit/build hash if available), executable version, actual arguments, budget, seed, threads, hardware/config and UTC timestamps.
3. Launch compiled solver using `ProcessStartInfo.ArgumentList` (no shell string concatenation). Capture stdout/stderr and exit status. Use a monotonic whole-process timer; keep startup, preprocessing, solving and serialization within the solver time budget.
4. Target a safe whole-process maximum of 110 s, with a hard watchdog strictly before 120 s (e.g. 115 s, configurable downward; leave room for process termination). Use smaller internal search budgets as necessary. Kill the process tree on timeout/cancel and wait for exit. Record actual elapsed time and classify timeout/cancellation accurately, even if a partial file exists. Do not claim a 110–120 s result is invalid solely because it missed the internal target; distinguish workbench watchdog status from official timing rules.
5. Consume only complete files after process exit for V1. Preserve solver checkpoint bytes and previous runs; never replace a better prior result or silently reuse it as the new run. If a cancelled/timed-out run left a checkpoint, label it diagnostic and keep the run failure status.
6. Validate the exact snapshot bytes (hash output before/after validation). Run repository checker and C# validator if configured; store their raw JSON/text/stdout, exit codes, versions, wall times and normalized results separately. Checker errors must not erase solver artifacts. Do not round metrics for comparisons; round only the displayed text.
7. Render the raw output independently of validation. A future fitted-geometry preview is permissible only when actual fitted coordinates are exported by an identified checker; label it separately. No browser reconstruction presented as official geometry.
8. Download original output bytes unchanged; do not regenerate with JSON.stringify or rounded coordinates. Keep the solver's stdout separate from output JSON. No network access by the solver or local validators; keep the workbench offline by default. Any manual organizer interaction is separate from solving.

Run folder (example):

```text
runs/manual/<run-id>/
  input.json
  output.json                     # exact bytes when produced; never synthesized on failure
  run.json                        # provenance, lifecycle, wall times, hashes, result references
  solver.stdout.log
  solver.stderr.log
  checks/repository.json          # normalized + provenance; keep raw reports separately
  checks/csharp.json
  checks/demo.json                # optional
  checks/official.json            # optional, only with attributable evidence
  preview.svg                     # optional; never submission data
```

Minimal API proposal (adjust if simpler without dropping features):

| Route | Responsibility |
|---|---|
| `GET /api/datasets` | Enumerate configured dataset IDs and metadata |
| `POST /api/datasets/upload` | Store custom input and assign ID |
| `GET /api/solvers` | Available adapter modes and supported settings |
| `POST /api/runs` | Start a single solver job from dataset ID + allowlisted options |
| `GET /api/runs/{id}` | Status, elapsed time, checker reports and file links; poll from UI |
| `POST /api/runs/{id}/cancel` | Cancel the associated job |
| `GET /api/runs/{id}/files/{kind}` | Serve allowlisted original artifacts |

Use localhost/loopback only, no CDN, no arbitrary filesystem path from browser, restrict file access to configured roots, reject traversal and unsafe symlink/junction escapes, cap upload size/resource use without inventing contest placement limits, escape labels/text, and restrict executable/argument choices. Reject unexpected origins for state-changing routes; no permissive CORS. One active solver run is sufficient for V1. Solver wall time excludes external checker and rendering; measure those separately. Official timing boundaries remain to be clarified.

## 6. SVG rendering rules and research use

- Sheet coordinates: `(0,0)` bottom-left; x increases rightward, y upward. Use SVG `viewBox="0 0 L W"` (with actual dimensions) and a group transform `translate(0 W) scale(1 -1)`, or map display points `(x, W-y)` once. Keep aspect ratio, equal scale on both axes. Draw upright labels outside the flipped group using display coordinates. Never reflect the saved JSON.
- Draw polygon `points` directly from output `vertices` in their submitted order. Do not simplify, reorder, normalize or apply another rotation. Draw circles as `<circle cx="..." cy="..." r="...">` using output `center` and original input `radius`. Use original numeric values when showing tooltips.
- Preserve out-of-sheet geometry for diagnostic inspection: allow zoom/pan or fit-to-all and do not silently clip violating placements at the fabric boundary. Do not let stroke thickness imply physical distance; outline width, screen pixels, anti-aliasing and zoom are display details. Do not use SVG path area or pixels to compute judged WA.
- No clearance overlay required in V1. If the standalone viewer's illustrative clearance outline is retained, default off and label as visual only; it is not an offset/distance calculation. No inference of exact 1 mm clearance from apparent touching or gaps.
- Piece detail: placement index (for mapping to checker errors), set_id, piece_id, original radius/vertex count, submitted coordinates. Highlight a checker-reported piece only where its index/ID convention is known; otherwise show the raw error rather than guessing.
- For hundreds or thousands of placements, disable labels by default, avoid expensive per-frame DOM updates, and progressively render or virtualize as needed. Report actual browser limitations, not a fabricated solver constraint. Preserve every record in the JSON even when preview rendering is incomplete.

Research questions after validation: Are free spaces fragmented? Are concave pockets unused? Are shapes unnecessarily separated by conservative proxies? Are rotations preventing complementary arrangements? Does the occupied strip leave too little room for one more complete set? Use these as hypotheses, then verify with vector calculations, checker results and paired benchmarks. A visually denser layout is not necessarily a lower-WA layout if the complete-set count is unchanged.

## 7. Comparison and evaluation

For identical input and attributable valid results from the same checker:

```text
Af = L * W
As = sum(quantity[i] * original_area[i])
WA = Af - n * As
U = n * As / Af
```

The formulas are useful for explaining results, not overriding checker output. A full-sheet failure penalty is `L * W` (9,000,000 mm² for the specified sheet). Valid empty output is different from invalid output even though both have n=0 and identical WA. Show both states. For cancelled or unfinished manual experiments, mark them as incomplete and exclude from an official ranking claim; for timed-out/invalid submissions in a fixed benchmark include the full penalty. If a checker is unavailable, scoring remains unknown unless a timeout or other documented rule independently establishes the penalty. Use official total WA across a fixed set of inputs; only compare runtime as the tie-break under the official <0.01 mm² rule. Do not aggregate mixed checker sources or omit failed inputs. Compare exact input hashes and label local comparisons provisional. Only compare performance under matched build, machine, thread/job count, budget and timing boundaries; manual concurrent runs are exploratory, not controlled benchmarks.

Reference (agent-reported, repository checker, not official): pinned C++ `fd5ae264`, 30 files, B0 543 sets / 62,886,351.18 mm² / 10.65 s mean; B1 553 sets / 58,262,356.66 mm² / 57.58 s mean. Both 30/30 locally valid. Existing archive `runs/audit-fd5ae264.zip` must remain untouched. C# Phases 1A/1B reportedly pass 26 unit tests and 369 differential cases; Phase 2 is in progress, packing performance not yet established. Workbench must read actual measurements rather than hardcode these numbers in run cards.

## 8. Manual test checklist

| Fixture / scenario | Expected behavior |
|---|---|
| Choose two different official training files | Correct input snapshots and distinct run directories |
| Import archived B0/B1 for same input | Side-by-side preview and checker-attributed comparison |
| Compare files from different input hashes | Block score comparison or clearly show mismatch |
| Exact-fit 6000 × 1500 rectangle | If submitted with correct vertices: valid, n=1, WA=0; edge contact not visually flagged |
| Legal asymmetric polygon rotated 17° | No UI rotation restriction; correct upright display and unchanged output |
| Mixed polygon/circle | Radius sourced from input; true SVG circle; validator result displayed |
| Clearance just above/below threshold, overlap, containment | Checker determines result regardless of visual similarity |
| Missing vertex, unknown type, incomplete set | Invalid according to applicable checker; diagnostics remain visible |
| Empty placements array | Valid empty when checker confirms; n=0, WA=full sheet; not labeled execution failure |
| Out-of-bounds polygon or circle | Visible in diagnostic view; no clipping hides violation |
| >400 placements (e.g. 401) | No artificial import/render cap; show any demo block separately |
| Large local offset / 256 vertices / collinear edges | Preserve source data; no display-derived scoring |
| Checker A accepts, checker B rejects | Both shown; discrepancy warning; no official pass inferred |
| Missing checker / checker crash / malformed report | Unavailable/error, not valid/invalid by guess |
| Cancel, timeout, solver crash or missing output | Correct process state, preserved files/logs, no stale output promoted |
| Download after zooming, filtering or changing labels | SHA-256 of output matches original solver output |
| Local path traversal / disallowed executable / invalid settings | Rejected without touching solver workspace |

Store custom fixtures separately from published training inputs; use an independent holdout for algorithm evaluation. Do not treat a heuristic's empty output as a proof that a feasible set is impossible. Record findings with input hash, algorithm/version, budget, checker source, observed symptom and proposed solver investigation. Keep regression fixtures reproducible without hardcoding solutions into the solver.

## 9. Implementation milestones and acceptance gates

- [ ] W0 — Audit actual CLI, tools, input directories, dependency availability; create isolated worktree and document adapter mappings. Identify unavailable checker interfaces; do not block local work on the official checker.
- [ ] W1 — Dataset selector/upload, original input snapshots and archived output loading; start a minimal local page. Reuse viewer rendering after inspecting it against Section 6.
- [ ] W2 — Process adapters, watchdog, cancellation, logs, immutable output downloads and run metadata. Demonstrate one available compiled solver end-to-end; defer unavailable modes with visible status.
- [ ] W3 — Local checker integration and provenance-first score panels. Verify invalid/empty/timeout/disagreement paths and separate solver/checker timings. Official result remains pending unless confirmed.
- [ ] W4 — SVG inspection and same-input A/B comparison. Test arbitrary rotation, circles, >400 placements, axis orientation and byte-preserving download.
- [ ] W5 — Release build, manual smoke tests and automated checks from Section 8, startup README, and review of changed files. Confirm no edits to C++ or C# solver source, no benchmark artifact modifications and no background processes left running.

V1 is complete when the user can choose/upload input, run at least one actual compiled solver, retrieve the unchanged output JSON, view available local checker results and inspect/compare layouts without official validity misrepresentation. Official checker integration and C# Phase 2 availability are external dependencies, not reasons to fake or defer the rest. Report which modes/checkers actually work. Do not claim judge-facing readiness until organizer authority and outstanding competition requirements are confirmed.

## 10. Compact implementation prompt for a separate AI agent

> Implement `Fabric_Nesting_Workbench_Plan_v1.0.md` under `tools/workbench/` on a separate branch/worktree. Inspect actual local CLI and checker contracts, then implement W0–W5 in order. Reuse the supplied standalone viewer and existing tools where applicable. Do not modify the original C++ solver, ongoing C# experiment, pinned datasets or benchmark artifacts. The organizer's confirmed checker alone determines official results; local checkers are provisional and SVG/bitmap is diagnostic only. Preserve raw JSON bytes, separate checker provenance, handle arbitrary rotation and analytic circles, and apply a display-only Y-axis conversion. Do not impose the demo's 400-placement limit. Provide dataset selection, solver execution/cancel, output download, local validation and A/B visual inspection. If a solver or official checker is unavailable, show that status and continue with available components; do not invent results. Enforce the deadline, localhost-only and safe process/file access. Build, test, document actual startup commands and report changed files, tested features, limitations and conflicts. Keep token usage low; avoid unrelated refactoring and do not push/merge without approval.

## 11. References and open decisions

- `02 - Đề thi IT Hackathon 2026.docx`, especially pp. 2–3 (checker geometry), p. 5 (Sử dụng dữ liệu; Công bố và chấm điểm).
- Organizer presentation, 2026-12-10: screenshots 86–97, especially 88–91 (coordinates, checker), 93–94 (geometry representation pitfalls), 95–96 (scoring), 97 (unanswered Q&A).
- Organizer demo: https://it-hackathon-2026.vercel.app/
- Dataset: https://github.com/miqua2308/ITHackathon.git
- `Fabric_Nesting_Implementation_Plan_v1.2.md`, agent audit/progress reports, and `fabric_nesting_viewer.html`.

Pending: authoritative checker executable/interface and version; whether demo import limits are official; judging timing boundaries, runtime/hardware, and website submission requirements. Verify actual local .NET SDK, CLI and tool dependencies during W0. This plan chooses a local standalone workbench and minimal APIs for development convenience, not because the organizers require a website. No workbench backend has been implemented or tested as part of this planning document; previous solver results are agent-reported. Keep this tool separate from the judged executable and confirm applicable competition permissions before use in submission.
