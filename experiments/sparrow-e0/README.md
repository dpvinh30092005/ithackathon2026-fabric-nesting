# E0-A completion and solver selection review

13 December 2026 · QTest1 · local research · A0–A2 only

**Recommendation — reuse the C++ solver and establish a fresh matched reference first.** The historical full C++ solver beat archived C2-L on 16 of 30 and tied the other 14. The integrated tree already does weighted separation, local and global pose sampling, vector descent, perturbation and cross-worker sharing. The merge mainly changes the default time allowance and adds opt-in studies. It supplies no demonstrated new default algorithmic win at 60 seconds.

**E0-A passed its bounded implementation checks.** A real overlapping target went from one set to two through the independent serialized validator. This establishes that the adapter can work. It gives no estimate of competition performance. The four planned cases all gave C++ construction a one-set head start over C1 historically. An end-to-end comparison would conflate recovering that deficit with the value of separation.

The official competition DOCX supplied by the owner governs. The objective is lower total wasted area (WA), with time for a tie under the stated tolerance. Every complete set earns its original area. Incomplete sets, changed geometry and reflection are inadmissible. The owner confirmed local and competition reuse including AI assistance, then authorized isolated toolchain preparation. The organizer checker, judge timing environment and acceptance of a two-process submission remain unverified. The owner retains all promotion, implementation, Git and submission decisions.

## 1. Checkout and boundaries

| Item | Observed locally |
|---|---|
| HEAD, branch and local tracking ref | `QTest1` = `origin/QTest1` = `78ad7d6e1827f34822895ee46f78891b07893461` |
| Integrated main | `main`, `origin/main` and merge base with HEAD = `434f6bc5833145448ac225f3c35411438c35858e` |
| Merge | `dbbf6104b10970f8c39f95afd34f3f081e2949f9` with parents `26606a9b09fb60227bf944a6608fbbfd3120eac9` and the main commit above. HEAD adds the Phase 3E experiment. |
| Solver trees | HEAD and integrated main both `feb89d9542e7033681fe82bb4654991e7358dd93`. Audited `fd5ae2647698e876e6db535065989b3f5433c83e` used `2614522d8216de466d70aa9306ada696030182fc`. |
| Working state | Clean at entry. Index unchanged. Only the E0-A additions and four edits below are pending. No remote refresh, Git mutation or external publication. Remote freshness is unknown. |

The following is the complete edit inventory relative to HEAD.

- Added `experiments/sparrow-e0/{Cargo.toml,Cargo.lock,README.md}`, `src/{main,contract,geometry,separation,termination}.rs` and `tests/{geometry_contract,separation_contract}.rs` under that directory.
- Added `experiments/csharp/src/Sparrow{Experiment,Geometry,Metrics,Pose,Process,Request,Response}.cs` and `experiments/csharp/tests/SparrowExperimentTests.cs`. Each new C# file defines one named type.
- Edited `experiments/csharp/src/Program.cs`, [AI_USAGE](../../docs/AI_USAGE.md), [THIRD_PARTY](../../THIRD_PARTY.md) and [filemap](../../filemap.md). This README carries the review so no new benchmark infrastructure or governing document is needed.
- Retained C++, C# construction, geometry, search, Output, Validator, project files, historical binaries and exports, v1.3 and upstream sources. The merge affects the comparator, with no change to the accepted worker interface. No new benchmark, Phase 3 reopening, external solver integration beyond A, independent Jagua backend, raster work or plan edit.

## 2. A0 source, notices and offline build

