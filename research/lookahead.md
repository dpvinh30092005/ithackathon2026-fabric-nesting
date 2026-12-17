# D3-L0 restricted two-placement construction

15 December 2026. L0-A and L0-B implemented and locally verified. L0-C completed once and failed its advancement gates. No new dependencies, production activation or official checker qualification.

The clean starting point was QTest1 at `8081cb6b6950b04d6d4ce9c06e4231d6f5fcc5f9`, construction tree `d25dcc12ed94df4aa51a1488a17022796979febc`. B-Main-60 and all earlier experiments remain frozen.

## Construction contract

[The research object](../solver/src/place/blf.cpp) compiles a second private Blf with D3_LOOKAHEAD. The guard excludes all four ordinary external BLF definitions. Only the treatment and fixture binaries include this object. Both control modes call the original place::blf. No public production header changed.

[construct](lookahead.hpp) starts empty, uses itemOrder and consumes the resulting vector by index. A transition is eligible when the next occurrence exists and differs in type. At most 16 eligible transitions enter choices, including ones with no alternative. There is one retained prefix and at most 32 trial successors. A successful two-pose comparison consumes both indices. A following transition starting on the replayed successor counts as skipped. No alternative means commit the ordinary choice and advance one occurrence.

1. Blf::scan captures the actual ordinary winner before commit, including ordinary strip pruning, criterion and tie behavior. Only the normal discovery pass updates the retained region state.
2. On an independent copy, scan each remaining policy kind once without any earlier kind's incumbent. At most three additional orientations are possible. Each scan starts at its existing pointer, advances through 120 mm strips to the 3L inner-fit limit and stops at the first directly verified sorted unique vertex of the first viable region. There is no later-region or second-vertex diversification. Keep only the greedy winner and the best distinct alternative by the existing criterion and lower-y tie rule. Deadline polling also applies to region preparation and vertex screening. Sorting, individual geometry calls and copying are not interruptible.
3. Identity uses kind and integer grid anchor. At a common anchor, merge only identical kinds or provable local ring symmetries under exact quarter turns with cyclic vertex equality. Circles have one kind. Never infer equivalence from boxes. A separate adjacent counter records redundant symmetric orientations displaced at most one 0.0001 mm grid step per axis by angle rounding and ceil. These are excluded from the alternative slot as a search restriction. They are not treated as identical for collision, validation or scoring. This can omit a useful very small shift.
4. Copy the same prefix for each trial. Parts, translated shapes, grid cells and stamps, pointers, nested regions with done counts, output and length have independent storage. Query buffers start empty. Kind pointers refer to the shared immutable Kinds. Problem and existing NFP cache are shared. No private extra kind or extra NFP map is accepted. NFP misses are charged even when the trial loses. The copy byte metric is a lower bound excluding grid internals, allocator overhead and container metadata.
5. Apply the current pose and run ordinary placement for one successor. Score the maximum of prefix extent and both original right extents. A finite improvement must exceed 1e-6 mm. Ties keep greedy. A plateau is a tie induced by the prefix masking a pair difference greater than this tolerance. Two finite outcomes form one comparable pair. Exhaustion of one restricted search loses to a finite outcome, with greedy failure recorded separately as a rescue. Two exhausted successors abandon the variant. Exhaustion is not an impossibility proof.
6. Discard both trials. Apply only the winner and recompute its successor ordinarily. Type, angle and centroid must match exactly. Disagreement is an internal error. Count decisions and accepted deviations only after successful replay. Cancellation returns no partial layout. The driver distinguishes successful, exhausted, cancelled and error states. Only completed certified variants contribute decision evidence.
7. assignSets regroups independently transformed occurrences. Native certification checks the original geometry and a 12-decimal layoutJson/parseLayout round trip at actual used length. For the sheet diagnostic retain the in-bounds occurrences, take the minimum complete multiplicity over types and the first required copies in sequence order, then regroup and certify on original dimensions. Shortest strip and highest sheet count are retained separately, with earlier variants winning exact ties.

## Verification record

The [fixture suite](../solver/tests/test_lookahead.cpp) ran under GCC 16.2.0, C++17, Release -O2. The [runner](lookahead_run.py) was tested on synthetic inputs during A/B. Counts overlap where A was rerun as part of B.

