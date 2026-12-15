# Fabric Nesting — Multi-Solver Research Workbench

**Version:** 1.1 | 2026-12-14  
**Status:** Revised product/architecture direction approved by the Technical Lead; detailed source-backed implementation plan and slice approvals pending.  
**Supersedes:** `Fabric_Nesting_Workbench_Plan_v1.0.md` (standalone ASP.NET workbench proposal only; preserve its correctness and research contracts).  
**Companion:** `Fabric_Nesting_Implementation_Plan_v1.3.md` (solver research roadmap; unchanged).  
**Repository:** https://github.com/dpvinh30092005/ithackathon2026-fabric-nesting  
**Goal:** Extend the existing Test Bench into a shared local multi-solver experiment platform. Select an input or batch once, select solver profiles, run and compare matched experiments, inspect their layouts and preserve exact artifacts and checker evidence. Do not modify solver algorithms.

## 0. Decision record and verified baseline

The user agreed to the preceding architecture review: reuse `tools/ui/` and the existing Geist frontend rather than creating a second .NET web application. Keep single-run and batch workflows. Add multi-solver profiles, two-arm comparisons, exact artifact downloads, provenance, scoring and checker improvements. The coding agent must still present an exact, source-backed change plan for approval before editing, as required by `General-Coding-Skill-v1.0.md` and `General-Architecture-Reviewer-Skill-v1.0.md`.