[Cargo.toml](Cargo.toml) pins [Sparrow 0.3.0](https://github.com/JeroenGar/sparrow/tree/6186a79ecc33ba74a4b559b74eb68910c830e073) at `6186a79ecc33ba74a4b559b74eb68910c830e073` with no optional features. The graph has one registry Jagua-rs 2.0.0 with only `spp`. No optional SIMD, nightly, upstream edits or vendoring. [Cargo.lock](Cargo.lock) fixes the complete graph.

The registry package checksum is `bd9a7090b532d11d6e6a7ef3ad50646848b3a59025dc7970f2a77c38dcd743fd`. Package VCS metadata and all 73 source blobs match release `783a1f27171c3ee64c0ac7282d961ff210bb97ee`. Compared with reviewed `8a2c6555f22b607c2767f1b92018c64fe6619362`, only `src/probs/bpp/entities/{problem,solution}.rs` differ under src. BPP is disabled. The later workspace's geo 0.34 differs from the release's 0.33 dependency, locked here to 0.33.1. The comparison establishes SPP source parity, without claiming identical transitive behavior.

[Terms and attribution](../../THIRD_PARTY.md#e0-a-isolated-rust-experiment) cover the 78 resolved external packages including target-specific crates. Preserve the Sparrow MIT text and Jagua MPL source access and notices. Local evidence in ignored `runs/e0-a-env/` includes `metadata.json`, `parity.json`, `additional-notices.txt` and `THIRD-PARTY-NOTICES.txt`. A fresh checkout needs its own cache and notices. No distribution has taken place.

Windows x64 GNU, isolated stable rustc 1.100.1 (20ddd0171), Cargo 1.100.1 (3acc79c0c), upstream minimum 1.90. Checksum-verified rustup with no persistent PATH change. Rust MinGW GCC 14.2.0 and GNU ld 2.44 linked the initial build after adding matching as and dlltool from w64devkit x64 2.12.0 (binutils 2.47.20260726, release archive SHA-256 `1d4842404cc394b15e49978707e8995c8ba29da366bcd2c34561381ddd556d5e`). The selected build uses stable bundled rust-lld, self-contained CRT, stripped symbols and no inserted timestamp.

### Reproduction with the prepared cache

Use a fresh PowerShell session at the repository root. Keep the recorded stable toolchain, w64devkit utilities, locked Cargo git and registry caches, restored .NET packages, Python for synthetic process stubs and the pinned archive for the existing regression suite. No network is required for these commands. Check exit codes before proceeding.

```powershell
$iso = Join-Path (Get-Location) 'runs/e0-a-env'
$env:CARGO_HOME = "$iso\cargo"
$env:RUSTUP_HOME = "$iso\rustup"
$env:CARGO_TARGET_DIR = "$iso\target"
$env:RUSTUP_TOOLCHAIN = 'stable-x86_64-pc-windows-gnu'
$bin = "$env:RUSTUP_HOME\toolchains\$env:RUSTUP_TOOLCHAIN\lib\rustlib\x86_64-pc-windows-gnu\bin"
$env:PATH = "$iso\w64devkit\bin;$bin\self-contained;$env:CARGO_HOME\bin;$env:PATH"
$env:CARGO_NET_OFFLINE = 'true'
$env:RUSTFLAGS = '-C linker=rust-lld -C linker-flavor=ld.lld -C link-self-contained=yes -C strip=symbols -C link-arg=--no-insert-timestamp'
$env:RAYON_NUM_THREADS = '2'
$env:NESTING_E0_WORKER = "$env:CARGO_TARGET_DIR\release\sparrow-e0.exe"
$env:NESTING_E0_ROUNDTRIPS = "$iso\roundtrip.json"
$env:NESTING_E0_FULL_TIMING = '1'
Push-Location experiments/sparrow-e0
rustc -V
cargo -V
cargo fmt --check
cargo build --release --frozen
cargo test --release --frozen -- --nocapture --test-threads=1
Get-FileHash $env:NESTING_E0_WORKER
Pop-Location
Push-Location experiments/csharp
dotnet test tests/Nesting.Tests.csproj -c Release --no-restore --logger "console;verbosity=detailed"
Pop-Location
```

The worker environment variable enables real integration rows. Without it the tests include the scripted adapter only. The round-trip file transfers exported Rust poses to the C# test, which otherwise uses one local pose. Full timing adds two cases lasting about 57 seconds each. SDK 8.0.428 is selected from the C# directory, runtime 8.0.34.

| Artifact | SHA-256 |
|---|---|
| Cargo.lock | `db1bac60dea0f5dff056dcc46833bd31fc1082b431bca35c7288e6d0a1faaeb3` |
| Selected sparrow-e0.exe, target and independent twin01 builds | `09ff206615571f541f5052bf6c1ee48b5789d823603c24b00fbc842792df6e13` |
| Final Nesting.dll | `24affcec8d5dc00a8717e09eb7e0e17a97c2b47b80458e63544c67d2163043b9` |
| Nesting.exe | `d2d0f4c1b45f3866e71220a059ae619d14b630a55c04a554387bde62e2ec7ba0` |
| Final Nesting.Tests.dll | `7701bc2c64a7ad20cfa27051a552de4f9f32f7fe5c5471de946d766ab87bdc8b` |
| Returned poses | `496a8910da3cab53628fedf62b8215c1b18560d6c6709f7090d4f292ffd3e3d2` |
| Local notice bundle | `ad4707c76ce63a7174c1fa24cbdfa5966a646c1ae781d45897610bda697f183e` |

**Reproducibility is conditional.** The GNU build embedded a PE time. Suppressing it still left generated `getrandom` import-library names containing a temporary path and different ordering of bcryptprimitives.dll. The selected LLD build matched bit for bit in `target` and `twin01`. The alternate `rebuild` directory produced `782f45e00d2caf5aeae92564b6cd77e008a78f4d298f9753228899bdca9f1fd6` with different DLL import ordering. Evidence in `build-hashes.txt`, `lld-hashes.txt` and `twin-hashes.txt`. Freeze the actual executable hash per experiment. Path-independent binary identity is unverified.

## 3. A1–A2 execution contract

1. [Program.cs](../csharp/src/Program.cs) starts the clock at managed entry, parses once, creates the empty Output, runs Construction, then dispatches only explicit `--phase e0-sparrow` with two workers. Construction remains the default. The process uses the configured worker path or a sibling executable. It never gives the worker a competition output path.
2. [SparrowExperiment](../csharp/src/SparrowExperiment.cs) takes an immutable snapshot. [SparrowGeometry.Request](../csharp/src/SparrowGeometry.cs) sends the sheet, type arrays, exact demand `(n+1)q`, local vertices, radii, incumbent poses, seed and time left. At most two initializations per target. Only an ordinary candidate rejection can retry. A published gain resets the per-target counter. No further work at the area bound. I limited this experiment to 4,096 target occurrences because each Sparrow tracker allocates a triangular matrix of two floats per pair (about 64 MiB each there, with multiple copies). Larger targets retain the existing layout with `tracker_capacity`. This is a research resource limit, never a validator or set-count rule.
3. [main.rs](src/main.rs) and [contract.rs](src/contract.rs) require one newline-framed request, exact incumbent and target counts, no reflection and two workers. [geometry.rs](src/geometry.rs) constructs ExtSPInstance, Importer with both optional geometry reductions disabled, then import_instance. It sets `base_strip.set_width(L+2)` **before** SPProblem::new to override the derived width. Raw height is W+2, shift (+1,+1), minimum separation 1 mm. Jagua applies +0.5 item offset and −0.5 container offset. No extra physical clearances.
4. Polygon anchor is original vertex zero. Disk anchor is its true center. C# subtracts the original vertex zero once in Piece.Local. Rust applies the shift and passes radians through `ext_to_int_transformation` with the imported pre-transform. SPPlacement carries that internal transform. Jagua's SPP export undoes preprocessing. The adapter subtracts the shift once and converts exported degrees to radians. [separation.rs](src/separation.rs) restores the incumbent, then seeds one more set with random angles and bounding-box positions. An oversize orientation can start in conflict.
5. Assert zero demand, check initial snapshot, run upstream `Separator::new → separate` with the exploration separator settings and two workers. No optimize, exploration or compression pipeline. [Audit](src/termination.rs) checks fixed width on progress, dimensions and per-type counts on every exposed solution, returned best and final live snapshot, plus final remaining demand. Individual transient remove/reinsert operations are private to upstream. Snapshot auditing does not observe every move.
6. [SparrowProcess](../csharp/src/SparrowProcess.cs) sends one bounded JSON message. It drains both streams asynchronously through EOF even after overflow. Request and response limit 8 MiB each, stderr capture 64 KiB. It rejects oversized, truncated, malformed, reflected, late and inconsistent data. Parent regrouping uses type occurrence counts, independent of mutable Jagua keys. [SparrowExperiment.Accept](../csharp/src/SparrowExperiment.cs) calls unchanged [Output.TryPublish](../csharp/src/Output.cs) → F12 serialization → [Validator.Check](../csharp/src/Validator.cs) → staged byte comparison and replacement if file-backed → immutable publication. An expected InvalidDataException means rejection. Positive or zero loss has no veto or certification power. Malformed, expired, cancelled, worker failure, cleanup failure and publication failure are separate outcomes. Cleanup or publication failure yields exit 2. Other expected failures leave the incumbent available. Unanticipated defects are not converted into successful gains.

### Deadline and failure evidence

All caps are offsets from the same parent origin. At 60 s the constructor gets up to 12 s, stdin EOF requests cooperative termination at 55 s and a still-running tree is killed at 57 s with a further bounded 500 ms wait. The child also polls elapsed budget and EOF through Stop. Cancellation shortens grace to at most 100 ms. Late replies never enter validation. Admission requires at least 250 ms or twice the slowest validation seen, whichever is greater, plus 500 ms finalization allowance before the end. Recheck after conversion. The parent deadline still applies inside serialization and validation. These estimates are based on synthetic evidence only.

| Controlled stimulus | Observed result |
|---|---|
| Hung root with sleeping descendant, 60 s | Kill requested at enforced cutoff, completion at 57.137 s. 2.121 s after cooperative stop, one forced, one root reaped. |
| Continuously saturated stdout and stderr, 60 s | Completion at 57.071 s. 2.068 s after cooperative stop, one forced, one reaped. |
| Reply after EOF, short test | Expired at 611.442 ms, 9.688 ms shutdown, no kill. |
| Cancellation, short test | Cancelled at 605.288 ms, 195.509 ms shutdown including grace, forced and reaped. |
| Exit 13, invalid JSON, missing fields, partial frame, 9 MB stdout + 1 MB stderr | Worker failure or malformed as appropriate. All reaped, no replacement. |
| False zero loss, repeated invalid layout, unavailable publication directory | Validation threw as expected. Two ordinary rejections stopped retries. Separate I/O failure preserved prior bytes. |
| Short budget under build load | Initial 3 s CLI observed 3.324 s external including launch despite finishing inside managed budget. Tightened only E0 short budgets to reserve at least 1 s after kill and 200 ms between stop and kill. 60 s offsets unchanged. |
| Final synthetic 10 × 5 sheet, 5 × 5 squares | 1 s budget launched no child. At 3 s both file and stdout runs rejected two infeasible targets, reaped both, retained n=1, WA=25. External 1.402/1.294 s. Conversion 11.110/14.359 ms, worker 922.793/931.818 ms, max validation 0.426/0.567 ms, final write 0.001/0.148 ms. |

File-backed publication includes disk flush in validation time. Earlier synthetic publication reached 76.547 ms under contention. Final write excludes process launch, teardown and time already spent checkpointing. This is a supervised child cutoff, with no hard OS guarantee for a blocked parent disk write, stdout consumer, process launch or an escaped descendant. A separate whole-process clock remains necessary.

## 4. Synthetic verification and regression impact

| Run | Discovered and executed | Passed | Failed | Skipped |
|---|---:|---:|---:|---:|
| Pre-change C# Release | 66 | 66 | 0 | 0 |
| First combined C# run including actual worker | 94 | 94 | 0 | 0 |
| Combined with two full-duration cases | 96 | 96 | 0 | 0 |
| Final focused C# run after short-budget adjustment and relink | 3 selected | 3 | 0 | 0 |
| Rust Release contracts, 8 geometry + 2 separation | 10 | 10 | 0 | 0 |
| Rust with pose export and final linker | 2 selected in two commands | 2 | 0 | 0 |

Counts overlap. Rust has zero additional main unit tests. The focused runs exercised the new export bridge and relinked adapter. The earlier combined suite was not repeated after the small-budget change. The final CLI checks cover the affected dispatch. Raw local logs in `runs/e0-a-env/` include `rust-tests.txt`, `csharp-tests.txt`, `drift.txt`, `lld-a17.txt`, `focused.txt`, `cli.txt`, `short-cli.txt`. The initial 94 count and pre-change 66 are prior runs, not additional independent cases.

| Fixtures / path | Contract and result |
|---|---|
| A01–02 | Both existing statement layouts pass, n=1/2 and WA 8,982,546.018366 / 8,965,092.036732. |
| A03–06 | Original edge fit and exact gap pass. Out of bounds and 0.999 mm fail. For a 10 × 5 exact fit Jagua's item and container bboxes both measured (0.5,0.5)–(11.5,6.5), yet the proxy rejected contact. |
| A07–10 | Disk–disk and mixed clearance, containment and concave pocket fixtures. A radius-1 disk at (5,5) fits the U, at (4.999,5) fails. Original circles remain analytic. |
| A11–14 | Nonzero origins near 10⁹, asymmetric rotation, reverse conversion, unchanged pose serialization, reflection, vertex order, scaling, omission and a 256-vertex collinear-chain input. |
| A15–17 | Quantities 2+3 become 4+6. Wrong dimensions, partial, extra or wrong-type occurrences fail. Real overlapping square separation succeeds. |
| A18–20 | Over-area target retains empty output. Precision loss and a 0.8 mm slit exercise conservative offsets. Original slit area 136.79999, offset area 168.7356 even with optional closure off. Invalid zero-loss replies cannot displace saved bytes. |
| A21–24 | Cancellation, process crash, partial/late result, admission reserve, failed publication and empty fallback. |
| A25–27 | Complete regrouping after movement, saturated pipes, hung process tree and two simultaneous independent real workers. |
| Unchanged modes | Exact-fit CLI returned identical n=1 bytes across default, c1, safe-only, repeat, lns, lns-restart, lns-eject, adaptive, adaptive-mix, fidelity, both lns-failure modes and E0. Invalid E0 thread count and safe-only combination rejected. This smoke test checks dispatch. Existing regressions cover search behavior. |
| Retained controls | No changes to B0/B1, C1, C2-L, C2-A/F/G, checker or historical records. No rerun of optimization benchmarks. |

**Known-solvable target.** A17 starts with a square at (7,2) on 20 × 10, seed 1. Raw 22 × 12, target two. Initial loss 39.299126 → 0, two moves and 394 evaluations. The listener reports zero completed iterations on this immediate success. Final focused concurrent adapter paths took 81.490 and 79.833 ms in the worker supervision interval and 0.492 and 0.534 ms for publication. Both retained the previous immutable object, published n=2 and independently rechecked the serialized bytes. The CLI fallback example above exercises the opposite outcome.

### Precision and proxy disagreement

The 128-gon uses r/cos(π/128). After conversion, every f32 support edge is checked in double, with a 10⁻¹² relative numerical guard and up to 16 trials increasing only the proxy radius by one f32 ULP. Tested radii 1, 2, 50, 291 and 750 enclosed the originals. Maximum radial excess at 750 was 0.2260525759 mm. In the mixed placed-disk sample the minimum distance to an inflated supporting line was 1.4996946702 mm for radius 1. The observed offset differs from the ideal 1.5. No adjustment is applied to returned poses.

Across 1,000 asymmetric poses, the maximum per-pose vertex displacement averaged 0.0000672980 mm and peaked at 0.0000910831 mm. All 1,000 exceeded 0.000001 mm against the **intended** pose. **All 1,000 passed individually** when the returned pose was applied to the original double vertices, serialized and independently fitted by the validator. Drift changes position or angle. Rigid fit measures whether the submitted vertices can come from one proper rigid transformation. The former can still break a tight contact in a multi-piece layout.

| Sample | Queries | Reference conflicts | Extra proxy conflicts | Missed conflicts |
|---|---:|---:|---:|---:|
| Disk pairs | 5,000 | 1,926 | 1,524 | 0 |
| Axis-aligned square pairs | 5,000 | 1,926 | 1,520 | 0 |
| Square and rotated disk proxy | 1,000 | 200 | 591 | 0 |
| Total | 11,000 | 4,052 | 3,635 | 0 |

Positive means conflict. The independent scalar references use the requested double placements and analytic separation at 1−10⁻⁶. Near-threshold values are compared as represented. Tests concentrate on contact, including 0.999, 0.999999, 1 and 1.001 mm. The table measures end-to-end proxy disagreement, including rounding, offset and collision semantics. It cannot attribute all disagreement to the collision engine or establish a population error rate. Zero sampled misses is no safety proof. Unrepresentable coordinates, collapsed features, failed imports, unsupported capacity and wire limits leave the incumbent in place. No new geometry margin or upstream change is proposed.

## 5. What actually runs in integrated C++

**Source observations.** Paths below are relative to [solver/src](../../solver/src) at `434f6bc5833145448ac225f3c35411438c35858e` and identical at HEAD. Compared with fd5ae264, only `main.cpp`, `opt/explore.cpp`, `opt/state.cpp`, `opt/state.hpp` and `place/portfolio.cpp` changed under solver (74 additions, 16 deletions). The geometry, checker, NFP kernel and GLS move engine are inherited. Build script and CMake are unchanged. `tools/bench.py` changed scoring/reporting. Compare raw rows with a common scoring rule.

| Capability and exact caller | Active behavior and limits | Evidence |
|---|---|---|
| [main.cpp](../../solver/src/main.cpp) main → [place/portfolio.cpp](../../solver/src/place/portfolio.cpp) runPortfolio, variantConfig, searchN | Atomic job index, up to 16 hardware threads by default, 16 variants. Start around 0.79 × gap bound, adjust using used length in a strip up to 3L, keep complete layouts and longer strips. Five BLF runs per variant after feasibility, up to 12 before. | [portfolio.hpp](../../solver/src/place/portfolio.hpp), historical B0. Additional seeded variants beyond 16 require the new flag. |
| [place/blf.cpp](../../solver/src/place/blf.cpp) itemOrder, blf, Blf::place, assignSets and [geom/polygon.cpp](../../solver/src/geom/polygon.cpp) policyAngles | Expand exact multiplicities. Descending area or minimum-box length, seeded adjacent swaps with probability 0.15 where enabled. In2/In4, hull-edge and minimum-box bases. Group identical occurrences into complete sets. | Historical B0 won 13 cases against C1 and lost one. No isolated estimate for ordering. |
| [io/problem.cpp](../../solver/src/io/problem.cpp) buildPolygonShapes/buildCircleShapes → [geom/offset.cpp](../../solver/src/geom/offset.cpp) inflateMiter/simplifyOutward | Double vectors, 0.501 mm inflation, 0.25% outward simplification area budget and 0.001 mm additional NFP offset. Disk proxy 32 sides. Original geometry kept separately. | [ALGO §§1, 9](../../docs/ALGO.md) reports 41.4 → 14 mean vertices and faster collision and NFP primitives. Those are historical microbenchmarks. |
| [place/nfp.cpp](../../solver/src/place/nfp.cpp) NfpCache::nfp → computeNfp and Blf::region/verify | Cached Minkowski differences via edge quads plus fill paths, bottom-up Clipper2 unions at 10⁴ units/mm. Per-kind strip region subtracts newly committed obstacles by nonzero Difference. Grid and direct collision check candidate poses. | Shared mathematical task with C1. Changing language alone gives no new search coverage. |
| [collide/grid.cpp](../../solver/src/collide/grid.cpp) Grid::query, [collide/collide.cpp](../../solver/src/collide/collide.cpp) collide/overlapProxy, [opt/state.cpp](../../solver/src/opt/state.cpp) State::eval/move | Uniform spatial grid, AABB, inscribed poles, bounded edge checks and containment. Evaluate weighted pole-overlap proxy only after collision, stop at incumbent candidate cost, update incident conflicts and grid. No Boolean region reconstruction inside GLS. | Source explains a potential advantage over C# repair. It is not a measured speedup over Jagua. |
| main → [opt/explore.cpp](../../solver/src/opt/explore.cpp) improve → explore | Only if phase 2 enabled, validated phase-1 n equals portfolio n and n < ubGap. Target solvedN+1. Reuse overlength strip or append one BLF set. Work down from feasible length by adaptive shrinking, typically clamp into the inner-fit bounds. Final target must fit L. | B1 historically added 10 sets on 30. Construction plus improvement is measured, individual substeps are not. |
| [opt/gls.cpp](../../solver/src/opt/gls.cpp) Searcher::separate/searchPosition/refine, [opt/state.hpp](../../solver/src/opt/state.hpp) Params | Shuffle conflicting items. Up to 32 distributed and 32 focused samples, three retained candidates, at most 60 descent evaluations per candidate. Shuffled ±x/±y steps grow ×1.5 or halve. Continuous ±θ refinement requires freeRot, off by default. It starts at 1° and stops below 0.02°. | ALGO §13.2 T5 vs T6 mean n 18.760 vs 18.720, an inconclusive small difference. No basis to enable free rotation everywhere. |
| State::updateWeights and Searcher::separate | Sparse pair weights grow ×1.2–2 by relative conflict, decay ×0.95 to floor one. Track best raw overlap separately. Three strikes, 50 non-improving iterations per block and 1% reset threshold by default. | This GLS family was already present in fd5ae264. |
| explore, disrupt and improve adoption hooks | Reuse best infeasible state at the same length, swap two large different types of similar box size, clamp, retry up to four times before backing off. Workers can adopt a shared shorter feasible strip at shareTol 0.001. Dynamic shrink and sharing are active. | A two-item swap plus a many-item conflict sweep differs from explicit destroy and reinsert. No production blocker-set ejection, learned operator selector, raster masks or dual scanlines found in this chain. |
| main, publish, publishStrict, Output::writeLocked and [validate/validate.cpp](../../solver/src/validate/validate.cpp) check/dropViolatingSets | Empty fallback before parse, stage and rename with direct-write fallback, phase 1 may drop offending sets, phase 2 requires exact N. Original geometry with stricter 1.0001 mm internal gap. Watchdog waits on publication lock. 100 s default means 12 s construction, 97.5 s search stop, 99.75 s watchdog. At 60 s the last two are 57.5/59.75. | Validation is before layoutJson. External serialized checking remains essential. Rename fallback and waiting for a write are residual risks. |

**Actual merge delta.** The former 60 s default became 100 s. `--variants` can expand the portfolio. `--param restartStall=S` enables shared restart epochs only for positive S. Mode 0 uses further ranked strips or re-append, mode 1 fresh BLF. `appendStart=K` diverts the last K workers. Defaults are 16 variants, restartStall=0, restartMode=0, appendStart=0. Existing startSort=0, stall=0 and freeRot=false remain. No new default restart policy. The default branch still pays a small amount of extra control logic. Wall-clock parallel outcomes can vary even with identical seeds.

## 6. Historical evidence and baseline identities

All figures below are historical repository results. They provide engineering priors. They do not represent a fresh controlled comparison or official judge scores.

| Reference | Inputs | Sets | WA mm² | Evidence and decision |
|---|---:|---:|---:|---|
| B0 / B1, fd5ae264 | 30 | 543 / 553 | 62,886,351.18 / 58,262,356.66 | [Paired archive](../../docs/benchmarks/phase2-csharp/paired.csv), mean 10.65 / 57.58 s, full won ten and tied twenty. Retain both. |
| C1 / C1-R | 30 | 531 / 531 | 67,001,015.78 each | [C1](../../docs/benchmarks/phase2-csharp/README.md), repeat tied all cases. Preserve default. |
| C2-L | 30 | 535 | 65,517,404.66 | Best historical C# quality. **Only six external timings. The other 24 wall times, exits and timeout states are unknown.** No imputation. |
| C2-A / C2-F | 30 | 534 / 533 | 65,851,192.68 / 65,736,328.84 | [Full and diagnostic table](../../docs/benchmarks/phase3-csharp/comparison.csv). Neither surpassed L. |
| C2-M, archived as C2-A2 | 4 | 67 | 8,847,941.90 | [Review](../../docs/benchmarks/phase3-csharp/Phase3-review.md). Lost to L by 67,965.38. Stop. |
| C2-G Off / Uniform / Ranked | 4 | 67 / 65 / 65 | 8,779,976.52 / 9,549,893.20 / 9,549,893.20 | [Phase 3E](../../docs/benchmarks/phase3e-c2-g/README.md). Both lost 71 and 332, tied 787 and 401. Closed. |
| B-Main | pending | — | — | Strongest defensible integrated **candidate** is the tuned full default family. No verified current executable or matched quality ranking. |

[Earlier 1,000-case report](../../docs/results.md) uses commit 022afa6 on a Ryzen 7 4800H with different phase-1/full allocations. Full reported 18,374 sets, WA 1.87142×10⁹, 0 invalid/timeouts. [ALGO §14](../../docs/ALGO.md#14-improvement-study-2026-12-12) reports two late gains on 50 trajectories at 100 s, none on the weak ten, maximum 97.63 s across those 60. That is within-trajectory evidence. The later 1,000-file 20 s A/B of 32 variants + startSort gained 4 sets, 60 wins/56 losses/884 ties, WA −0.17% with +1.21 s median construction. The authors judged that within noise. Restart trials ranged from −3 to +1 sets. Avoid resurrecting these settings based on an earlier optimistic projection.

**B-Main provenance.** Source and solver tree are pinned in §1. Define B-Main-100 as full `--time 100 --threads 2 --seed 1 --variants 16 --free-rot 0 --stall 0`, no phase1-only, iters or param overrides. B-Main-60 changes only time. Proposed Release build per `scripts/build.ps1` / CMake with audited GCC 16.2 and -O2 if available. No matching executable in the checkout, no build performed, compiler availability and executable SHA-256 pending. The archived B1 binary `snapshot/build/nest.exe` inside the audit zip hashes to `e823925d1da5c3d5347eacc3f242db3f97b8c18fdddd305936beac457c1a57be`. Never assign that hash or the older 1,000-case scores to B-Main.

## 7. Mechanism comparison and decisions

The [Sparrow paper](https://arxiv.org/abs/2509.13329) and [Jagua paper](https://arxiv.org/abs/2508.08341) motivate the comparison. The actual worker is narrower. Source paths here are relative to the pinned [Sparrow src](https://github.com/JeroenGar/sparrow/tree/6186a79ecc33ba74a4b559b74eb68910c830e073/src) and [Jagua release src](https://github.com/JeroenGar/jagua-rs/tree/783a1f27171c3ee64c0ac7282d961ff210bb97ee/jagua-rs/src).

| Question | Active E0 worker | Material difference from §5 |
|---|---|---|
| What counts as conflict? | `quantify/mod.rs::quantify_collision_poly_poly` takes the square root of surrogate overlap plus ε² and scales by hull-based penalty. `quantify_collision_poly_container` scores wall violations. `quantify/tracker.rs::CollisionTracker` stores triangular pair and separate wall entries. | Both use geometric proxies. C++ clamps to inner-fit bounds and tracks sparse colliding pairs. Wall penalties, memory and loss scales differ. |
| Which queries and updates? | `eval/sep_evaluator.rs::SeparationEvaluator`, Jagua `collision_detection/cd_engine.rs::CDEngine` hazard collection and registration, quadtree and surrogates. `optimizer/worker.rs::SeparatorWorker::move_item` removes and places with a new key, updating the tracker. | C++ translates cached shapes, queries a grid and updates incident pairs. Both avoid Boolean feasible regions in this hot loop. The C# constructor still pays NFP costs. Jagua throughput advantage is unmeasured. |
| Which guided search? | `optimizer/separator.rs::Separator::separate`, `consts.rs` and tracker. Pair growth ratios 1.2–2 and decay 0.95. `move_items_multi` synchronizes both workers to the same master and retains the lowest weighted sweep. | Same pressure mechanism. C++ runs longer independent trajectories and shares feasible lengths. Correlated sweeps and snapshot copies can help convergence or cost diversity. |
| Which positions and angles? | `config.rs`, `sample/search.rs::search_placement`, `sample/uniform_sampler.rs::allowed_poses`. 25 focused and 50 container samples, 16 evenly spaced initial angles for continuous permission, three descent starts. `sample/coord_descent.rs::refine_coord_desc` includes diagonals and angular wiggle, then a finer pass on the best. | C++ defaults to a small policy bank and orthogonal point probes. Its optional local angle axis already exists. Diagonal moves, fine refinement and synchronization are plausible differences, with no attributed gain yet. |
| What perturbation? | Exact fixed target, seeded additional occurrences, repeated shuffled moves of conflicting items. Upstream exploration and compression are never called. | C++ already uses strip continuation, global and local pose samples, a two-item disruption and append. E0 bypasses the strip schedule and can lose beneficial continuation. Neither is a scored multi-piece blocker destroy operator. |

### Differentiation matrix

Classes are 1 equivalent, 2 stronger existing implementation with evidence, 3 different implementation of the same algorithm, 4 complementary, 5 unexplored in the active solvers and 6 insufficient evidence. Cost is incremental engineering effort, not measured speed. A quality comparison of entire solvers cannot isolate a single kernel.

| Problem / mechanism | Class | Reuse, difference and remaining hypothesis | Cost and disposition |
|---|---:|---|---|
| Fixed complete counts and original coordinates | 1 | `assignSets` and C# Output enforce the same proportional goal. The independent serialized refit catches conversion and ordering errors. | Low. **Retain** both checks. |
| C1 construction vs B0 | 2 | [Construction.Run](../csharp/src/Construction.cs), [Blf.Place](../csharp/src/Blf.cs), [Nfp](../csharp/src/Nfp.cs) and C++ both build NFP portfolios. B0 saved 4,114,664.60 mm² historically. Exact-fit handling remains useful as a fixture. | Low to reuse. **Reuse** C++ starts. Freeze C1, stop repeat-only work. |
| NFP union, simplification, collision caches | 3 | Same forbidden translations, different cache reuse and proxy geometry. C++ already has incremental region subtraction and direct checks. No evidence that a second implementation removes the limiting cost. | Medium. **Reuse** active C++ kernels. Profile before changes. |
| C2-L and explicit ejection | 4 | [Alns.Run/Destroy/Repair/Eject](../csharp/src/Alns.cs) removes random/frontier/cluster subsets and repairs deficits. Separate lns-eject can remove sampled blockers. Eject requires its own switch. C++ disrupt swaps a pair. L gained four sets over C1, zero file wins over B1. | Medium. **Retain** L as control, **defer** ejection transfer absent complementary wins. |
| C2-A and C2-M | 3 | Weighted destroy/repair choices, regret, restarts and mixed workers address basin selection. Different controls from adaptive C++ shrink. Both missed their gates. | Medium. **Stop** further policy tuning. |
| C2-F contact / orientation refinement | 4 | Exact contact proposals can rescue proxy losses. [Phase 3 review](../../docs/benchmarks/phase3-csharp/Phase3-review.md) found 13 fits from 1,601 probes, zero accepted contacts on diagnostic winner 549. Attribution missing. | Medium. **Defer** until a specific missed legal contact blocks a set. |
| C2-G | 4 | Failure-conditioned blocker selection added no sets on the matched screen. C++ lacks this operator, yet differentiation alone has no value. | **Stop**, closed. |
| E0 fixed-container GLS | 3 | Indexed penalty repair is already active in C++. Direct n+1, diagonal/angular proposals and synchronized sweeps may rescue a stalled target. A17 proves execution only. | Low to retain, medium for fair comparison. **Defer** E0-B pending reference. |
| E1 rewrite | 1 | Weighted per-pair separation and original checks already exist. No demonstrated limitation requiring a port. | High. **Stop** stand-alone rewrite. |
| F / E2 Jagua queries | 3 | Quadtree hazard collection vs uniform grid for the same moves. Potential savings on irregular sparse candidates may be offset by update, storage and conversion costs. | High. **Defer** integration. |
| C2-H and [irregular packing LNS](https://doi.org/10.1016/j.ejor.2026.06.039) | 6 | v1.3 §10.7 suggests setting removal size from geometry before search. Multi-bin assignment does not transfer directly. Publisher text unavailable in this review. No verified benefit beyond existing adaptive repair. | Medium. **Defer** pending methodology and a measured conditional opportunity. |
| C3 / 4A–B [raster descent](https://arxiv.org/abs/2104.04525) | 5 for evaluation, 3 for descent | Merged row and column runs allow discrete directional line searches with corner filtering. C++ takes adaptive point steps in continuous space. Run-based search may cross plateaus but costs masks, quantization and arbitrary-angle rebuilds. | High. **Defer** pending matched trace evidence. No measured speed claim. |
| C4 / 4C and Phase 5 | 4 | Raster ranking followed by vector checks or sharing time between solvers could exploit different wins. No proven complementary gains after charging overhead. | High. **Defer** combination. |
| C5 genetic order / C6 patterns | 5 / 4 | Persistent selection and recombination differ from adjacent swaps. Reusable composite layouts differ from independent placement, but §14.3's pair/row evidence is weak. | High. **Defer** GA, **stop** current pair/row route. |
| Phase 6 packaging | 4 | Preserve independent checker, offline build and validated fallback for whichever solver earns promotion. | Medium. **Retain** as a final gate. No release now. |

## 8. Proposed v1.4 amendments and next decision

**Planning only.** Keep the official brief and historical ledger, add B-Main with explicit budget suffixes, and make new phases conditional on measured gaps. Separate solver quality, equal-start component contribution and query throughput. Keep missing timings unknown. Replace language milestones with the following priority order.

### First approval requested — a C++ reference check only

The archived [paired inputs](../../docs/benchmarks/phase2-csharp/paired.csv) show why the proposed E0 cases are poor standalone separator tests.

| ID | Historical B0 | B1 | C1 | Fresh Phase 3E Off |
|---|---:|---:|---:|---:|
| 787 | 16 | 16 | 15 | 15 |
| 401 | 14 | 14 | 13 | 13 |
| 71 | 25 | 25 | 24 | 25 |
| 332 | 14 | 14 | 13 | 14 |

B0 and B1 tied in count on every one. Phase 3E Off recovered two construction deficits, with no wins over historical B0. Different runs mean this is motivation for a matched test. It cannot predict fresh results.

**Smallest useful next screen** — eight solves, two configurations, four files. Compare archived B1-R with B-Main-60. Pick 48 and 329 as the highest- and lowest-set-area cases among historical B1 gains over B0, and 71 and 332 as the two Phase 3E recoveries. This spans both improvement and tie behavior under the WA weighting. It is a deliberately selected regression check, never a general ranking. No E0 or C# solver arm. B-Main-100 remains a distinct later budget question.

| File ID | Input SHA-256 from archived manifest |
|---|---|
| 48 | `566229c85b68c36492e5fd16efbf53267b27ea95151de1f0c6a9906ca45b1f4d` |
| 329 | `86e3d13cf813a626bd17684f6cf930e1c1e4725ee16a435a8b7152a417b4ae9d` |
| 71 | `29ac701c008a31d996a3d420802a253090b63a6b46808cbddf28eb651deb6106` |
| 332 | `3a110e10df24df305a11e9743e7bce860c0ddb11452b982a3b2f9d06e1c0b205` |

1. Verify archive SHA-256 `9d008a74faccb55314adfe8ef1a945e598afc2993038fcff616f69f811a5b30f`, manifest `ad45082ed1e565dfb7f5cbcddefc87c8da218f933e10160a017a680df0b3b724`, executable and all four input hashes. Freeze toolchain, configuration, source tree and executable hashes before launch. Build only the current C++ control in an isolated build directory after approval. Stop on mismatched dependencies or unresolved compiler equivalence.
2. Same quiet machine, record CPU, OS, power mode and available memory. Separate waves of four concurrent processes, two threads each, seed 1. Identical explicit 60 s setting, free rotation off, stall off, defaults otherwise. Only B-Main accepts explicit variants=16. No data-dependent switches. Use a matched external 60 s wall allowance including launch and exit. Record any overrun as a screen failure, preserve separate 110 s safety and 120 s official-limit classifications. No timing inferred from stderr.
3. Validate all serialized outputs with the same `tools/checker.py` SHA-256 `e5afa2b99c829dafa346cb842332ac4903a30ef11c037b1afb9f79581efb2fc0` and one frozen C# --validate binary. Pin Python, NumPy and Shapely. Exclude checker time from solver time. Record n0, n, first extra-set timestamp where logged, WA, time to best, wall, peak memory, exit, timeout, checker disagreements and hashes. Report missing fields explicitly. Full-sheet penalty on invalid, timeout, crash or missing output. Preserve raw and penalized scores separately.
4. Require eight complete rows, clean exits, no timeout, both checkers accepting and agreeing on count, no unexplained loss of a validated checkpoint. List every win, tie and loss, totals, median, mean, p95 and maximum. Lower aggregate penalized WA by more than 0.01 is the quality signal. A tie with lower time is a runtime signal only. Equal scores allow reference parity. Regression retains B1 as control and triggers review, with no automatic reruns. A single noisy four-case result cannot earn production promotion.
5. Next implementation inventory, if approved, is limited to an isolated build and new ignored `runs/<stamp>_b-main-reference/` containing a harness if necessary, frozen manifest, commands, environment, hashes, binaries, eight output/log pairs, checker records and comparison. Use existing audit material, no tracked solver or benchmark edits. Stop after reporting.

### Subsequent choices, each requiring fresh approval

**Common gate.** Before any experiment name the limiting observation, single change, control, ceiling, data, cost and test oracle. Charge all setup, preprocessing, child overhead, validation, memory and cleanup. Reject invalid output, timeout, missing provenance, unexpected fallback, checker conflict or unverified completeness for promotion. For quality require lower penalized aggregate WA beyond the 0.01 mm² tolerance against the strongest matched control and at least one independently verified attributable set. Report counts diagnostically, time to first and each additional set, all individual losses, complementary wins and overhead. A timing-only win at tied WA is a separate efficiency finding. Require disjoint confirmation before generalization. A failed gate ends that slice. A new proposal must identify the measured cause, remedy, expected benefit, added cost and a new finite gate. No automatic widening or parameter sweeps.

| Priority and direction | Smallest discriminating evidence and stop rule |
|---|---|
| 1. Reuse integrated C++ | Establish reference above. If later evaluating 100 s, compare both controls at the same 100 s first. Estimate late opportunity within trajectories rather than claiming a 60 vs 100 difference is an algorithmic gain. Keep budget uplift only with validated late gains and time headroom. |
| 2. Diagnose a demonstrated near miss | Prefer existing C++ logs, `research/imp_logs.py`, `imp_time.py`, `imp_compare.py` and a set deficit. If there are no stalled near-feasible targets with remaining opportunity, stop. If weighted position evaluation dominates, prefer a single C++ sampling ablation before a backend transplant. A plausible candidate is diagonal refinement at unchanged evaluation cap. Require a move trace showing orthogonal stalls with available diagonal descent, then the common gate. No code authorized. |
| 3. Sparrow separation | Preserve the original E0-B proposal below. Prefer an equal-start investigation only if the baseline reveals a separation problem. A17 alone does not justify promotion. Stop for incompatible starts, dominant conversions or no attributable gain. |
| 4. Jagua / F / E2 | First establish that query + mutation time is at least half of the measured move cost. Only then propose the same immutable pose, move and update trace against both backends. Include build, allocation, update and validation time. Proposed minimum 20% net throughput improvement on representative traces with no unexplained reference misses and acceptable peak memory. Stop if the bottleneck is elsewhere. |
| 5. C2-H, contact and ejection | No new sweep. Require at least one reproducible lost set tied to blocker choice or a missed true contact. Isolate that one choice with fixed repair, starts and RNG streams. Require causal ancestry to a publication and the common gate. No C2-G continuation. |
| 6. Raster 4A, 4B, 4C | Only if line-search cost dominates. First compare dual runs vs bitsets vs vector on the same trace, including orientation rebuilds, arbitrary shifts, disjoint runs, removals, gaps, pockets and memory. Require zero occupancy/update errors, no unsafe acceptance, a preapproved memory ceiling and ≥20% net useful validated proposals/s gain. Then independently compare C3 against matched vector descent. C4 must beat both components after overhead. Each stage stops independently. |
| 7. GA, patterns, hybrid | Reopen GA only if fixed ordering predicts repeated high-value losses outside existing seeded variants. Patterns need a demonstrated spacing advantage after full proportional assembly. A hybrid needs complementary file wins and lower equal-budget WA than its best component. Stop if benefits disappear after charging selection and construction. |
| 8. Holdouts and final | Separate approval for any 30, disjoint 200 or final 1,000 + synthetic work. Require zero invalids/timeouts, measured ≤110 s engineering maximum, authoritative checker and packaging compatibility, offline execution and source and AI notices. Do not select by file identity or replay layouts in competition. |

The 50% bottleneck and 20% speed thresholds are proposed engineering filters for expensive new components. They are not competition requirements. [Research prototypes](../../research/results.md) such as `gls_proto.py::search_position/separate`, `cpp_bench/collide_bench.cpp::main`, `nfp_cost.py` and `imp_pairs.py::type_rows` provide diagnostic starting points. They are outside the active solver call graph. The C++ implementation is the reusable production reference for these mechanisms.

### Where E0-B still has value

The previously proposed **three-arm** design remains B1-R, C2-L-R and E0-S, fresh from input on 787, 401, 71 and 332 per the [four hashes](../../docs/benchmarks/phase3e-c2-g/ledger.csv), seed 1, 60 s, two workers and four jobs. Retain this separately from B-Main. Require complete execution and provenance, two independent checks, lower aggregate penalized WA against the controls, and at least one independently validated additional set attributable to Sparrow over its saved constructor. Report every loss and the set totals. No separate aggregate-set ranking rule. Do not execute this screen now.

This tests the entire C# plus Rust path. It cannot isolate Sparrow from Jagua, the initialization or the cost of crossing processes. A positive result would justify a mechanism study. A negative result with weaker starts could reject the combination while leaving separation unclassified.

**Alternative component question, also unapproved.** On at most four preselected stalled targets, freeze one validated C++ start and exactly the same complete overlapping n+1 arrangement for each arm. Compare one fixed-width C++ Searcher::separate attempt with one Sparrow Separator::separate attempt, two workers, seed 1 and the same proposed 10 s per arm including conversion. Freeze orientation eligibility, initialization, dimensions and target counts. Require matching initial external poses on round-trip within recorded precision and independent validation of the original incumbent. Exclude no failures silently. Stop if the current C++ clamp, orientation bank or proxy changes the starting problem materially. Both sides would need an approved test-only entry point because the current worker creates its own additional occurrences and normal C++ explores lengths. No such entry point was added.

Record setup, first feasible set, serialized acceptance, conversion and shutdown, peak memory, evaluations, and every file loss. Compare success and penalized WA, never raw loss scales. A win here belongs to the separator **plus its geometry backend**. Isolate Jagua only via a separately approved identical-query comparison. Without a reproducible extra set, lower WA and tolerable overhead, stop. No direct port based on paper results.

### Proposed handoff — send only after approval

> Authorize only the eight-solve C++ rebaseline in §8 on 48, 329, 71 and 332. Verify source, build, binary, checker and input hashes. Use the matched two-wave schedule and failure rules there. Preserve all baselines, report each difference and stop for review. Do not change solver source, run E0-B, expand the cohort, tune parameters or mutate Git.

**Status** — A0–A2 implementation and synthetic checks complete. The working tree remains uncommitted. The C++ comparison, next gate and v1.4 amendments are recommendations only. No quality benchmark or submission is authorized.