| Check | Discovered and executed | Passed | Failed | Skipped |
|---|---:|---:|---:|---:|
| Ordinary baseline, 19 groups | 51,925 | 51,925 | 0 | 0 |
| L0-A before L0-B, 4 groups | 537 | 537 | 0 | 0 |
| Final L0-A/B, 13 groups | 696 | 696 | 0 | 0 |
| Final ordinary suite, 19 groups | 51,925 | 51,925 | 0 | 0 |
| Focused pytest | 76 | 76 | 0 | 0 |
| Final fixture layouts, 10 files × 3 validators | 30 | 30 | 0 | 0 |
| Final synthetic runner checks | 24 | 24 | 0 | 0 |

The 369 Python/native differential cases included 272 agreements, 85 stricter native gap verdicts and 12 stricter native bounds verdicts. Zero unexpected disagreements. The native gap threshold remains 1.0001 mm. The written rule allows 1 mm with a 1e-6 mm tolerance. Native rigid and bounds tolerances remain 1e-9 mm.

| Fixture | Expected and observed |
|---|---|
| A1 | All 16 variants, four prefix indices, cold then warm replay. The discarded branch adds up to four parts and subsequent retained poses, set IDs, lengths and bytes match ordinary BLF. |
| A2–A4 | Square symmetry collapses, triangular poses remain distinct, the rotated rectangle retains the wider option. Unsupported off-policy extra kinds throw. Expiry and cancellation remain distinct from a disk too large for the strip. |
| B1 | On 80 × 95 with 60 × 40 then 50 × 40, greedy rotates the first piece and needs over 81 mm. L0 chooses the 60 mm width and stacks. Actual G 81.0062 mm, L 60.0001 mm. G fails original bounds and passes on an 82 mm temporary strip. L passes the sheet. |
| B2–B4 | Interrupt the second probe, precommit and replay, inject a trial exception, preserve a saved layout. At L=25, W=95 only the alternative survives the 75 mm strip. At W=75 neither survives. A 150 × 10 prefix masks the difference between two pairs and greedy wins the tie. |
| B5–B6 | 30 types and 40 pieces reach 16 decisions and 32 probes with overlapping transitions skipped. Mixed concavity, circles and non-axis policy angles retain exact type order and three complete sets. |
| B7–B9 | Two radius-5 disks at (5,5) and (16,5) touch sheet edges and have a 1 mm gap. The strict native margin rejects it. A 0.999998 mm gap fails even the written tolerance. 440 disks and a square with 256 ordered vertices pass serialization. |
| Runner | Synthetic G/P/L, wrong binary mode, forced watchdog, missing and late results, truncated ledger, preserved earlier candidate, zero denominator, crossing gains/losses, symmetric loss, attribution and diagnostic count. Each synthetic arm's strip and sheet passed three independent command checks, 18 verdicts. P and L hit the 256-variant ceiling. P variant 2 also reached 60.0001 mm. No portfolio superiority follows. |

### Commands and evidence

Local ignored evidence is under `runs/d3-l0-20261215`. The following historical commands were run from the repository root. The baseline objects and before.ii were built before the guarded source edit. Existing build/nest_tests.exe was preserved. The pinned static toolchain lacks the dynamic winpthread DLL assumed by the production post-build copy, so ordinary executables were linked directly from CMake-built objects and libraries. No production packaging recipe was changed or verified.