The read-only remote review on December 14 inspected `main` at [`434f6bc5833145448ac225f3c35411438c35858e`](https://github.com/dpvinh30092005/ithackathon2026-fabric-nesting/commit/434f6bc5833145448ac225f3c35411438c35858e), committed December 12. `QTest1` was [`78ad7d6e1827f34822895ee46f78891b07893461`](https://github.com/dpvinh30092005/ithackathon2026-fabric-nesting/commit/78ad7d6e1827f34822895ee46f78891b07893461). These are review pins, not assertions about future HEAD, local worktrees, built binaries or installed runtimes. Reverify during W0. No UI or regression test was executed in this review.

| Existing source / observed behavior | Disposition |
|---|---|
| [`tools/ui/server.py` L242–337](https://github.com/dpvinh30092005/ithackathon2026-fabric-nesting/blob/434f6bc5833145448ac225f3c35411438c35858e/tools/ui/server.py#L242-L337): `App.solver` is server-global, `Job.params` contains time/jobs/threads; `Job.derived()` summarizes valid rows | Keep App/Job lifecycle; store a frozen solver profile and provenance per new job; add aggregate WA separately |
| [`server.py` L407–503](https://github.com/dpvinh30092005/ithackathon2026-fabric-nesting/blob/434f6bc5833145448ac225f3c35411438c35858e/tools/ui/server.py#L407-L503): upload batch, allocate run, start workers | Reuse uploads and worker pipeline; share immutable manifest for paired arms; enforce global resource ownership |
| [`server.py` L612–692](https://github.com/dpvinh30092005/ithackathon2026-fabric-nesting/blob/434f6bc5833145448ac225f3c35411438c35858e/tools/ui/server.py#L612-L692): command from `self.solver`, time/threads only, stderr parser, `T+15` wait, nonzero exit can still yield locally valid output | Resolve per-job executable/flags; separate execution status from geometry; bounded whole-process watchdog, capture stdout and stderr, preserve logs |
| [`server.py` L730–864](https://github.com/dpvinh30092005/ithackathon2026-fabric-nesting/blob/434f6bc5833145448ac225f3c35411438c35858e/tools/ui/server.py#L730-L864): finish rows, round elapsed to milliseconds, `file_detail` rechecks parsed output, ZIP contains saved output bytes | Preserve full-precision measurements, saved reports, explicit checker status and raw file endpoints; retain ZIP behavior |
| [`index.html` L61–85](https://github.com/dpvinh30092005/ithackathon2026-fabric-nesting/blob/434f6bc5833145448ac225f3c35411438c35858e/tools/ui/static/index.html#L61-L85): fixed 5/15/30/58 second presets, jobs and threads, no solver/seed | Keep familiar controls; add registry selection, common supported settings including 60/100 seconds, custom valid budget |
| [`app.js` L1133–1201](https://github.com/dpvinh30092005/ithackathon2026-fabric-nesting/blob/434f6bc5833145448ac225f3c35411438c35858e/tools/ui/static/app.js#L1133-L1201): single `S.jobId`, one layout state | Retain single view; introduce distinct comparison state and two independent viewer instances |
| [`app.js` L1288–1355](https://github.com/dpvinh30092005/ithackathon2026-fabric-nesting/blob/434f6bc5833145448ac225f3c35411438c35858e/tools/ui/static/app.js#L1288-L1355): SVG rounds to two decimals; malformed vertices/placements may be skipped | Remove unnecessary display quantization; show explicit skipped-record diagnostics; preserve raw coordinates |
| [`app.js` L1932–1953](https://github.com/dpvinh30092005/ithackathon2026-fabric-nesting/blob/434f6bc5833145448ac225f3c35411438c35858e/tools/ui/static/app.js#L1932-L1953): individual downloads construct a Blob from API JSON, not original file | Download raw artifacts directly; verify SHA-256; keep formatted text for viewing/copy only |
| [`tools/bench.py` L261–335](https://github.com/dpvinh30092005/ithackathon2026-fabric-nesting/blob/434f6bc5833145448ac225f3c35411438c35858e/tools/bench.py#L261-L335): per-file WA comparisons | Reuse ideas or compatible pure functions after audit; do not import filename-only pairing/unknown-row omission as a certified comparison |
| [`docs/UI.md`](https://github.com/dpvinh30092005/ithackathon2026-fabric-nesting/blob/434f6bc5833145448ac225f3c35411438c35858e/docs/UI.md), `tools/tests/test_ui_server.py` | Preserve design, documented routes and fake-solver regression coverage. Extend documentation/tests only within approved UI scope. |

**Rationale:** One shared runner and viewer avoids maintaining parallel ASP.NET/Python stacks, works with the existing Python checker, and lets the team evaluate C++, C#, raster, motif and potential Rust solvers without coupling the UI to any one optimizer. The previous standalone-workbench architecture is retired, not the workbench's requirements. A/B is an experiment over two independent solver jobs, not a new hybrid judged solver.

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

**Known audit discrepancies to preserve:** public demo rejected a legal 17° triangle and blocked 401 placements; disputed `set_000048` contours were reported 1.08145033 mm apart by an independent calculation. These are agent-reported observations, not rulings. Do not adapt geometry or truncate output to satisfy unconfirmed demo restrictions. Do not automate scraping or require the online demo to complete a local run. For this release, allow manual opening of the organizer demo and optional attachment of its result with source, timestamp and hashes; do not call an undocumented API. Add a judge-checker adapter only after the official interface is available and confirmed.

## 2. Scope and user journeys

### 2.1 First delivery — single solver selection and reliable artifacts

- Preserve existing upload/drop/folder, parallel batch, previous runs, pipeline, worker cards, logs, cancellation, sorting/filtering, layout/JSON linking, ZIP export and responsive Geist styling.
- Select an available solver **profile** per job; multiple profiles may refer to the same binary with different modes. Keep a legacy default for existing clients. Choose supported time, seed, threads and parallel files. Show disabled/missing/unverified builds honestly.
- Persist solver identity and actual arguments per job and input/output hashes per file. Provide raw byte downloads and distinguish execution from provisional validation. Establish safe watchdog/resource limits before quantitative comparison.

### 2.2 Main delivery — controlled comparison

- `Single Run` / `Compare Solvers` modes in the existing page. A = baseline, B = challenger. Upload one dataset manifest; run both with a common supported budget, seed, threads, parallelism, checker version and timing boundary. Default to sequential arms; preserve parallel file workers within a controlled arm. One selected input is just a one-file batch.
- Compare two finished jobs without rerunning when manifests and evidence support it. A legacy job with unknown provenance may be inspected but must not be certified as matched. Allow the same binary/mode with different approved configurations for explicitly labeled sensitivity experiments, not falsely matched settings.
- Aggregate total WA, validity, timing coverage and per-input deltas. Sort wins/losses by signed WA change and inspect both layouts with synchronized view controls. Support cancel/recovery; preserve completed arms and mark missing outcomes.
- Import archived inputs/outputs as separate read-only evidence; run configured local checks on the archived pair as a new attributable observation, not a claim to know historical runtime or solver identity.

### 2.3 Subsequent delivery

Allowlisted repository dataset browser; C# validator and manual attributable demo/organizer reports; diagnostic progress timeline; residual-space and motif overlays; optional report export and multi-configuration matrix. The first usable A/B release need not wait for official checker availability or optional research visualizations.

Out of scope: new ASP.NET/React app, database, authentication service, cloud deployment, dependency or framework replacement, algorithm/validator changes, geometry editing, automatic tuning, network access during solving, precomputed answers, live checkpoint streaming, official submissions, and new solver telemetry contracts without separate approval. No unapproved broad refactor. Reuse existing local Python dependencies; `stdlib server` does not imply NumPy/Shapely checker dependencies are absent.

## 3. Interface and interaction design

Keep `design/DESIGN.md` / `docs/UI.md` and the existing CSS tokens, contrast, focus and responsive behavior. English UI. Two explicit modes, using the same input area and existing results tools:

```text
Fabric Nesting · Test Bench       Solver Availability       Previous Runs
[ Single Run | Compare Solvers ]
Input: [Upload Files / Folder] [Browse Dataset (when available)]
A: [C++ Full GLS / ...]    B: [C# Basic LNS / ...]  (B only in Compare)
Common budget [60 s]      Threads [2]    Parallel Files [1]    Seed [1]
[Run Solver / Run Comparison]                 [Stop Run]

Comparison summary — same manifest; provisional repository checker
A: total WA, valid, timing coverage | B: total WA, valid, timing coverage
ΔWA (B−A), Δn, win/tie/loss, coverage, compatibility/discrepancy warnings
File | A sets | B sets | A WA | B WA | ΔWA | A/B time | A/B status
[Inspect selected input]

Input identity and checker status (A and B) above visualization
[A SVG viewer]                           [B SVG viewer]
[Link zoom/pan] [Fit] [Rotate view] [Color by type/set] [Unlink]
[Original JSON A] [Original JSON B] [Logs A/B] [Download originals]
```

A/B controls show profile/mode/build and settings, available vs missing, selected manifest size, estimate and active arm. Do not display mock measurements. Treat `Basic LNS` as experimental, not best overall; archived C2-L had stronger C# quality but incomplete timing, and failure-conditioned modes failed the Phase 3E screen. Distinguish the current C# construction mode from the frozen historical C1 binary, and current C++ modes from archived B0/B1. Profiles for unbuilt Rust/raster/motif implementations are absent or disabled, never runnable placeholders.

Result view: show primary total WA in mm² (optionally m² with explicit unit), total complete sets, both checkers, timing coverage and invalid/timeout counts. Keep original mean fabric use and other metrics as secondary. For incomplete/unmatched runs show coverage and reason, not a winner. Individual layout inspector remains available, with independent selection per panel, consistent `piece_id` colors, shared view in sheet units, optional unlinked view and per-panel logs/errors. Set IDs and placement indices are solver-local; never infer cross-solver piece identity from them. On narrow screens stack viewers or provide A/B tabs with metrics and accessible navigation. Optional transparent overlay is diagnostic only, later scope.

Preserve existing one-second job polling for its current workflow. **Any new or expanded polling requires explicit approval under the coding skill.** W0 must propose either a single active comparison snapshot reconciled via existing refresh flow, or a minimal event-driven transport with initial snapshot/reconnect behavior. If extending polling, identify one endpoint per active view, interval (propose 1 s), requests/client, cancellation/terminal/tab/reconnect stop behavior, abort/stale response guards and backoff. Do not add a timer per arm/viewer or an unapproved SSE/WebSocket framework. Existing poll is not approval to expand it.

## 4. Architecture and worktree isolation

Use the existing Python HTTP server, static HTML/CSS/JS and SVG. Solver and checker executables run as separate processes; keep solver code and checker math unchanged. Keep `App`/`Job`/worker lifecycle, persistence and existing API routes when feasible. Proposed ownership boundaries (names illustrative, subject to W0 source audit):

```text
 tools/ui/
   server.py              # existing routes, jobs, queue and lifecycle
   solver_registry.py     # trusted configuration and frozen profile resolution
   solver_adapters.py     # argument construction and optional log interpretation
   provenance.py          # manifests, file/binary/checker identity and hashes
   comparison.py          # paired experiment orchestration and pure score logic
   validation.py          # checker integration, evidence/status normalization
   static/index.html      # existing page + modes and comparison view
   static/app.js          # existing single-run orchestration and viewer
   static/app.css         # existing tokens/components
   static/compare.js      # proposed comparison-specific behavior; reuse viewer functions
 tools/tests/test_ui_server.py    # preserve regression suite
 tools/tests/test_solver_registry.py / test_ui_comparison.py  # proposed focused tests
 docs/UI.md                # update accepted API/UI contract
 runs/ui/<job-id>/         # ignored existing job storage, extended schema
```

No new module merely for naming; use smallest cohesive change and explain affected call paths. A `Comparison` parent owns shared manifest and two linked ordinary jobs, not duplicated worker implementations. Comparison calculations are server-owned pure functions. Browser is presentation only. Existing job and file routes remain usable; extend JSON additively. Persist schema version and load legacy jobs without destructive migration; missing provenance is explicitly `unknown`, never current defaults retroactively assigned. Keep legacy `--solver` startup option mapped to a single registered default for backwards compatibility.

Use a separate branch/worktree (propose `workbench/multi-solver`) based on reviewed latest main. Creating it is a Git mutation requiring authorization; do not switch the active `QTest1` worktree or touch its builds. Configure stable copied Release bundles from local C++/C# builds outside the other agent's mutable directories; use existing build artifacts only after confirming access, dependency completeness and identity. No automatic build, merge, cherry-pick or installation. Coordinate any shared documentation or root file change. No solver, checker, benchmark CLI, pinned data or historical artifacts edits; if an adapter needs a new solver contract, stop and propose it separately. No concurrent solver-agent performance benchmarks; UI smoke and fake-solver tests isolated from actual timed runs.

## 5. Solver registry and execution contract

### 5.1 Profiles and supported options

Trusted server-side config (local ignored file or explicit startup configuration; choose exact representation in W0), not arbitrary executable path or argument string from browser. A profile includes stable ID, human label, family, mode, executable/launcher and bundle identity, fixed arguments, supported options/ranges/defaults, optional log parser, availability and experimental status. Resolve to immutable per-job snapshot; verify identity before start and before each run or use a pinned copied bundle. Hash executable **and relevant dependent assemblies/scripts/native libraries/config**; hashing a .NET apphost alone does not establish code identity. Capture source SHA if attributable to build, otherwise unknown. If changed/unavailable, block/recreate job rather than silently switch binaries. Do not infer current C# support in `main` from QTest1.

Verified source-level examples (actual local binary/CLI compatibility still W0):

| Profile | Arguments in addition to input/output, `--time`, `--threads`, `--seed` | Status |
|---|---|---|
| C++ Full | default | current main baseline candidate |
| C++ Construction | `--phase1-only` | current main construction candidate |
| C# Construction | `--phase c1` | current QTest1 mode |
| C# Basic LNS | `--phase lns` | preferred reported C# quality research control |
| C# Repeat | `--phase repeat` | experimental control |
| C# Adaptive | `--phase adaptive` | experimental, trails basic LNS |
| C# Mixed | `--phase adaptive-mix` | experimental |
| C# Fidelity | `--phase fidelity` | experimental |
| C# Failure-aware random / ranked | `--phase lns-failure-random` / `--phase lns-failure-ranked` | failed diagnostic quality gate; optional, clearly labeled |
| Additional modes | only if verified source and installed profile support | opt-in, not mandatory in initial PR |

C++ [`main.cpp`](https://github.com/dpvinh30092005/ithackathon2026-fabric-nesting/blob/434f6bc5833145448ac225f3c35411438c35858e/solver/src/main.cpp) supports the listed common flags; its current default time is 100 seconds. C# [`Program.cs` L31–94](https://github.com/dpvinh30092005/ithackathon2026-fabric-nesting/blob/78ad7d6e1827f34822895ee46f78891b07893461/experiments/csharp/src/Program.cs#L31-L94) supports time 1–110, threads 1–16, integer seed, construction ceiling >0 and ≤12, and has internal deadline reserves. Common comparison settings are the intersection of profiles and local hardware policy; unsupported parameters return a clear error, not silently dropped. Do not claim that equal numerical seeds imply identical RNG streams. Use explicit 60 s / two threads / seed 1 as a convenient proposed comparison preset, not a requirement to replay old benchmarks. Expose 100 s where valid; allow custom bounded budgets.

### 5.2 Inputs and run lifecycle

1. Receive exact bytes (existing text upload can strip BOM or change encoding; propose bounded binary/multipart or base64 upload without new dependencies, keep legacy text contract explicitly labeled). Validate JSON structure and upload bounds without rewriting file bytes. Dataset IDs resolve only within configured roots. Save immutable input bytes, SHA-256, original filename and unique case/occurrence ID. Repeated equal hashes must be tracked with explicit multiplicity or rejected as duplicate manifest entries; never accidentally drop or double-count cases. Use the same immutable manifest for both arms; filename alone is not pairing identity.
2. Create unique job and optional comparison IDs; atomically persist versioned metadata, selected profile snapshot, input manifest, supported settings, actual arguments, UTC timestamps, hardware/runtime and concurrency. Preserve original bytes and all old jobs. Set lifecycle `uploading/queued/running/checking/completed/cancelling/cancelled/interrupted` or extend existing equivalent states compatibly; distinguish solver execution from checker status.
3. Launch a trusted argv list (`subprocess.Popen`, `shell=False`) in an isolated per-run directory; capture stdout and stderr separately, stream stderr using existing C++ parser; C# parser may only have final metrics. Generic elapsed state is valid when no telemetry exists. Never invent live phase data. Record launch failure/exit code, elapsed monotonic duration from just before launch through confirmed process exit (including solver startup, preprocessing, serialization and shutdown; log-drain/checker times separately). Avoid rounding raw stored duration/WA; only format display. Record exact time settings and evidence of actual process exit.
4. **Deadline:** cap selected solver search budget at supported value and ≤110 s for controlled runs; default workbench engineering goal ≤110 s actual whole-process. Independent absolute monotonic watchdog no later than 115 s (proposed `min(T+grace, 115)` from process-launch timestamp, with configurable downward safety margin). This supersedes unbounded `T+15` for controlled jobs. Prove timeout/cancel kills owned process tree and reaps processes, including child cleanup; no shell/user-controlled kill target. Record trigger, time to exit, exit/timeout/cancel reason and whether elapsed exceeded official 120 s. A workbench watchdog hit before 120 s is an experimental failure, not proof of official overtime; an otherwise valid 110–120 s run is not automatically officially invalid. If manual exploratory overrides are allowed later, label non-comparable; never silently count over-limit runs valid. Checker watchdog separate from solver timing.
5. On process completion, store exact output bytes as produced; record hash even for diagnostic checkpoint, missing or unreadable separately. Nonzero exit with parseable layout can still be inspected/checked but must retain execution failure; no controlled success solely from geometry validity. Timed-out/cancelled output stays diagnostic, not promoted or substituted for a new run. Do not read unfinished output as final; disable stale file access. Existing `.timeout`/`.cancelled` artifacts may be served through explicitly labeled raw diagnostic routes.
6. Check exact input/output with configured checker(s); persist immutable raw reports, normalized status, checker identity/version/hash and dependencies, duration, exit, hash before/after validation. Do not recheck silently on every file detail request; historical report and explicit new revalidation are separate evidence. Store optional raw failed checker logs. Validate against both local checkers when enabled; missing/crashed checker is unavailable/error, not a geometry verdict. Render raw layout even on invalid output or failed checker when parseable.
7. Keep job status and artifact changes atomic as appropriate for local files. Recover interrupted jobs conservatively; no inferred exit/timing results or automatic duplicate solver work. A parent comparison whose first arm completed and second did not remains incomplete; optional resume is a separately designed continuation that preserves manifest/config and records actual execution conditions. Cancellation of parent stops active arm, prevents next arm starting and records queued entries as cancelled/unrun. No deletion of previous evidence.

### 5.3 Resource controls and experiment schedule

Retain parallel file workers, but establish one resource coordinator across jobs. For controlled comparisons acquire exclusive server experiment ownership; run A then B with same parallel-file count, per-file threads, environment and budget. Set aggregate requested solver workers `parallel_files * threads_per_file` ≤ configured CPU allowance; account for checker overhead and existing workloads. Proposed default one parallel file for timing research, permit matched higher parallelism when documented. Prevent ordinary jobs from starting concurrently with controlled experiment (queue or return conflict; choose W0), not just disabling a button. No guarantee of exclusivity from external apps: record known competing work and thermal/order effects. Repeat with swapped arm order if justified; same-seed comparison is one sample, not generalization. Optional concurrent exploratory runs are deferred and explicitly non-controlled. No new distributed scheduler.

### 5.4 Persistence (extend existing job layout, do not migrate legacy artifacts)

```text
runs/ui/<job-id>/
  in/<case>.json                       # exact bytes
  out/<case>.json                      # original bytes when present
  out/<case>.json.timeout|.cancelled   # diagnostic only, as applicable
  logs/<case>.log                      # retain stderr route
  logs/<case>.stdout.log
  checks/<case>/<source>/<check-id>/   # raw and normalized reports
  job.json                             # schema, profile, settings, lifecycle, hashes
  manifest.json                        # case IDs, hash, multiplicity, sheet area
  results.csv                          # preserve old columns, append provenance/status
runs/ui/<comparison storage root>/<id>/
  comparison.json                      # A/B job IDs, common manifest/settings, status
  paired.csv                           # optional derived export, no synthetic outputs
```

Exact directory names subject to audit; keep comparison dirs out of existing loader enumeration or explicitly discriminate schema. Historical CSVs/metadata remain unchanged. Raw artifact downloads are authenticated only by local trusted run/case membership and allowlisted file kind; no user-supplied path. Include original output files in ZIP as today, with optional evidence export containing metadata/checks. Browser copy/pretty print is for inspection, not guaranteed raw bytes. SHA-256 checks before/after download/validation demonstrate preservation; no cached-answer shortcut.

## 6. API and data ownership

Preserve existing `GET /api/config`, `/api/jobs`, `/api/jobs/{id}`, upload/start/cancel, detail/log/ZIP and static routes. Extend existing endpoints additively. Proposed new routes (exact payloads, HTTP errors and compatibility tests required in W0):

| Route | Responsibility |
|---|---|
| `GET /api/solvers` | List available/disabled profiles, limits/defaults, provenance (avoid exposing unnecessary absolute paths) |
| `POST /api/jobs` | Existing params + optional `solver_id`, `seed`; omitted profile resolves configured legacy default for new jobs only |
| `GET /api/jobs/{id}/files/{name}/raw/{kind}` | Stream exact saved input/output or explicitly allowed diagnostic artifact; no JSON reconstruction |
| `POST /api/comparisons` | Create parent from shared manifest/upload or two attributable existing job IDs; reject inconsistent inputs/settings for controlled mode |
| `GET /api/comparisons/{id}` | Parent/arm progress, compatible coverage and paired score results |
| `POST /api/comparisons/{id}/cancel` | Cancel parent and active arm safely |
| `GET /api/datasets` | Allowlisted local dataset metadata, later slice |
| `POST /api/imports` | Archived pair import, later slice |
| Explicit validation/revalidation route | Later checker integration; exact contract after audit; never overwrite historical reports |

Use local-loopback default and no CDN. Existing `--host 0.0.0.0` is an optional LAN feature; proposed controlled workbench refuses unapproved non-loopback exposure (disclose and get team decision before changing legacy behavior). Reject unexpected Origin/Host for state-changing requests, no permissive CORS, unsafe paths, executable/flag injection, traversal or symlink/junction escape; cap body/resources, sanitize filenames and untrusted text. Existing upload limits and static file protections retained. Check all new routes and legacy imports for path membership. Do not promise OS-level network sandboxing from loopback binding alone; no network activity in judged solver/validator execution and no automatic demo calls. User/organizer permission for source/dependencies remains separate. No new auth infrastructure in local MVP.

## 7. SVG rendering rules and research use

- Sheet coordinates: `(0,0)` bottom-left; x increases rightward, y upward. Use SVG `viewBox="0 0 L W"` (with actual dimensions) and a group transform `translate(0 W) scale(1 -1)`, or map display points `(x, W-y)` once. Keep aspect ratio, equal scale on both axes. Draw upright labels outside the flipped group using display coordinates. Never reflect the saved JSON.
- Draw polygon `points` directly from output `vertices` in their submitted order. Do not simplify, reorder, normalize or apply another rotation. Draw circles as `<circle cx="..." cy="..." r="...">` using output `center` and original input `radius`. Use original numeric values when showing tooltips.
- Preserve out-of-sheet geometry for diagnostic inspection: allow zoom/pan or fit-to-all and do not silently clip violating placements at the fabric boundary. Do not let stroke thickness imply physical distance; outline width, screen pixels, anti-aliasing and zoom are display details. Do not use SVG path area or pixels to compute judged WA.
- No clearance overlay required in the initial release. If the standalone viewer's illustrative clearance outline is retained, default off and label as visual only; it is not an offset/distance calculation. No inference of exact 1 mm clearance from apparent touching or gaps.
- Piece detail: placement index (for mapping to checker errors), set_id, piece_id, original radius/vertex count, submitted coordinates. Highlight a checker-reported piece only where its index/ID convention is known; otherwise show the raw error rather than guessing.
- For hundreds or thousands of placements, disable labels by default, avoid expensive per-frame DOM updates, and progressively render or virtualize as needed. Report actual browser limitations, not a fabricated solver constraint. Preserve every record in the JSON even when preview rendering is incomplete.

Research questions after validation: Are free spaces fragmented? Are concave pockets unused? Are shapes unnecessarily separated by conservative proxies? Are rotations preventing complementary arrangements? Does the occupied strip leave too little room for one more complete set? Use these as hypotheses, then verify with vector calculations, checker results and paired benchmarks. A visually denser layout is not necessarily a lower-WA layout if the complete-set count is unchanged.

## 8. Comparison and scoring rules

For same input bytes and same attributable checker, explain official scoring with `Af = L*W`, `As = sum(q[i]*original_area[i])`, `WA = Af - n*As`, `U = n*As/Af`. These are explanatory; use checker output and established penalty rules, not browser calculations. `ΔWA = WA_B - WA_A` (negative favors B); `Δn = n_B - n_A`; percentage change `(WA_B-WA_A)/WA_A *100` only when denominator nonzero. Score in mm², convert for display only. For valid empty layouts n=0 and WA=Af; distinguish from invalid or failed states.

Comparison evidence levels:

| Level | Requirements and behavior |
|---|---|
| Matched, provisional local | Full identical manifest (hashes and multiplicity), known solver identities/options, same designated local checker/version and actual time/thread/job/hardware/timing conditions, all cases resolved. Different solver identities are intended; record differences. Compare aggregate WA, then total runtime only under official WA tie tolerance (<0.01 mm²) and complete comparable timing. |
| Quality-only | Same complete manifest and designated checker but incomplete timing/other environment evidence. Show attributable quality totals and limitations, no controlled performance or runtime winner. |
| Exploratory / incomplete | Different manifest, unknown provenance, cancelled/unfinished/unknown outcomes, different checker or unmatched budgets. Show compatible subset deltas only with coverage; no full-cohort winner. Different input hashes block numeric paired ranking. |
| Official | Only confirmed organizer results attributable to exact input/output/version and official timing policy. Otherwise pending. |

Full-sheet WA for documented invalid and timed-out cases in a fixed benchmark, including workbench-enforced experimental timeout under its disclosed policy. Separate `scored_WA` from raw checker WA and distinguish local execution policy from official verdict. A solver crash/missing output scored as a failed experimental run under declared policy; preserve raw status. Checker unavailable/error or unknown timing/exit is not automatically invalid; show unknown/incomplete unless an independent documented execution failure establishes penalty. Cancelled/unfinished manual runs never quietly become successful or disappear from the denominator. Do not sum only valid rows or skip unknown rows and call it total WA; show resolved count and partial subtotal. Use full unrounded values; per-file win/tie/loss uses same explicit tolerance convention (resolve exact boundary in W0 consistent with governing brief; `<0.01` is tie); aggregate ranking uses total WA before timing. Total sets, mean utilization, strip length and visuals are diagnostics, not ranking substitutes. For controlled runs with local checker disagreement, show both and flag unresolved validation; never choose whichever favors one solver. One primary comparison checker is declared before run, not selected after results.

For archives: C2-L's historical 30-file result 535 sets / 65,517,404.66 mm² has only six saved external timing records, not a complete runtime distribution. Do not treat the legacy timeout false values as proof. Read [Phase 3 checkpoint](https://github.com/dpvinh30092005/ithackathon2026-fabric-nesting/blob/78ad7d6e1827f34822895ee46f78891b07893461/docs/benchmarks/phase3-csharp/CHECKPOINT.md) and [Phase 3E report](https://github.com/dpvinh30092005/ithackathon2026-fabric-nesting/blob/78ad7d6e1827f34822895ee46f78891b07893461/docs/benchmarks/phase3e-c2-g/README.md) for examples of uncertainty and matched controls. No historical numbers hardcoded into the UI.

## 9. Tests and regression strategy

W0 records existing test command, environment/dependencies, source evidence and baseline; execute tests only within approved side-effect scope. Reuse `tools/tests/test_ui_server.py` fake-solver integration harness; fake results prove runner behavior, not algorithm quality. Add small independent fixtures with known expected outcomes. Real solver smoke uses built artifacts and separate worktree; no 30/200/1000-input benchmarks without approval. Use exact commands and preserve raw logs. Test browser desktop/tablet/mobile, keyboard focus, zoom/link toggle, asynchronous stale-response behavior and large layouts. Mark unavailable real binary/browser/official checker tests NOT RUN, not pass.

### 9.1 Retained geometry and lifecycle fixtures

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

### 9.2 New regression and acceptance matrix

| Affected path | Risk | Required evidence / owner |
|---|---|---|
| App config → registry → job persist → worker command | HIGH | Agent: existing `--solver` and default jobs still work, two fake executables receive correct distinct flags, unknown/unsupported/changed bundle rejected, C++/C# modes not conflated; legacy job reload remains unknown |
| Upload → manifest → A/B child jobs | HIGH | Agent: BOM/whitespace/high precision byte equality; duplicate filenames/different contents and duplicate hash multiplicity handled; same immutable inputs both arms; mismatch rejects controlled ranking |
| Start/cancel/shutdown → worker → process tree → restart | HIGH | Agent: one controlled owner; resource cap, overlapping requests, parent cancel between arms, process-child termination, timeout before absolute cap, interrupted job reload; no duplicate launches; no leftover process |
| Worker → checker → persisted reports → status | HIGH | Agent: valid empty vs invalid, crash with output, malformed report, unavailable checker, disagreement, timeout diagnostic; unknown evidence not false pass; checker time separate; historical report not overwritten |
| Job detail/download → JSON/SVG | HIGH | Agent: individual and ZIP original bytes/hash match, malformed placement count, circle radius from input, legal rotation/axis, no silent skipped invalid; raw diagnostic files explicitly labeled |
| Score computation → compare API → table | HIGH | Agent: matched 2+ cases, different set areas and ranking by WA not count, full penalties, zero denominator, near/exact tie tolerance, unknown timing, cancellation/incomplete no false winner, mismatched manifests/checkers |
| Frontend single-view and A/B state | MEDIUM | Agent + lead manual: existing upload, previous jobs, live progress, sorting/log dialog, focus/scroll intact; independent viewer instances, linked view only when requested, stale request cannot overwrite new selection, no added polling without approval |
| API/static/local config → artifacts | HIGH | Agent: invalid IDs/flags, oversized upload, path traversal, symlink/junction, unsafe origins, missing executable; no browser-controlled path/process |
| Real C++/C# profiles | MEDIUM | Agent if approved, otherwise lead: small actual solve per available family, both checkers when configured, real outputs hash-preserved; no unsupported mode faked |

## 10. Incremental roadmap and review gates

The user approved the architectural direction, not the agent's exact implementation. Every new slice or material scope change requires a source-backed concrete plan and explicit approval under the coding skill. W0 is read-only; do not create a branch, run mutating build/test, or edit before permission. Group adjacent slices into one concrete approved plan only when each file/call path/acceptance criterion is known. Stop at review checkpoints; preserve working single-run behavior. Suggested priority and dependencies:

| Slice | Deliverable | Gate |
|---|---|---|
| W0 — Source audit | Verify latest local/remote pins, worktree, UI/CLI/checker/test contracts, installed binaries, profile config and update transport. Propose exact next slice and impact matrix. | Lead approves concrete scope, worktree creation if needed and test side effects |
| W1 — Registry and UI selection | Per-job solver identity, profile/seed/settings validation, legacy single-solver path intact. | Two fake profiles plus missing/unsupported modes; existing tests; actual available binary smoke when authorized |
| W2 — Provenance and raw downloads | Byte-preserving uploads/downloads, frozen manifest/build identity, legacy metadata compatibility, persisted checker source and report identity. | Hash equality, missing identity labeled, historical jobs unchanged |
| W3 — Execution safety and paired jobs | Absolute deadline, cancellation/tree cleanup, global resource owner, one parent with two sequential arms; shared settings/manifest. | Matched fake runs, overlap/cancel/restart/timeouts, no over-limit successful ranking |
| W4 — Paired score dashboard | Total WA, penalties, coverage, deltas, existing-run comparison, per-file sorting. | Synthetic independent expected scores, failure/unknown handling, no false comparisons |
| W5 — A/B layout inspection | Reuse/refactor only necessary viewer functions; synchronized view, checker-first panels, raw JSON/logs and responsive design. | Two independent viewer states and geometry fixtures; existing single layout and downloads intact |
| W6 — Multi-checker completion | C# validator CLI integration, independent raw reports, discrepancy and manual official/demo evidence. | Python and C# reports normalized separately; pending official by default |
| W7 — Dataset browser/import | Allowlisted dataset IDs and archived pair import; explicit revalidation/provenance. | Path protection, import/compare hashes, no invented timing |
| W8 — Research diagnostics | Time-to-best/gain timeline using available logs, residual pockets, motif/raster overlays and evidence export. | Diagnostic-only labels; no new solver telemetry without approval |
| W9 — Parameter matrix | Multiple seeds/budgets/configurations with matched manifests and shared resource control. | Separate proposal after W1–W7 acceptance |

**First PR:** aim for W1–W5 as independently reviewable slices; W1/W2 are first concrete implementation gate, with W3 safety dependencies completed before claiming controlled A/B. If too large, submit W1/W2 first and W3–W5 in follow-up PRs. Existing repository checker is sufficient for provisional initial comparisons; official status remains pending, W6/W7 remain explicit follow-ups. Early checker labeling and deadline correctness are not deferred until after controlled comparison. Optional W8/W9 are outside first PR. No push, commit, PR creation or merge without separate authorization. Final acceptance: existing C++ single/batch workflow works; selectable configured C++/C# profiles when binaries available; same-manifest sequential A/B; attributable provisional scores and statuses, original downloads, dual layout inspection; approved regressions pass. Missing C# artifact is a disclosed blocker for actual C++/C# smoke, not reason to fake results; fake adapter tests can establish infrastructure. Rollback by disabling new comparison routes/UI/config and retaining additive metadata or reverting only approved workbench changes; never destroy run files or modify frozen baselines.

## 11. References, approval and unresolved decisions

- Governing sources: official brief `02 - Đề thi IT Hackathon 2026(1).docx`, organizer presentation referenced in v1.0, `General-Coding-Skill-v1.0.md`, `General-Architecture-Reviewer-Skill-v1.0.md`, prior approved solver direction and this workbench plan.
- [Main UI design](https://github.com/dpvinh30092005/ithackathon2026-fabric-nesting/blob/434f6bc5833145448ac225f3c35411438c35858e/docs/UI.md), [server tests](https://github.com/dpvinh30092005/ithackathon2026-fabric-nesting/blob/434f6bc5833145448ac225f3c35411438c35858e/tools/tests/test_ui_server.py), [repository checker](https://github.com/dpvinh30092005/ithackathon2026-fabric-nesting/blob/434f6bc5833145448ac225f3c35411438c35858e/tools/checker.py), [C# entry point including `--validate`](https://github.com/dpvinh30092005/ithackathon2026-fabric-nesting/blob/78ad7d6e1827f34822895ee46f78891b07893461/experiments/csharp/src/Program.cs#L10-L29). Validator CLI emits `valid`, `n`, `WA` and optional `error`; normalize missing utilization/errors without pretending raw schemas match.
- Organizer demo: https://it-hackathon-2026.vercel.app/ ; dataset: https://github.com/miqua2308/ITHackathon.git . No automated demo calls. Authoritative checker interface/version, demo discrepancies, competition reuse/tool permissions, timing boundary and judge environment remain unresolved.
- Pending W0 decisions: exact local branch/worktree and authorization; actual profile bundle paths/hashes and build compatibility; allowed config location and launch form; upload binary transport; resource ownership/cancel platform mechanism; backward-compatible data schema; polling approval or existing-flow reuse/event alternative; LAN/origin policy; precise comparator edge cases and proposed tests. Do not substitute assumptions for local evidence.

The accompanying `Fabric_Nesting_Workbench_Implementation_Prompt_v1.1.md` directs the agent to W0 and then staged approval. This document records a product/architecture decision and recommended details, not an authorization to edit repository files. The reviewer inspected pinned remote source but did not run the UI, build binaries, execute tests or verify local machine configuration. No repository changes or Git actions were performed to prepare it.