```powershell
$bin=(Resolve-Path runs/20261214-111009_b-main-reference/compiler/w64devkit/bin).Path
$env:Path="$bin;$env:Path"
$d='runs/d3-l0-20261215'
cmake -G Ninja -S . -B "$d/cmake" -DCMAKE_BUILD_TYPE=Release "-DCMAKE_CXX_COMPILER=$bin/g++.exe" "-DCMAKE_MAKE_PROGRAM=$bin/ninja.exe"
cmake --build "$d/cmake" -j 5 --target nestcore CMakeFiles/nest.dir/solver/src/main.cpp.obj CMakeFiles/nest_tests.dir/solver/tests/test_main.cpp.obj
g++ -std=c++17 -O2 -D_USE_MATH_DEFINES -Isolver/src -isystem solver/third_party/Clipper2/include -isystem solver/third_party/nlohmann_json -E -P solver/src/place/blf.cpp -o "$d/before.ii"
cmake --build "$d/cmake" -j 5 --target test_lookahead
& "$d/cmake/test_lookahead.exe"
cmake --build "$d/cmake" -j 5 --target test_lookahead lookahead_control lookahead_treatment
& "$d/cmake/test_lookahead.exe" "$d/synthetic2"
$obj="$d/cmake/CMakeFiles"
g++ -static "$obj/nest.dir/solver/src/main.cpp.obj" "$d/cmake/libnestcore.a" "$d/cmake/libclipper2.a" -o build/nest.exe
g++ -static "$obj/nest_tests.dir/solver/tests/test_main.cpp.obj" "$d/cmake/libnestcore.a" "$d/cmake/libclipper2.a" -o "$d/nest_tests.exe"
& "$d/nest_tests.exe"
python -B -m pytest -p no:cacheprovider -q -s tools/tests/test_checker.py tools/tests/test_cpp_validator.py
python -B research/lookahead_run.py --self-test "$d/cmake" "$d/runner2"
g++ -std=c++17 -O2 -D_USE_MATH_DEFINES -Isolver/src -isystem solver/third_party/Clipper2/include -isystem solver/third_party/nlohmann_json -E -P solver/src/place/blf.cpp -o "$d/after.ii"
Get-FileHash "$d/before.ii","$d/after.ii"
ninja -C "$d/cmake" -t commands nest
foreach ($exe in @("build/nest.exe","$d/nest_tests.exe","$d/cmake/lookahead_control.exe","$d/cmake/lookahead_treatment.exe","$d/cmake/test_lookahead.exe")) {
    nm -C --defined-only $exe | Select-String ' T place::(blf\(|l0::construct\(|l0::audit\()'
}
foreach ($inputFile in Get-ChildItem "$d/synthetic2/*.input.json") {
    $layout=$inputFile.FullName.Replace('.input.json','.layout.json')
    & build/nest.exe --validate $inputFile.FullName $layout
    dotnet experiments/csharp/src/bin/Release/net8.0/Nesting.dll --validate $inputFile.FullName $layout
    python -B tools/checker.py $inputFile.FullName $layout
}
```

Use fresh test output directories on any approved rerun. The local logs are baseline.log, a-verified.log, final-build.log, final-fixtures.log, final-native.log, ind.log, final-offline.log and self2.log. The runner retains individual reports and process accounting in runner2.

Ordinary preprocessing before and after gave SHA-256 `5adb4f1be585315f75c83d57eca3c6d276f26011cdd7b6426caf99f21cdd452f`. Removing the D3-only sections and retaining ordinary guard bodies also recovered the exact HEAD bytes. An initial extra blank line was removed before the final L0-A gate. Each of the five binaries contained exactly one externally defined ordinary BLF. Only test_lookahead and lookahead_treatment defined l0::construct and l0::audit. Ninja's nest commands contain no D3 macro or research object.

Local executable SHA-256 values are build-specific.

```text
0770ab88312b110c65b33e0dcb9deb26d6d004ac8aaae86814f303ee9a62ecba  lookahead_control.exe
68f7a52cde1c6777389a49926933c20cf1ea174f137c454c4ea94d1379b09135  lookahead_treatment.exe
05713e70c89e9f49e07183e33cdd83d00fea429d38baa0eb640fd4b82073cb4a  test_lookahead.exe
0df564afdef4a72dbc874220c93edc7415b6c17402730cddace61c9c31103fdd  nest.exe
```

## Frozen prospective L0-C protocol

The [manifest and accounting code](lookahead_run.py) pin the original input bytes, target quantities in JSON order and historical B1 next0. Dataset revision 74dc598ba24ae50e4b483cc6d452a932927db66c. Historical audit fd5ae2647698e876e6db535065989b3f5433c83e, sampling seed 20261210, manifest SHA-256 ad45082ed1e565dfb7f5cbcddefc87c8da218f933e10160a017a680df0b3b724. Targets are historical n0+1. Exclude 048, 329, 071 and 332 from the 30-case audit. Take the two largest areas above or equal to 5% excess and the two largest from 2% to below 5%. Then select the most repeated adjacent-area-rank cross-type B0 box overlaps covering at least half the smaller box, followed by highest B0 utilization among remaining cases. Break ties by ascending ID. No substitutions. Hash and quantity preflight reads bytes only.

| Case | Target | Pieces | Set area mm² | Historical excess mm | Reason |
|---|---:|---:|---:|---:|---|
| 000388 | 8 | 232 | 980624.851834 | 608.5 | Large area |
| 000679 | 9 | 297 | 851651.466064 | 442.7 | Large area |
| 000364 | 12 | 396 | 602642.112734 | 198.3 | Moderate excess |
| 000715 | 15 | 510 | 521611.128743 | 144.3 | Moderate excess |
| 000678 | 37 | 629 | 204765.896884 | 158.0 | Seven piece2/piece7 box overlaps |
| 000352 | 38 | 912 | 204975.946918 | 61.6 | Strong BLF control |

The runner requires an explicit L0-C execution switch. The recorded authorization covered exactly one wave. Maximum 18 serial cold processes, ascending IDs, rotating GPL, PLG, LGP. One worker, seed 1. G runs variant zero once. P and L take the identical variantConfig stream at fixed N with separate cold NFP caches. P can finish more variants. P is the comparator. An early 256-variant ceiling makes the screen inconclusive. This is a construction-only diagnostic.

Measure input loading, geometry, all variants and aborted work, snapshots, destruction, certification, export and cleanup from process start. Stop new work at 10 s. A final deadline cancellation can leave an earlier completed result eligible. No interrupted trial receives credit. Finish validation and layout export by 11.5 s, finish the process within 12 s. External wall time includes launch and exit. Internal time is sampled before the final telemetry write. The Windows supervisor kills and waits for the single child at 15 s. Blocking native calls can overshoot. Preserve commands, exit, peak working set, both times, hashes, per-variant timing, counts, initial quality and winning variants. Independent offline checks have separate timers and grant no search time. They use ceil(length) for integer strip dimensions and original dimensions for sheet checks. Recompute the serialized right extent within 1e-8 mm.

Missing, invalid, incomplete, late or failed arms receive zero sets and full area for accounting and block advancement. Use original shoelace areas and analytic circles. For E=max(0,length−L), take delta=E(P)−E(L). A positive or negative material result requires magnitude at least max(20 mm, 0.10 E(P)). An unmatched valid sheet crossing is a win even below threshold. A lost P crossing is a loss and vetoes advancement. A credited win needs a non-greedy decision in the winning L variant and a completed same-index P counterpart.

All gates must hold. Require changes on three or more inputs, two attributable material wins including one of 388/679/364/715, at most one material loss, no material loss on 352, at least 5% lower summed excess, strictly lower set-area-weighted mean excess and no aggregate sheet WA regression. Zero aggregate P excess leaves no improvement headroom and fails this screen. Twenty deviations is diagnostic only. No threshold changes, tuning or automatic expansion. Even a pass earns only review of a separate end-to-end proposal.

## D3-L0-C closeout

**D3-L0-C: NO-GO.** The tested standalone policy is **CLOSED**. L0-E failed its entry gate and is not authorized. The [active plan](../AI/decisions_log/12_15/Fabric_Nesting_Implementation_Plan_v1.5.md) and [research history](Fabric_Nesting_Research_History_v1.0.md#d3-l0-c) distinguish this verdict from reuse of the implementation.

### Evidence boundary

The protocol above was fixed before the single 15 December wave. The source identity is HEAD plus the four modified and five new paths in [preflight](../runs/20261215_d3-l0-c/preflight.json). All nine hashes matched before this documentation update. This file, the file index and the AI disclosure subsequently changed. Their old fingerprints remain in the original manifest. No experimental code changed.

The post-change ordinary regression used `runs/d3-l0-20261215/nest_tests.exe` (SHA-256 `625cd8e836f9155310ead4a0eed8ae84864961c161fac7c138aecf205014494f`). The static link used the CMake test object and rebuilt libraries. The archive, executable and [51,925-check log](../runs/d3-l0-20261215/final-native.log) follow in order at 09:12:50, 09:13:00 and 09:13:12 UTC. The older `build/nest_tests.exe` (SHA-256 `36e94b3e25abea225d475bb5072e80a16b7896324a9ddfa0a0e7e686b3c41a10`) was preserved. Ordinary target isolation and the manual links leave standard production packaging unverified.

The [freeze](../runs/20261215_d3-l0-c/screen/freeze.json) and [report](../runs/20261215_d3-l0-c/REPORT.md) record exact commands and environment. There were 18/18 launches, one per arm and case, without reruns or retrospective changes. The maximum external wall was 10.199 s. All 18 exited successfully. No output was missing, invalid or late. No watchdog, ceiling, restricted failure or internal error occurred. The runner's status 1 records the quality decision. P abandoned six terminal variants and L four. Earlier certified bytes survived. Offline native, Python and C# checks accepted 108/108 verdicts across 36 serialized outputs. The native in-process check uses actual strip length. The offline strip domain rounds up to whole mm. Sheet extraction always uses original dimensions.

### Fixed-target results

The three strip columns are best certified lengths in mm. Δ is P excess minus L excess in mm. T is the symmetric materiality threshold. Sets are separately maximized valid subsets on the sheet, ordered G/P/L. No arm fit its entire target on the sheet.

| Input | G | P | L | Δ | T | Sets | Verdict vs P |
|---|---:|---:|---:|---:|---:|---|---|
| 000388 | 6608.455654 | 6608.455654 | 6589.334154 | +19.121500 | 60.845565 | 0/0/0 | Below threshold |
| 000679 | 6442.725026 | 6362.005572 | 6442.725026 | −80.719454 | 36.200557 | 4/6/5 | Material loss |
| 000364 | 6198.294377 | 6198.294377 | 6198.294377 | 0 | 20 | 3/4/3 | Strip tie |
| 000715 | 6176.236657 | 6144.325262 | 6144.325262 | 0 | 20 | 2/5/5 | Strip tie |
| 000678 | 6169.473311 | 6158.014669 | 6158.014669 | 0 | 20 | 22/23/23 | Strip tie |
| 000352 | 6069.854852 | 6069.854852 | 6069.854852 | 0 | 20 | 29/31/31 | Strip tie |

| Arm | Completed | Σ excess mm | Set-area-weighted mean mm | Sheet sets | Penalized sheet WA mm² |
|---|---:|---:|---:|---:|---:|
| G | 6 | 1665.040 | 366.626 | 60 | 37,293,093.35 |
| P | 76 | 1540.950 | 340.563 | 69 | 32,807,597.13 |
| L | 70 | 1602.548 | 355.414 | 67 | 34,261,890.70 |

L increased total excess by 61.598 mm (4.00%) and sheet WA by 1,454,293.58 mm² (4.43%). An empty sheet subset on 000388 is valid and earns full waste. These diagnostics exclude GLS, variable target search and full-solver competition scoring.

### Gate reconciliation

[Accounting](../runs/20261215_d3-l0-c/screen/accounting.json) records ten named gates plus failure handling outside that map. Counting zero invalid or late arms separately gives the eleven prospective requirements. Hash stability passed as a provenance check. The 20-deviation diagnostic has no vote.

| Verdict | Requirements |
|---|---|
| PASS (6) | Changes on three inputs, at most one material loss, no material loss on 352, no lost P crossing, all six comparable, zero invalid or late arms |
| FAIL (5) | Zero of two attributable wins, zero of one designated-case win, missed 5% aggregate reduction, weighted excess increased, sheet WA increased |

### What the measurements support

- Completed variants accepted 16 changes in 793 comparable decisions on 388, 679 and 715. Of 397 ties, the prefix masked a pair difference in 232. Across all attempts there were 19 changes, including three in abandoned work. The plateaus restrict differentiation. Their independent effect on the verdict was not isolated.
- Among 66 jointly completed indices L was shorter seven times, equal 55 and longer four. At 000679 index 17 P achieved 6362.006 mm and L achieved 6616.386 mm after one deviation. L kept index 0 instead. Thus the material loss persists even with a shared index opportunity.
- L finished six fewer variants overall. On 364, P obtained four sets at index 3, which L cancelled. On 679 P obtained six at index 21, beyond L’s last completed index 17. These extra opportunities explain where the two sheet gains were found. Outcomes for unfinished L variants are unknown.
- Across attempted L variants, 2,456 copies took a measured 0.455698 s, about 0.75% of L wall time. The estimated lower bound of 386,708,376 cumulative payload bytes excludes grid and allocator overhead. Clipping took 12.945 s for P and 17.322 s for L. NFP builds rose from 10,640 to 11,306. These overlapping costs and one scheduling wave cannot isolate a dominant cause.

See [outcomes](../runs/20261215_d3-l0-c/outcomes.csv), [matched indices](../runs/20261215_d3-l0-c/matched_variants.csv), [counters](../runs/20261215_d3-l0-c/treatment.csv), [validation](../runs/20261215_d3-l0-c/validation.csv) and [124 verified checksums](../runs/20261215_d3-l0-c/SHA256SUMS.txt). Local run paths require the preserved evidence directories.

### Reuse decision

**PRESERVE REUSABLE COMPONENTS.** Alternative-pose enumeration, candidate identity and symmetry tests could support comparing flexible cross-type choices in D3-M. Independent speculative state, shared geometry and NFP cache, deterministic successor replay and cancellation or failure contracts could support branch isolation tests for D3-B. Any wider search would still need its own memory and replay evidence. Matched diversified controls, independent serialization checks and separate strip and sheet winners transfer to construction evaluations. No downstream dependency on the failed scoring policy is established. Broader lookahead, beam search and demand-aware construction remain untested by this narrow result. Any new hypothesis requires separate approval.
