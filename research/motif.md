# D3-M1-A · One complementary contact

17 December 2026 · **Level A PASS** on deterministic local fixtures. Independent review pending. The square and disk constructions both selected a distant token, changed its occupied position relative to the same-order control and completed all demand. No population, WA, GLS performance, runtime advantage or competition qualification follows from this result.

## Authority and change boundary

The Technical Lead approved the D3-M-P design with the Level A amendments. The local approval basis is `D3-M-P_Feasibility.md`, SHA-256 `61E7F63CBF6F2CA37FF5065FEC6CBC480644EED5078045FA120270C9F6340AA3`. [Plan v1.5](../AI/decisions_log/12_15/Fabric_Nesting_Implementation_Plan_v1.5.md), [History v1.0](Fabric_Nesting_Research_History_v1.0.md), [L0](lookahead.md), [coding](../AI/skill/General-Coding-Skill-v1.0.md) and [review](../AI/skill/General-Architecture-Reviewer-Skill-v1.0.md) govern the remaining scope. The competition brief controls geometry and acceptance. Local checkers are evidence only.

QTest1 at `a53b9ef1acd19418a3c68e83a105fc8a6bf0fd70`, HEAD place tree `7bbfd386d795da30749a2f24ad7defdf4401e0ff`. Tracked files and index clean at entry. Pre-existing untracked `.codegraph/.gitignore` left alone. No fetch or index change. The following is the full intended source and documentation delta relative to that commit. Generated binaries, raw layouts and local logs live in ignored `runs/d3-m1-a-20261217/` only.

| File | Delta and responsibility |
|---|---|
| [CMakeLists.txt](../CMakeLists.txt) | +13. Opt-in `motif_blf` object and `test_motif` executable, both EXCLUDE_FROM_ALL |
| [blf.cpp](../solver/src/place/blf.cpp) | +105/−2. Two conditional guards extended, private bridge, checked commit, mutual exclusion. Public header unchanged |
| [motif.hpp](motif.hpp) | New, 108 lines. Research types, loop sampler and diagnostics |
| [motif.cpp](motif.cpp) | New, 305 lines. Demand, identity, contact discovery and certification |
| [test_motif.cpp](../solver/tests/test_motif.cpp) | New, 495 lines. Synthetic inputs, assertions, telemetry and export |
| [filemap](../filemap.md), [AI use](../docs/AI_USAGE.md) | +6 and +1. Index and disclosure |
| This record | New. Review evidence and proposals only |

No file deletion or dependency. Ordinary BLF, NFP owner, portfolio, geometry, GLS, independent validators, C# references, Workbench, B-Main-60, E0-A, D1/D2 and L0 behavior and evidence retained. No runner, cohort evaluation, holdout, packaging change or production activation.

## What the prototype does

**Hypothesis.** A later type can occupy space behind the first item's right edge while leaving room for the ordinary second item. An order-only control distinguishes this from the effect of a long jump in the sequence.

1. `place::motif::construct → build → tokens` takes one immutable preprocessed Problem, its matching Kinds through the existing NfpCache, one fixed positive N and an ordinary BlfConfig. The construction starts empty with x0=0 and the ordinary 3L strip. No upper-bound search, solved input IDs or altered quantities. Use the same problem and matching kinds for the whole call. The cache is shared across calls only when explicitly reused.
2. For each type i require Dᵢ = Nqᵢ. Checked prefix sums reject nonpositive demand and signed index/product overflow before `itemOrder`. Container maximum sizes are checked before reserving the token order. Each occurrence gets (type, zero-based serial) in encounter order **after** the ordinary perturbation. The disjoint intervals of the prefix sums give an exact bitmap of tokens. Input guards cover 1–30 types, positive finite sheet dimensions below 10⁹ mm, original coordinates/radii within that magnitude, simple polygon rings of 3–256 vertices and prepared collision geometry. These are local defensive assumptions on parser-produced objects. They do not harden the upstream parser, guarantee allocation success or prove a target impossible.
3. Ordinary mode drives `Blf::place` for each token. For O/M the local Blf first places A and tentatively places R. R retains its ledger slot. Only its original pose is a witness. With no accepted candidate the same engine promotes that prefix and continues, keeping regions and cursors. With a selected B the bridge rotates exactly [1,index] by bringing that B to slot 1. The result is A,B,R followed by the unchanged residual subsequence. A and R can share a type. A witness never debits demand twice.
4. The preview engine owns all mutable parts, world shapes, grid, query buffers, kind cursors, done counts, regions and collision state. On selection it is destroyed. A fresh engine replays only A. Its token, exact registered angle and integer grid position must match. No placed item is erased from an incremental region. Preview statistics are separate. O calls ordinary placement for B. M calls `insertContact` once. Both then place R and the residual tokens ordinarily. A moved R is recorded separately. There is no retry.
5. The output length in items identifies the committed prefix outside each tentative placement. The rest of the sequence is remaining demand. Commit failure abandons all partial state. Before `assignSets`, require a unique in-range token permutation, exact type histogram, one matching placement per sequence element and matching placement count. Regroup by ordinary per-type x,y,index order with label 1+floor(k/qᵢ). A and B have independent transforms and labels, with no composite or downstream constraint.
6. `certify` uses a temporary validation-only copy of the problem with L equal to actual used strip length and all quantities and geometry unchanged. This copy and the two native checks are charged. Require a matching recomputed extent, exact set count, native in-memory validity, `layoutJson` at 12 decimals, `parseLayout`, native recheck of all quantities and geometry, unchanged per-index type/label and labels in [1,N]. Only a returned `Certified` owns eligible poses and bytes. Export fixtures additionally pass on the original sheet.

## Discovery, identity and insertion

`discover → shortlist → sample → screen → inspect` is identical in O and M. A single immutable selected record binds A,R,B tokens, kind IDs and integer coordinates, original partner index and checks. Only this call's checked record reaches the insertion path. There is no API to submit an unchecked seed.

- Rank types from unperturbed `itemOrder` for the active order rule. Consider only first occurrences at actual index ≥3 whose type differs from R and ranks at least two positions after A. Sort by descending original area and input index. For more than four eligible types take zero-based ranks floor(j(m−1)/3), j=0…3. Use the first four distinct active-policy kind IDs in policy order, one for circles.
- A has its ordinary kind. At most 16 ordered cache requests for discovery. Traverse at most the first eight stored NFP loops including retained holes. For h selected loops give each s=min(vertex count, floor(128/h)) visits. In successive rounds take vertex floor(j·count/s) from each active loop in stored order, no redistribution. Zero loops produce nothing. At most 128 visits per pair, 2,048 total. Omitted loop counts are separate from unsampled vertices within visited loops.
- Translate each offset by the A centroid at K=10⁴ units/mm. Limit checked grid components to ±2⁵⁰, check addition and exact grid/world round trips, reject nonfinite values. Deduplicate identical (x,y) only within one fixed token/kind pair at this anchor. Even provable rotational symmetries remain separate candidates. No displaced suppression or validity transfer. Unknown symmetries get no differentiation credit. Evidence here requires a centroid shift greater than one step on at least one axis.
- For the original oriented boxes X of A and Y of B, require the ordinary one-step inset, right(Y) ≤ right(X), and u=area(X∩Y)/area(Y) ≥0.25. No eligibility rounding. For each kind retain four by descending round(10⁶u), smaller grid-rounded joint height, then ascending grid x,y. Across verified candidates maximize original B area, then overlap bin, minimize height bin, actual token index, policy ordinal, x,y. There is no two-placement extent scorer.
- At most 64 full checks. `world` requires the active kind, type, registration and representable pose. `shape` obtains rounded ordered original vertices or an analytic center/radius via `io::outputVertices`. Verify rigid fit, original bounds and native minimum separation 1.0001 mm using polygon/polygon, circle/polygon or circle/circle distance. Independently translate the registered collision proxies exactly as BLF does and call `collide::collide`. Both A–B predicates and both witness predicates (A–R and R–B) must pass. A sampled NFP vertex alone confers no validity.
- `insertContact` checks the saved verdicts, exact replay, selected token and immutable pose mapping again before trusted `addFixed`. It appends, updates `noteLength`, statistics and single-commit counter. The checks belong to that exact pose. No extra NFP or geometry owner. The first blocked pose and counts are diagnostic only. M/O return the selected proposal and full token sequence, including when O chooses another world pose.
- Status separates complete, restricted exhaustion, cancellation, internal failure and certification failure. Discovery separately records skipped, searching, completed without contact or selected. Rejected candidates have their own counters. A cancelled search cannot fall back as though it finished. Only completed results provide evidence. Stages poll the deadline around placement, discovery and sampling, verification, prefix replay, insertion, residual work and serialization. Individual calls, allocation, clipping and teardown remain noninterruptible. Counters and times are local diagnostics. Cache deltas assume a single active fixture.

## Deterministic results

Initial A1 passed 808 assertions, then A2 passed 829 cumulative assertions. A3 first passed 920 including all four O/M pairs. The final fixture binary with export passed **3,184 assertions**, including 2,048 individual sampler index checks. Counts overlap. All results below refer to the final suite unless noted.

### Positive families

In2 area order on 300×220. Each set contains two CCW U outlines [(0,0),(100,0),(100,100),(80,100),(80,20),(20,20),(20,100),(0,100)], one 40×40 D and one 30×30 B or a radius-12 analytic B. The rotated case maps each input point to (100−x,100−y). The analytical square lower left (21.01,21.01) and disk center (33.01,33.01) in the local pocket are feasibility examples only. The actual generated positions below are world grid coordinates. The complete A/R and B proposals, original indices and entire residual sequences compared exactly between O and M. A and R have kind 0 and B kind 8. Both arms chose B token (2,0).

| Fixture | Index | A, R preview centers | Actual O center | Proposed and actual M center | Strip O / M, mm | Valid sets O / M |
|---|---:|---|---|---|---|---|
| Square | 3 | (500001,407694), (500001,1417754) | (150001,1160062) | (360061,360062) | 131.0061 / 100.0001 | 1 / 1 |
| Rotated | 3 | (500001,592309), (500001,1602369) | (150001,1160061) | (360061,639941) | 131.0061 / 100.0001 | 1 / 1 |
| Circle | 3 | Same as square | (120001,1130657) | (330656,330657) | 123.2414 / 100.0001 | 1 / 1 |
| Two sets | 6 | Same as square | (150001,1160062) | (360061,360062) | 232.0121 / 201.0061 | 2 / 2 |

All four proposals passed original and proxy witness tests. R was reproduced in 4/4 M and 0/4 O. O remained feasible at another R pose. All four B centers differ materially even under rotational symmetry. No sheet-count gain was observed or required.

### Regression matrix

| Fixture or risk | Required behavior and observation |
|---|---|
| Ordinary parity | Mixed concave polygon, rectangle and circle, three sets, 21 occurrences. All 16 `variantConfig(v,1)` cases with independent cold caches then warm repeats under a nonbinding deadline matched direct BLF in type, pose, set ID, length, cache construction count and bytes. 32/32 comparisons passed. |
| Ledger | Duplicate, missing, excess and out-of-range serial rejected. Zero target and overflowing product rejected. N=2 demands (4,2,2), residual (3,2,1), eight final tokens. Exchanging the two B poses before regrouping demonstrates different paired set labels in a separate valid layout. |
| Independence | Load each of the four M layouts into `opt::State`, move item 1 to (260,180), leave item 0 and saved bytes unchanged. No optimization or GLS run on these layouts. |
| No opportunity | Two types, three rectangular types, 65×20 B and oversized radius-31 disk with 56×56 D. O and M each preserved the original A,R prefix without reconstruction, byte-identical to ordinary BLF in all eight comparisons. A 5×8 sheet with two radius-9 disks exhausted construction without a result. |
| Protected R | Controlled partial prefix with U centroid (100,100) and D witness centered at local (41.01,41.01). B centered at local (36.01,36.01) passes the box and A geometry/proxy tests but collides with D. Both R predicates rejected it. Four of six generated contacts also failed on R. The first blocked pose was rechecked, never selected. A different upper contact at approximately (63.994,85.00003) cleared R. This is an isolated discovery test with a supplied witness, separate from ordinary A,R replay. |
| Identity and numerical guards | Wrong token, off-policy angle, unrepresentable point and non-grid pose rejected. Same-box noncongruent rings, exact square, almost-square and adjacent points retain distinct IDs. Hull4 and Mbr4 completed 17° inputs with registered non-axis poses. |
| Scale and topology | 256 ordered vertices with collinear runs at offset 100,000 passed. A slotted 60×60 cavity retained a hole with a 30 mm square and dropped the small hole with a 55 mm square. 30 types, 40 copies per set, N=11 completed 440 placements and used 4 of 28 eligible types, 16 distinct requests. |
| Caps | Separate sampler stress supplied 16 banks of nine 257-vertex loops. Exact round-robin offsets checked. Eight loops ×16 visits per bank, 2,048 overall, 16 omitted loops, 30,848 omitted vertices within selected loops. Circle discovery trimmed four candidates and verified four. The maximum 64 full checks follows from the nested limits. No claim that all 64 were needed. |
| Gap and boundaries | Analytic radius-5 disks. Native rejected gaps 0, 0.999998, 0.999999, 0.9999995, 1 and nominal 1.0001 mm (represented 1.0000999999999998). Accepted 1.0002. Sheet offsets 0 and −5×10⁻¹⁰ passed, −5×10⁻⁷ and −2×10⁻⁶ failed. Native tolerance unchanged. |
| Invalid cases | Infinity, NaN, overflowed JSON number, zero-area polygon, reflected, scaled and reordered vertices, bad labels and numeric-ID round-trip rejection all detected. |
| Interruptions | 14 stages from start to finish, both cancellation and injected exception at each, plus expired deadline. Zero partial eligible results, no interrupted discovery marked empty, earlier bytes immutable. Warm replay returned the same selection and bytes without a discovery miss. |
| Ordinary and L0 | Fresh native suite 19 groups, 51,925 passed. Deliberate negative repair tests emitted validator diagnostics. Existing L0 fixture suite 13 groups, 696 passed. No failures or skips. Existing native regression functions include their own train-data smoke checks. No real-data M1 calls or historical benchmarking. |
| Independent checks | 76 focused pytest tests passed. Of 369 native/Python comparisons, 272 agreed directly, 85 native-stricter gaps and 12 native-stricter bounds, zero unexpected differences. All 16 motif exports and ten L0 exports passed fresh native, Python and existing independent C# validation with equal n, 78/78 verdicts. Input and output SHA-256 per verdict in `verdicts.log`. |

**Development corrections.** A first fallback assertion expected numeric IDs to reparse. The native input reader accepts numbers but its layout reader requires strings. Retained the numeric case as a certification rejection and used string IDs on the same positive geometry. An extra test incorrectly predicted that the lower R obstruction also blocked every upper contact. Inspection showed the valid upper alternative above. The unchanged fixture now verifies the four blocked poses by count, rechecks a rejected example and requires the alternative to clear R. Neither correction changed the declared positive inputs, eligibility, scoring, caps, ordinary code, validators or gates.

### Measured local costs

Single observations from `final.log` in milliseconds, cold per arm. Total is the internal construction call including native certification, excluding input preprocessing, initial Kinds/cache construction, external export, process startup and independent checks. Discovery includes NFP computation and full geometry checks. Times overlap, and other regression activity can affect them. These are diagnostics only.

| Fixture | Requests / misses | Visits / full / rejected | O total / discovery | M total / discovery | M NFP / full geometry | M total cache entries |
|---|---|---|---|---|---|---:|
| Square | 2 / 2 | 33 / 6 / 0 | 1.5672 / 0.5469 | 1.4369 / 0.5827 | 0.1597 / 0.4066 | 8 |
| Rotated | 2 / 2 | 29 / 5 / 0 | 1.4958 / 0.4530 | 1.0621 / 0.3921 | 0.1124 / 0.2703 | 8 |
| Circle | 1 / 1 | 56 / 4 / 2 | 4.4515 / 1.0478 | 3.0343 / 1.0527 | 0.8497 / 0.1878 | 7 |
| Two sets | 2 / 2 | 33 / 6 / 0 | 2.3178 / 0.4969 | 3.0853 / 0.5936 | 0.1288 / 0.4518 | 22 |
| 440 items | 16 / 16 | 140 / 0 / 0 | Unmeasured | 199.8924 / 0.4023 | 0.3720 / 0 | 2,063 |

The request cap applies to discovery only. Ordinary residual BLF can generate many more NFPs. The stress case spent 98.8972 ms in clipping. Cached loops live until cache destruction. Sparse actual opportunity, AABB screening bias, unequal variant throughput, validation copy cost and transfer to GLS all remain open.

## Reproduction and provenance

Windows PowerShell environment at the repository root. Pinned w64devkit GCC 16.2.0, C++17 Release -O2, Ninja 1.13.2, CMake 4.5.1. Python 3.10.11, pytest 9.2.0, Shapely 2.1.2, NumPy 2.2.6, .NET SDK 10.0.401. The independent C# validator was the existing net8.0 binary. The standard production post-build dynamic winpthread copy remains unresolved. Ordinary executables were freshly linked from CMake-built objects into the evidence directory. No packaging change or use of old build executables. The fresh nest.exe happens to have the same SHA-256 as the previous build/nest.exe.

The following command blocks record the build and verification sequence. Use a fresh ignored evidence directory on any authorized rerun. Never overwrite a prior evidence folder. Before/after comparisons require the unedited baseline and the edited source respectively. Intervening A1/A2/A3 builds used the same `test_motif` target with no export argument. The final export run is authoritative. The pytest collection hook only redirects the native executable path used by the existing tests.

```powershell
$bin=(Resolve-Path runs/20261214-111009_b-main-reference/compiler/w64devkit/bin).Path
$env:Path="$bin;$env:Path"
$d='runs/d3-m1-a-20261217'
$obj="$d/cmake/CMakeFiles"
cmake -G Ninja -S . -B "$d/cmake" -DCMAKE_BUILD_TYPE=Release "-DCMAKE_CXX_COMPILER=$bin/g++.exe" "-DCMAKE_MAKE_PROGRAM=$bin/ninja.exe"
foreach ($mode in 'ordinary','l0') {
  $flags=if ($mode -eq 'l0') { @('-DD3_LOOKAHEAD','-Iresearch') } else { @() }
  g++ -std=c++17 -O2 -D_USE_MATH_DEFINES -Isolver/src -isystem solver/third_party/Clipper2/include -isystem solver/third_party/nlohmann_json @flags -E -P solver/src/place/blf.cpp -o "$d/$mode-before.ii"
}
ninja -C "$d/cmake" -t commands nest nest_tests test_lookahead lookahead_control lookahead_treatment | Set-Content "$d/before.txt"
cmake --build "$d/cmake" -j 5 --target nestcore CMakeFiles/nest.dir/solver/src/main.cpp.obj CMakeFiles/nest_tests.dir/solver/tests/test_main.cpp.obj test_lookahead
```

After edits, build the final targets, run regressions and save the fixture bytes.

```powershell
cmake --build "$d/cmake" -j 5 --target test_motif test_lookahead lookahead_control lookahead_treatment
if($LASTEXITCODE){throw 'build'}
foreach ($target in 'nest','nest_tests') {
    $source = if ($target -eq 'nest') { 'src/main' } else { 'tests/test_main' }
    g++ -static "$obj/$target.dir/solver/$source.cpp.obj" "$d/cmake/libnestcore.a" "$d/cmake/libclipper2.a" -o "$d/$target.exe"
    if ($LASTEXITCODE) {throw "link"}
}
& "$d/nest_tests.exe" | Tee-Object "$d/native.log" | Select-Object -Last 3
if($LASTEXITCODE){throw "native"}
& "$d/cmake/test_lookahead.exe" "$d/l0" | Tee-Object "$d/l0.log" | Select-Object -Last 2
if($LASTEXITCODE){throw "l0"}
@'
from pathlib import Path
import sys, pytest
class Fresh:
    def pytest_collection_modifyitems(self, items):
        for item in items:
            if item.module.__name__.endswith("test_cpp_validator"):
                item.module.NEST = Path(sys.argv[1]).resolve(strict=True)
                print(item.name, item.module.NEST)
raise SystemExit(pytest.main(["-p","no:cacheprovider","-q","-s","tools/tests/test_checker.py","tools/tests/test_cpp_validator.py"],plugins=[Fresh()]))
'@ | python -B - "$d/nest.exe" | Tee-Object "$d/python.log"
if($LASTEXITCODE){throw "pytest"}
& "$d/cmake/test_motif.exe" "$d/final" | Tee-Object "$d/final.log"
if($LASTEXITCODE){throw "motif"}
@'
from pathlib import Path
import subprocess, sys, json, hashlib
d = Path(sys.argv[1])
validators = [[str(d/'nest.exe'),'--validate'],
              ['python','-B','tools/checker.py'],
              ['dotnet','experiments/csharp/src/bin/Release/net8.0/Nesting.dll','--validate']]
for folder in ('final','l0'):
    files = sorted((d/folder).glob('*.input.json'))
    assert len(files) == (16 if folder=='final' else 10)
    for f in files:
        out = f.with_name(f.name.replace('.input.', '.layout.'))
        sha = lambda x: hashlib.sha256(x.read_bytes()).hexdigest()
        answers = []
        for v in validators:
            p = subprocess.run(v+[str(f),str(out)],text=True,capture_output=True)
            j = json.loads(p.stdout)
            print(folder, f.stem, sha(f), sha(out), v[0], p.returncode, j, flush=True)
            assert p.returncode==0 and j['valid']
            answers.append(j['n'])
        assert len(set(answers))==1
        if folder=='final':
            assert answers[0] == (11 if f.stem.startswith('stress') else 2 if f.stem.startswith('multi') else 1)
'@ | python -B - "$d" | Tee-Object "$d/verdicts.log" | Measure-Object -Line
if ($LASTEXITCODE) {throw "independent validation"}
```

Inspect isolation. The last, deliberately incompatible preprocessing command must fail with `Choose one research object`.

```powershell
foreach ($mode in 'ordinary','l0') {
  $flags=if ($mode -eq 'l0') { @('-DD3_LOOKAHEAD','-Iresearch') } else { @() }
  g++ -std=c++17 -O2 -D_USE_MATH_DEFINES -Isolver/src -isystem solver/third_party/Clipper2/include -isystem solver/third_party/nlohmann_json @flags -E -P solver/src/place/blf.cpp -o "$d/$mode-after.ii"
}
ninja -C "$d/cmake" -t commands nest nest_tests test_lookahead lookahead_control lookahead_treatment | Set-Content "$d/after.txt"
Get-FileHash "$d/*.ii","$d/*.txt" | Format-Table -AutoSize
foreach ($f in 'nest.exe','nest_tests.exe','cmake/test_lookahead.exe','cmake/lookahead_control.exe','cmake/lookahead_treatment.exe','cmake/test_motif.exe','cmake/libnestcore.a','cmake/CMakeFiles/motif_blf.dir/solver/src/place/blf.cpp.obj','cmake/CMakeFiles/lookahead_blf.dir/solver/src/place/blf.cpp.obj') {
    $defs = nm -C --defined-only "$d/$f"
    if($LASTEXITCODE){throw "nm"}
    $public = @($defs | Select-String ' T place::(blf|assignSets|usedLength|itemOrder)\(')
    $m = @($defs | Select-String 'place::motif::')
    $l = @($defs | Select-String ' T place::l0::(construct|audit)\(')
    "$f ordinary=$($public.Count) motif=$($m.Count) L0=$($l.Count)"
    $public | ForEach-Object { $_.Line } | Add-Content "$d/public.log"
}
ninja -C "$d/cmake" -t commands test_motif | Set-Content "$d/motif-commands.log"
ninja -C "$d/cmake" -t query all | Select-String 'motif'
$flags=@('-DD3_LOOKAHEAD','-DD3_MOTIF','-Iresearch')
g++ -std=c++17 -O2 -D_USE_MATH_DEFINES -Isolver/src -isystem solver/third_party/Clipper2/include -isystem solver/third_party/nlohmann_json @flags -E -P solver/src/place/blf.cpp -o "$d/conflict.ii"
```

Ordinary `-E -P` before and after SHA-256 `5ADB4F1BE585315F75C83D57ECA3C6D276F26011CDD7B6426CAF99F21CDD452F`. L0 before and after `A9C0491FD02CBC826CB70E7CB91DAE986201F098E42D77346C59D7F291B2713A`. Ninja commands for the five existing executable targets and dependencies before and after `3CC2118BE24E24A14F36514EF8FBAC6FEE5696FBC1E7256AEF19CF3BE0DEF8D1`. Baseline raw BLF `85F3FE8BB6705DA7692A2BA296002E8F0B63E8FA237B81901F895DABB4248E3C`, CMake `0EC76B4A2A203DDA71767CAA337EA0C725B974BA4CC6456C7406F8CEB0C98565`.

The all-target query had no motif match. Only the motif object uses D3_MOTIF. The two research BLF objects each contained zero ordinary definitions. Each of six executables and libnestcore.a contained one each of blf, assignSets, usedLength and itemOrder. No motif definitions in nest, nest_tests, nestcore, L0 object, L0 fixtures or either L0 driver. L0 audit/construct appeared only in its research object, test and treatment. Combined guards were rejected. L0 drivers were linked and inspected only.

### SHA-256 of final files

The base commit identifies unchanged sources and third-party trees. Hashes below cover the edited build inputs, disclosure, index, compiler, linked outputs, validators and evidence. This Markdown file is excluded from its own manifest. Relative paths are rooted at the repository. `Get-FileHash` uses SHA-256 by default.

```text
8F7EC03749AD6A8C68937EE1A64DD1D3DBBB54478F0930478BD964B6614C0742  CMakeLists.txt
BA1F71D66DF4D13105DEB05AF811215596CF49D6D552D6383E76F75ADDE82120  solver/src/place/blf.cpp
D492D62E4DC7CEE103FAC74E66D00895A38C0D85502843948DE984163D5F10D9  research/motif.hpp
49D6C7C4EFDBFF6A55EF9D8EB8DC984664B8221CA2200F6604FC4FBB41AE3619  research/motif.cpp
CFB03D48CB5192D79857CE13E79EA6C64427ACE4555A4785776431603906DC1C  solver/tests/test_motif.cpp
708D0B1DD451C31C9F5C9A335151F0F82E511E683E342F79CCA5EA7AD8714E6F  docs/AI_USAGE.md
90EFCD78B490A8F08342FDABD9DF86DBD377ACD6CEAABE0EE7926172842D1B27  filemap.md
09B828B12494866D784F8D5763D2D951C623AAB226B89221CA2DF2961CF1569D  C:\Github\ithackathon2026-fabric-nesting\runs\20261214-111009_b-main-reference\compiler\w64devkit\bin/g++.exe
0DF564AFDEF4A72DBC874220C93EDC7415B6C17402730CDDACE61C9C31103FDD  runs/d3-m1-a-20261217/nest.exe
625CD8E836F9155310EAD4A0EED8AE84864961C161FAC7C138AECF205014494F  runs/d3-m1-a-20261217/nest_tests.exe
B6FDA3AE0EC2F795DEC3AD44B855E3683294065078AF8A6DDD247C91E825995C  runs/d3-m1-a-20261217/cmake/libnestcore.a
87788E6F91AD587649B17B807149D6771DBD7021D55715FD02689155F1E9B956  runs/d3-m1-a-20261217/cmake/libclipper2.a
F170C3442B7D8D1638E765373A2E7FBCCAA0E0675E559A6EAB3B46186BBCEA15  runs/d3-m1-a-20261217/cmake/test_motif.exe
05713E70C89E9F49E07183E33CDD83D00FEA429D38BAA0EB640FD4B82073CB4A  runs/d3-m1-a-20261217/cmake/test_lookahead.exe
0770AB88312B110C65B33E0DCB9DEB26D6D004AC8AAAE86814F303EE9A62ECBA  runs/d3-m1-a-20261217/cmake/lookahead_control.exe
68F7A52CDE1C6777389A49926933C20CF1EA174F137C454C4EA94D1379B09135  runs/d3-m1-a-20261217/cmake/lookahead_treatment.exe
C9D9AEDD71DCB9FD6BFEDE33F76B2FEC9D913C198CDA2978E142329B4DCF7264  runs/d3-m1-a-20261217/cmake/CMakeFiles/motif_blf.dir/solver/src/place/blf.cpp.obj
0B2FE065C431463B479118377F062FCC552A945C53705E17ACF92B06654B5AD5  runs/d3-m1-a-20261217/cmake/CMakeFiles/lookahead_blf.dir/solver/src/place/blf.cpp.obj
24AFFCEC8D5DC00A8717E09EB7E0E17A97C2B47B80458E63544C67D2163043B9  experiments/csharp/src/bin/Release/net8.0/Nesting.dll
E5AFA2B99C829DAFA346CB842332AC4903A30EF11C037B1AFB9F79581EFB2FC0  tools/checker.py
B45340BDD1BF1ACEF8CA54DCCC83FFEE9E389B50F870A419917E0EFBF95843CB  runs/d3-m1-a-20261217/final.log
71D40219B9A7A37E72B34965EF8D6C4486FD9DF1D22165CBB0586545EFD61780  runs/d3-m1-a-20261217/native.log
0312D912136A3FBE384A45721F9A3EC7D16C49C68D35C99BC78750F03751124A  runs/d3-m1-a-20261217/l0.log
589712D303A89025D6649790D2045197768181E54F4399443535BD61F03567C4  runs/d3-m1-a-20261217/python.log
97AAA11AD41AEDE84685B6D02BC154B397732DE5BDAEFD70C3B1B62C6D50F3DB  runs/d3-m1-a-20261217/verdicts.log
E37C7493688451A0FAE746D195A4FC4DB4E4040EFBA1A357CF0ECED2954F2FD2  runs/d3-m1-a-20261217/motif-commands.log
```

## Review proposals only

**History entry D3-M-P · 17 December 2026 · planning completed.** Compared flexible cross-type placement, compatibility sequencing and demand-aware allocation against R-PAIR/TILE, I-PAIR/BLOCK/HOLE/START and D3-P/L0. Identified the residual sequence gap and proposed a single verified contact with an order-only control. Feasibility evidence only. No measured optimization result. The Lead subsequently authorized amended Level A only. Preserve the external report fingerprint above.

**History entry D3-M1-A · 17 December 2026 · capability PASS, independent review pending.** At the recorded QTest1 base, implemented exact residual demand, bounded contact selection and checked independent insertion. Same-order controls differed materially on both declared families, with complete serialized quantities and protected witnesses. Sixteen motif exports passed three validators. Ordinary/L0 parity held. Preserve the sequence bridge, certificate boundary, sampler, checks and tests independently of any later performance finding. No competitive result, production promotion or allocation evidence.

**Plan v1.5 proposed amendment.** Mark planning complete and M1-A implemented with local capability verification. Keep M1-B deferred for independent review, explicit Lead approval and a separate protocol freeze. Preserve D3-L0-C NO-GO, rejected L0-E, deferred D3-B, B-Main-60 and open S1/S2. No change to publication, pruning or qualification. No changes were made to the plan or catalog.

### Level B remains unexecuted

Retain G ordinary greedy diagnostic, P diversified ordinary BLF primary, U bounded arbitrary nonlocal jump, O compatibility order with ordinary B, M identical order with the checked pose. Proposed development IDs 000048, 000250, 000401, 000787, 000914 and 000972 only. Preserve the D3-M-P §§11–13 fixed targets, equal whole-process budgets, certification, separate shortest strip and best valid sheet count, integrity, opportunity, attribution and termination criteria subject to review. No driver exists here.

Keep zero invalid/late arms and exact demand. Preserve the proposed ≥3 differentiated cases, ≥2 R reproductions, ≥2 attributable material wins over P including a high-value case, ≥5% lower aggregate excess, lower weighted excess, no aggregate WA regression, loss/crossing vetoes and incremental gain over O and U. Record all variant counts, common/extra indices, per-input opportunity losses, discovery, cache, clipping, replay, completion, certification, serialization and cleanup costs. Per the Lead amendment the proposed 85% total throughput ratio is **diagnostic**, with no automatic veto. Any conditional guard requires explicit prior justification. No other gate is relaxed.

M2 remains deferred. Multiple poses using the same anchor show no allocation bottleneck. Require evidence from distinct useful anchors competing for demand or blocking later high-value opportunities and a bounded ablation isolating repeated placement from allocation. A future stage needs its own approval. No extra anchors, motifs, cap increases or L0 scorer follows.

**Suggested Git subject** — `experiment(nesting): verify isolated D3-M1-A complementary construction`

**Suggested description** — Add a guarded residual-demand bridge and one checked cross-type contact with a same-order control. Record synthetic capability, independent byte validation and unchanged ordinary/L0 behavior. Leave Level B and integration deferred.

## D3-M1-B0

17 December 2026 · **Infrastructure verified on synthetic inputs. B1 has not run.** The preceding Level A record, including its then-proposed amendments and original hashes, is preserved verbatim. See the dated [planning](Fabric_Nesting_Research_History_v1.0.md#d3-m-p) and [capability](Fabric_Nesting_Research_History_v1.0.md#d3-m1-a) entries and [plan amendment](../AI/decisions_log/12_15/Fabric_Nesting_Implementation_Plan_v1.5.md#dated-status-amendment--17-december-2026).

### Preflight and authority

QTest1 and the local origin/QTest1 ref both point to `a53b9ef1acd19418a3c68e83a105fc8a6bf0fd70`. Committed construction tree `7bbfd386d795da30749a2f24ad7defdf4401e0ff`. No fetch. Index unchanged and clean. At entry four tracked edits, four new A files and unrelated untracked `.codegraph/.gitignore`. Preserve all of them. No Git mutation, holdout access, dataset expansion or real-cohort construction.

Original report SHA-256 `abd29f6847f04ace92bff0ac549d3d655f37a07b399094ef9b7ebc5078697807` before this append. All 26 recorded hashes in its Level A manifest matched the files, including the original GCC, test executable and validators. Rechecked input/output hashes for every entry of the 78-verdict log. Recomputed the original square, rotated, circle and two-set O/M right extents from the eight JSON layouts. They exactly match the [positive table](#positive-families), including the A,B,A,D order and eight-token residual case. Inspected the ledger, checked insertion, exact replay, separate original/proxy witness predicates, actual R reproduction, blocked-contact and no-contact tests, cancellation and owned bytes. No contrary evidence. This was a targeted audit, with no repeat of Level A development.

**Separate unresolved ID issue.** The supplied official 2 December DOCX (SHA-256 `b0e64e4a649cec2a66ef7ba09a742405beb210a18669635be782c6da443271a2`) describes `id` and `piece_id` as “tên loại mảnh” (piece type name). Examples use strings. Only `set_id` is explicitly identified as an integer in those field descriptions. Numeric piece identifiers are neither explicitly authorized nor expressly forbidden by the inspected wording. Input preprocessing and serialization accept a numeric ID that the native layout reader rejects. Seek an authoritative ruling before qualification. All six selected inputs have string IDs. No parser or validator correction.

### Implementation boundary and call paths

- Added [motif_driver.cpp](motif_driver.cpp) and [motif_run.py](motif_run.py). Extended CMake with one opt-in EXCLUDE_FROM_ALL executable. Updated this record, the file index, AI disclosure, the history and the active plan's dated status only. The plan amendment records the architectural decision to retain the verified bridge for an independently controlled comparison.
- Only `D3_MOTIF_BENCH` exposes the original shortlist, sequence interception and observation hooks in [motif.hpp](motif.hpp) and [motif.cpp](motif.cpp). No B0 change to BLF, tests, Level A ranking, geometry, policy, eligibility or caps. The driver compiles the existing `D3_MOTIF` bridge, links ordinary nestcore once and scopes a thread-local trace to a single call. The driver-only deadline distinguishes construction from serialized certification. Ordinary and Level A binaries have no benchmark hooks.
- `main → run → variantConfig(i,1) → motif::construct → build → tokens` for every arm. G is ordinary variant zero once, diagnostic only. P uses ordinary placement for the exact diversified stream. Both use the parity-verified ordinary sequence path so validation and token costs are comparable. U uses that path after its one jump. O and M use the exact accepted constructor. O discards the transform. M calls the existing checked insertion. All construct one explicit N in the same 3L × W domain with no bound pruning, `searchN`, optimizer, retries or fixture-specific solver logic.
- U calls the same `shortlist` through `bench::pool`. An eligible type maps to its first (serial zero) actual token at index ≥3, skipping at least one unperturbed type rank and differing from A and R. The shortlist contains ordinary sequence indices in descending type area then input-index order with the same four-rank sampling. Choose zero-based slot `SplitMix64(1+i) mod size`. The first mix adds `0x9e3779b97f4a7c15`, with unsigned 64-bit arithmetic. Rotate just that token to slot one. Empty pool preserves order. No contact NFP request or geometry ranking in U. Ordinary BLF still uses its cache.
- `protocol → verify → wave → run_arm` reuses L0's input description, hashing, exclusive writes, single-process Windows supervision, peak working set, independent byte checks and toolchain metadata. The native validator path is redirected in the runner process to B0's fresh binary. The driver performs the same extraction rule as L0 locally because L0's helpers are translation-unit private. It uses existing geometry, grouping, serialization and validation routines. No L0 executable runs as a benchmark.
- Preserve the complete original and modified orders as exact integer vectors, token code `32×serial+type` (at most 30 types). Pose arrays store type, serial, kind and integer x,y. Each checked candidate carries filter, anchor original, anchor proxy, witness original and witness proxy flags in that order. Rejection reasons can overlap. Request tuples store fixed kind, moving kind, actual miss flag and loop count. The sampler visits at most the first eight loops. Vertex omission counts apply to visited loops. Skipped loops are counted independently.
- For common completed indices compare the variant configuration and original order, then the U/O/M eligible indices, shortlist and ordered kinds. The O/M SHA-256 additionally binds the witness and anchor poses, proposed contact, token, modified order, checks, discovery outcome, sampling counts and ordered requests. Exclude cache hit flags, costs, realized poses and R reproduction from equality because placement histories can differ. A divergence invalidates comparison. An unpaired index may contribute to portfolio quality only. Never count an interrupted discovery as a fallback.

### Frozen prospective manifest

The local machine-readable [protocol.json](../runs/d3-m1-b0-20261217/protocol.json) is the execution lock. SHA-256 `ac774eacc88e41a8dd81bb094e473e4d66a51ef129048e878eed1a32a4bf0f1a`. It matches the synthetic validation snapshot byte for byte. This file and binaries live under ignored `runs/` and are not recreated by cloning. The lock covers 61 file hashes plus compiler identity, Ninja graph and commands, dependency versions, runtime configuration, source revision and inputs. Documentation is outside the executable lock. Any change in pinned material requires new review.

Source selection comes from `runs/audit-fd5ae264.zip`, audit `fd5ae2647698e876e6db535065989b3f5433c83e`, archive `manifest.csv` SHA-256 `ad45082ed1e565dfb7f5cbcddefc87c8da218f933e10160a017a680df0b3b724`, dataset `74dc598ba24ae50e4b483cc6d452a932927db66c`. Exact N is archived `runs/20261210-212648_B1/results.csv` solver_n0+1. Historical next0 is the rounded strip length in mm. H is the original D3-M-P descriptive count in `runs/20261210-212519_B0/out/` of rank ≥3 placements with ≥25% box overlap by the first serialized largest type and no right-edge extension. Preserve the original H observations and archive-output hashes. Neither proxy enters the solver. All six inputs are 6000 × 1500 mm, all polygonal. Decimal areas below use original coordinates, shoelace and q. Accounting uses their binary64 conversion.

| ID | Launch order | n₀ → N | Pieces | Set area mm² | Historic next0 | H |
|---|---|---:|---:|---:|---:|---:|
| 000048 | GPUOM | 7 → 8 | 152 | 881568.7244005 | 6224.3 | 4 |
| 000250 | PUOMG | 34 → 35 | 945 | 214245.0988725 | 6063.2 | 15 |
| 000401 | UOMGP | 14 → 15 | 600 | 536554.6795075 | 6424.4 | 7 |
| 000787 | OMGPU | 16 → 17 | 408 | 436128.6619500 | 6277.4 | 0 |
| 000914 | MGPUO | 9 → 10 | 290 | 768231.8340885 | 6501.3 | 2 |
| 000972 | GPUOM | 8 → 9 | 342 | 771117.1291725 | 6016.5 | 6 |

| ID | q in input order | D=Nq in input order |
|---|---|---|
| 000048 | 4,1,1,1,4,4,4 | 32,8,8,8,32,32,32 |
| 000250 | 1,3,2,2,1,2,1,2,1,3,2,1,2,1,3 | 35,105,70,70,35,70,35,70,35,105,70,35,70,35,105 |
| 000401 | 2,4,4,3,2,2,4,2,4,4,1,3,3,2 | 30,60,60,45,30,30,60,30,60,60,15,45,45,30 |
| 000787 | 2,2,3,3,2,2,4,4,1,1 | 34,34,51,51,34,34,68,68,17,17 |
| 000914 | 1,2,1,4,2,3,1,2,1,3,1,2,2,1,1,2 | 10,20,10,40,20,30,10,20,10,30,10,20,20,10,10,20 |
| 000972 | 2,2,2,2,4,1,3,1,2,2,3,2,2,4,3,3 | 18,18,18,18,36,9,27,9,18,18,27,18,18,36,27,27 |

```text
566229c85b68c36492e5fd16efbf53267b27ea95151de1f0c6a9906ca45b1f4d  set_000048.json
22a8d443e3c22a49d764e934a614f804c5d41e72b4bf49f1bbd2df101d49499c  set_000250.json
d1aee6a6bbbb4af1e2c4adf86bd0e97fe44986325a208b885baf74fd8cdbc3ca  set_000401.json
429aad768e502550af36288e26d63cbe5d7cc107c969e3db3bde0b6a00bdd243  set_000787.json
c04b6e0b6b3bb5ef2e7393cd8208a6dab112dbd3f3e1e8e0e3f1dcea657e44dc  set_000914.json
ec4e3d91badccc8223cf00e3e1dee659bd142eedf2e67e6078935ccae978602f  set_000972.json
```

AMD Ryzen 7 7735HS with Radeon Graphics, 16 logical processors, Windows-10-10.0.26300-SP0. GCC 16.2.0 Release C++17 -O2, CMake 4.5.1, Ninja 1.13.2. Compiler SHA-256 `09b828b12494866d784f8d5763d2d951c623aab226b89221ca2df2961cf1569d`. Standard production packaging remains unresolved. The native validator was linked from fresh CMake objects without changing the DLL-copy recipe.

```text
246798c56640502540c1a62318f2ecabb0af19757979475ab854730f38e33ecc  CMakeLists.txt
34386f37569467b504a65f3d64cf41eac5b277d0a31be0ac56b371f58a02a8c6  research/motif_driver.cpp
e8eb2a2cdbb3fad0e9ee972ee507956b92c198e102f1c134c53f51e7a7a23e20  research/motif.cpp
446da65820465de1a243b21c14e5e38d552395c9e7e69b3c7327c83f52d94d2e  research/motif.hpp
ebb7a6f38ea45712d8c179f3c9711219a53736906b3489f42b590758f67866ca  research/motif_run.py
b200bb9092c206ac3698ca20a0cd37225b9f4e26d34ded3787952fc215081b14  research/lookahead_run.py
cfb03d48cb5192d79857ce13e79ea6c64427ace4555a4785776431603906dc1c  solver/tests/test_motif.cpp
e5afa2b99c829dafa346cb842332ac4903a30ef11c037b1afb9f79581efb2fc0  tools/checker.py
ba1f71d66df4d13105deb05af811215596cf49d6d552d6383e76f75adde82120  solver/src/place/blf.cpp
bb7b570ec5effc68b92417e1430d6006135bf728aabd2bc20c8ad65d20800a6c  runs/d3-m1-b0-20261217/cmake/motif_driver.exe
0df564afdef4a72dbc874220c93edc7415b6c17402730cddace61c9c31103fdd  runs/d3-m1-b0-20261217/nest.exe
24affcec8d5dc00a8717e09eb7e0e17a97c2b47b80458e63544c67d2163043b9  experiments/csharp/src/bin/Release/net8.0/Nesting.dll
```

### B1 protocol and ownership

**Prospective only.** Exactly one cold launch per scheduled cell, 30 maximum. One concurrent child and one construction worker, seed 1, ascending IDs and cyclic rotation of GPUOM as shown. A process owns its Problem, immutable Kinds, one fresh NfpCache and separate mutable BLF instances. P/U/O/M iterate i=0…255 until cutoff. No reallocation, discretionary repeats, alternate seeds or substitutions. Early saturation of any diversified stream blocks an affirmative verdict.

- Start the native monotonic timer at main entry. Charge setup, search, failed work, telemetry and all checks. Stop construction at 10 s. An already completed construction can finish certification and export by 11.5 s. Bound native reporting by 11.5 s and the external whole process including startup and cleanup by 12 s. L0 supervision kills and reaps at 15 s. Noninterruptible geometry and I/O can overrun. No post-hoc time adjustment.
- For each completion check the token permutation and demand, original geometry and serialized round trip at actual length. Compute sheet n as the minimum over types of floor(in-sheet occurrences/q). Keep the first nq occurrences of each type in sequence order, assign complete labels, validate and reparse on the original sheet. An empty valid sheet has full waste. Retain independent owned strings for the shortest strip and most sheet sets. Exact ties keep the first variant. Read back writes. Length and count can come from different indices.
- Save the driver ledger, variant configuration and identity, failed work, discovery and replay interval, certification, cache work, clipping, wall, CPU, cumulative process peak at variant end, first/best times and winners. The replay timer spans reconstruction through the actual R, including B placement. Discovery timers include geometry and cache work. They overlap and must not be summed as exclusive costs. Native CPU uses kernel plus user time through reporting. External supervision measures wall, exit, timeout and peak. A killed process can lack native counters. Mark unavailable values missing. Unfinished variants cannot contribute wins, sheet estimates or mechanism evidence.
- After exit use native, Python and C# on the saved bytes. The temporary strip uses integer ceil(length) × W with explicit serialized right-extent comparison within 10⁻⁸ mm. Validate sheet bytes on original dimensions. For crossings additionally check the shortest strip on the original sheet. Record verdicts, hashes, elapsed checker time and exits separately. No search during validation.
- A terminal cancelled variant may leave earlier certified winners intact. Distinguish restricted exhaustion, cancellation, certification errors, invalid bytes, missing output, launch/process failure, lateness and watchdog termination. Failed arms receive zero sets, full LW and no invented strip length. Record the schedule before the first launch. On a failed arm or comparison error stop with remaining rows unlaunched. A completed accounting ledger alone signifies no promotion. No resume or rerun. A source or manifest mismatch stops execution or blocks the verdict.

### Frozen decision rules

For each case i and arm X use Eᵢˣ=max(0,shortest certified length−L), Sˣ=ΣEᵢˣ, Wˣ=ΣAᵢEᵢˣ/ΣAᵢ, Qˣ=Σ(LᵢWsheetᵢ−nᵢˣAᵢ). Aᵢ is one original set area. Use the independent sheet winner for n. For treatment Y against X use Δ=Eᵢˣ−Eᵢʸ and T=max(20 mm,0.10Eᵢˣ). A material win requires Δ≥T or a unique full crossing, a loss Δ≤−T or a lost crossing. All calculations use unrounded values.

| Requirement | M evaluation |
|---|---|
| Integrity | All 30 cells comparable and valid, zero late or missing arms, correct demand, matching configurations and no early ceiling. Zero P aggregate excess is inconclusive. G has no win credit. |
| Mechanism | On ≥3 inputs a matched M/O completion moves B ≥2 positions across a distinct type and changes its centroid by more than one grid step on at least one axis. No symmetry-only credit. On ≥2 such inputs M also reproduces R exactly. |
| Attribution | For a crossing gain use the first full-sheet winner even when another strip is shorter. Otherwise use the shortest-strip winner. Its index must have completed P and O counterparts, matching O/M discovery and sequence, differentiated B, and M shorter than **both** by >10⁻⁶ mm or uniquely crossing against both. No cherry-picking a substitute index. |
| Primary | ≥2 attributable material wins over the entire P portfolio with ≥1 on 048, 914 or 972. Sᴹ ≤0.95Sᴾ, Wᴹ < Wᴾ, Qᴹ ≤ Qᴾ. At most one material loss to P and none on 250 or 972. |
| Secondary | ≥1 attributable material win against the entire O portfolio. Strictly lower S and W than O and U, no worse Q than either, ≤1 material loss to each. No lost crossing to P, O or U. |
| Opportunity | Show completed counts, common, foregone and additional indices and full timing costs. Flag ratios below 85% of P overall or 50% per case for diagnosis only. No automatic throughput veto. |

Evaluate O independently by substituting O for M and U for O in the primary, secondary and attribution tests. Require nonlocal order changes on ≥3 inputs and the applicable winners to change order against both same-index P and U. Require ≥1 attributable material win over the full U portfolio. No pose or R reproduction requirement for O. An O-only pass supports review of sequencing. Equivalent cheaper ordering without a credible unique benefit closes explicit enforcement as a production candidate.

A pass earns review only. Preserve any failed standalone gate. A subsequent foundation review still needs reliable evidence, changed contacts on ≥3 cases, ≥2 cases with R retained and a ≥20 mm same-index gain over O or a unique crossing, and discovery plus replay ≤10% of M process wall. These are necessary signs only. Require a measured limitation, a mechanism that addresses it and a bounded ablation against the strongest constituent. M2 requires distinct useful anchor opportunities competing for demand or a demonstrably blocked later valuable fit. Same-anchor alternatives cannot establish scarcity. No new selector, extra anchor, M2, D3-B, L0 scorer, GLS, S1 or S2 work is approved.

### Synthetic verification and isolation

Final observed evidence in [self-test.log](../runs/d3-m1-b0-20261217/self-test.log), [five-arm rows](../runs/d3-m1-b0-20261217/verified/rows.json), [cancelled variant](../runs/d3-m1-b0-20261217/verified/cancel.json) and [split winners](../runs/d3-m1-b0-20261217/verified/split.json). These are synthetic tests with a cap of ten diversified variants, unrelated to any development input. No estimated competitive timings.

| Check | Observed |
|---|---|
| Five-arm dispatch | Pocket fixture with two smaller alternatives and L=90. G completed 1 and each other arm 10. All overlength, zero complete sheet sets. All 41 completions matched their applicable fixed-order controls. U picked indices 5,4,3,4,5,5,3,4,4,3. O/M matched on all ten selection fingerprints. Variant 2 changed B and retained R. |
| Independent winners | Synthetic 100×95 with rectangles 60×40 and 50×40. P retained index 2 at 60.0001 mm and index 0 at 81.0062 mm for the first valid complete sheet. Different bytes verified. |
| Terminal cancellation | M index 1 interrupted before residual completion. Index 0 retained the identical certified strip and sheet bytes. No credit to the cancelled attempt. |
| External verdicts | Five overlength arms ×6, cancellation ×6, split winner ×9 = 45 successful native/Python/C# verdicts. Deliberately missing and corrupted outputs rejected separately. |
| Faults and accounting | Rejected ledger corruption, wrong winner, bad demand, late claims, hash and source drift, changed target, missing or invalid arms and divergence. Watchdog killed and reaped a sleeping synthetic process. Fabricated accounting tests covered threshold boundaries, zero excess, saturation, lost crossings, unmatched crossing index, one-step differences, greedy-only wins, O-only success and passage with a 25% throughput ratio. |
| Isolation | Same preprocessing hashes before/after B0 for ordinary BLF, L0, Level A bridge and Level A selector. Existing native, L0 and A Ninja commands byte-identical. Symbol inspection found four ordinary entry definitions per inspected executable and benchmark hooks only in motif_driver. No motif target in default all. No real-cohort solver calls. |

Reproduction from the repository root with the existing compiler. The evidence directory was fresh before the first build. Do not replace it or regenerate the approved file in place. The pre-edit build captured the before-state. The verification command uses a new synthetic destination. The runner creates the frozen file exclusively.

```powershell
$bin=(Resolve-Path runs/20261214-111009_b-main-reference/compiler/w64devkit/bin).Path
$env:Path="$bin;$env:Path"
$d='runs/d3-m1-b0-20261217'
$obj="$d/cmake/CMakeFiles"
cmake -G Ninja -S . -B "$d/cmake" -DCMAKE_BUILD_TYPE=Release "-DCMAKE_CXX_COMPILER=$bin/g++.exe" "-DCMAKE_MAKE_PROGRAM=$bin/ninja.exe"
cmake --build "$d/cmake" -j 5 --target nestcore CMakeFiles/nest.dir/solver/src/main.cpp.obj
cmake --build "$d/cmake" -j 4 --target motif_driver test_motif test_lookahead lookahead_control lookahead_treatment
if($LASTEXITCODE){throw 'build'}
g++ -static "$obj/nest.dir/solver/src/main.cpp.obj" "$d/cmake/libnestcore.a" "$d/cmake/libclipper2.a" -o "$d/nest.exe"
python -B -u research/motif_run.py --self-test "$d/verified" | Tee-Object "$d/self-test.log"
python -B research/motif_run.py --freeze
```

### Prospective B1 command

**Do not run until independent review and explicit Technical Lead approval of this exact SHA-256.** The digest is an integrity check, not proof of authorization. The runner verifies the freeze before entering the launch path and again before final accounting. The exclusive output directory is `runs/d3-m1-b1`. A changed HEAD, rebuilt executable, different host description or regenerated build graph can invalidate this lock even with unchanged policy.

```powershell
python -B research/motif_run.py --execute-b1 --approved-sha256 ac774eacc88e41a8dd81bb094e473e4d66a51ef129048e878eed1a32a4bf0f1a
```

**Suggested Git subject** — `experiment(nesting): prepare frozen D3-M1 five-arm construction screen`

**Suggested description** — Preserve the Level A residual bridge and single-contact policy. Add isolated benchmark telemetry, matched controls, independent validation and synthetic accounting tests. Record D3-M-P and M1-A history. Leave B1 execution pending review.

<a id="d3-m1-b1"></a>
## D3-M1-B1 closeout · 18 December 2026

**Close M and O as standalone configurations. Preserve U for complementary research.** This dated entry closes the prospective B0 screen above. Its original gates, the Level A capability findings and the negative [L0 result](lookahead.md) stand. The Lead accepted winner-only retention before execution. The [preflight](../runs/d3-m1-b1/review/preflight.json) interruption consumed zero launches and is a resolved evidence-retention discrepancy. One subsequent wave used all 30 launches. This closeout used only saved artifacts and source inspection.

### Evidence reconciliation

At review, QTest1, HEAD and local origin/QTest1 agreed at `a53b9ef1acd19418a3c68e83a105fc8a6bf0fd70`. Committed placement tree `7bbfd386d795da30749a2f24ad7defdf4401e0ff`. Index clean. The working tree already included the A/B0 changes, documentation edits and untracked CodeGraph ignore file. HEAD alone does not identify the executed research code. The byte lock below includes the working sources. No remote freshness claim.

| Preserved local record | SHA-256 |
|---|---|
| [B0 freeze](../runs/d3-m1-b0-20261217/protocol.json) and [review copy](../runs/d3-m1-b1/review/protocol.json) | `ac774eacc88e41a8dd81bb094e473e4d66a51ef129048e878eed1a32a4bf0f1a` |
| [Preflight original](../runs/d3-m1-b1-preflight-20261218/preflight.json) and review copy | `1fae59a3b7dbed34c58b81b6a53e4a7518cd24f4753cd32be508044913e87443` |
| [Frozen closeout](../runs/d3-m1-b1/review/B1-closeout.md) | `b4b8ccc41ded4c78e1939a3588cae5366b2deda1bd9cd7c5d2ae3f11b7060d87` |
| [201-file manifest](../runs/d3-m1-b1/SHA256SUMS) | `3120c706fedc2b7a69933dcd423bcba6b7488293bc7621cfcf793a73f35d41d5` |
| [Evidence ZIP](../runs/d3-m1-b1-evidence.zip) | `0167bac58d66e4aa2c42ac6573f135d3db8aa475596389d9f673fe8463bcd7f9` |

Verified 61/61 pinned paths and six development input hashes. Directory and ZIP contain the same 201 files plus SHA256SUMS, with every digest matching. The ignored local evidence remains separate from the repository documents. Reconciled the [accounting](../runs/d3-m1-b1/accounting.json) and raw reports with [arms](../runs/d3-m1-b1/review/arms.csv), [matched indices](../runs/d3-m1-b1/review/same-index.csv), [mechanisms](../runs/d3-m1-b1/review/mechanisms.csv), [pair classifications](../runs/d3-m1-b1/review/pairs.json) and [gates](../runs/d3-m1-b1/review/gates.json). Checks included completed occurrence permutations, fingerprints, draws, earliest winner indices, strip extents, sheet limits, per-set quantities, WA and comparison thresholds.

**Validation scope.** 258 completed constructions passed the driver's native strip and extracted-sheet certification, including round trips. Sixty winner files represent 36 distinct case/arm/index triples. The remaining 222 completed variants have native certification and telemetry only. Their coordinates were neither retained nor reconstructed. The [183 recorded verdicts](../runs/d3-m1-b1/review/verdicts.csv) all passed and match the retained bytes and set counts. Native, Python and C# each checked 30 strips on ceil(actual right extent) × W and 30 sheets on L × W. Each additionally checked [000972-U's strip](../runs/d3-m1-b1/000972-U/strip.json) on the original 6,000 × 1,500 sheet after the 5,891 × 1,500 check. Its [sheet file](../runs/d3-m1-b1/000972-U/sheet.json) has identical bytes. These are 61 verdicts per checker, with one extra domain check per checker. No new validator run or official verdict.

### Frozen results

Fixed N, 3L strip, seed 1, one cold process at a time, one worker, no GLS. G runs index 0 only. Other arms get the same stream and 10 s search, 11.5 s export limit, 12 s wall and 15 s supervisor. All 30 arms valid. 15 terminal cancellations, zero binding variant ceilings or lost arms. Maximum process wall 10.335 s. For case c, let e = max(0, shortest certified length − L), A = original area per set and n = most valid extracted sets. S = Σe, Wₐ = Σ(Ae)/ΣA, Q = Σ(LW − nA). Q is penalized WA in mm². Empty sheets incur LW. Set totals alone ignore area differences.

| Arm | Complete / cancelled | S mm | Wₐ mm | Sets | Q mm² |
|---|---:|---:|---:|---:|---:|
| G greedy | 6 / 0 | 1,719.306641 | 310.673973 | 47 | 31,809,532.803 |
| P ordinary | 67 / 3 | 1,719.306641 | 310.673973 | 49 | 30,736,423.444 |
| U jump | 61 / 4 | 1,220.799915 | 196.965822 | 53 | 27,791,861.949 |
| O compatibility order | 62 / 4 | 1,720.796746 | 310.762460 | 48 | 31,272,978.123 |
| M checked contact | 62 / 4 | 1,721.052646 | 310.777656 | 49 | 30,736,423.444 |

Each cell shows shortest strip mm / independently validated best sheet sets. The indices in parentheses are strip, sheet. G, P, O and M use (0,0) except where marked. U indices are explicit. Δe is P minus U. S/E/L compares U length to P at shared indices with 10⁻⁶ mm tolerance.

| Case × target | G | P | U | O | M | Δe mm | S/E/L |
|---|---|---|---|---|---|---:|---|
| 000048 × 8 | 6224.344 / 7 | 6224.344 / 7 | 6099.754 / 7 (0,0) | 6224.344 / 7 | 6224.344 / 7 | +124.591 | 7/9/7 |
| 000250 × 35 | 6063.160 / 20 | 6063.160 / 20 | 6102.195 / 20 (0,1) | 6064.650 / 20 | 6064.906 / 20 | −39.035 | 2/1/2 |
| 000401 × 15 | 6424.441 / 0 | 6424.441 / 2 (0,5) | 6436.988 / 4 (8,5) | 6424.441 / 1 (0,2) | 6424.441 / 2 (0,5) | −12.547 | 4/1/4 |
| 000787 × 17 | 6277.363 / 11 | 6277.363 / 11 | 6242.955 / 10 (0,1) | 6277.363 / 11 | 6277.363 / 11 | +34.408 | 5/0/4 |
| 000914 × 10 | 6713.542 / 1 | 6713.542 / 1 | 6338.908 / 3 (1,1) | 6713.542 / 1 | 6713.542 / 1 | +374.633 | 5/0/0 |
| 000972 × 9 | 6016.457 / 8 | 6016.457 / 8 | 5890.027 / 9 (1,1) | 6016.457 / 8 | 6016.457 / 8 | +16.457 | 4/0/2 |

### Decisions under the original rules

[Evaluation code](motif_run.py#L295) uses a full-target crossing or a change of at least max(20 mm, 0.10 × control excess). Crossing credit uses the sheet winner. Other credit uses the strip winner. A credited gain also needs the changed mechanism and same-index superiority over the specified controls. G supplies no credit.

* **M standalone NO-GO.** S increased 1.746004 mm (+0.102%) against P, Q tied. Zero attributed material wins against P, O or U. M and O each found a contact on 62/62 completions. Across 59 common indices the selection fingerprints and orders agree, the partner positions differ beyond the grid test and M reproduces the witness. M is shorter/equal/longer on 6/50/3. Of five M savings ≥20 mm over O, four recover P exactly and one still trails P by 66.0183 mm. Discovery plus replay consumed about 2.95% of M process wall including abandoned work. The local placement change is real. The resulting global quality is insufficient.
* **O standalone NO-GO.** S increased 1.490104 mm (+0.087%) and Q increased 536,554.680 mm² (+1.746%) against P. Zero attributed material wins against P or U. The lost set is on 000401. Removing forced insertion provides no competitive case for compatibility ranking by itself.
* Both completed the cohort without saturation, with positive P excess and differentiation. M passed witness reproduction. O has no witness requirement. Both failed primary, incremental, aggregate, secondary, weighted, WA, regression and crossing gates. In particular both lost materially to U on 048, 787, 914 and 972 including the crossing. On 000250 alone O and M beat U materially by 37.545 and 37.289 mm respectively. Neither receives attribution because P0 is shorter than both at their winning index 0. Neither reached the 5% S reduction against P. Completion ratios of 62/67 are diagnostic. Retain the capability tests, close these policies and defer M2 pending distinct useful anchor evidence and a separately justified ablation. D3-B remains deferred.
* **U exploratory only.** Predeclared attribution control with no promotion gate. Against P, S fell 498.506726 mm (28.995%), Wₐ fell 36.600%, extracted sets rose by four and Q fell 2,944,561.494 mm² (9.580%). Four material wins, one neutral and one material loss. U completed fewer variants than P. Of 57 shared indices, 27 shortened, 11 tied and 19 lengthened. P alone completed ten indices and U alone four. All four favorable strip winners are shared with P. The signal cannot be explained by extra throughput alone.

### What the retained coordinates explain

The following inside-sheet counts use original polygon vertices at x ≤ 6,000 mm on **retained strips only**. For each type t, floor(inside count / quantity per set) limits complete sets. The separate sheet files establish the credited counts.

* **000250** has 945 occurrences. P0 fits 62 copies of piece1 at three per set, limiting it to 20. U0 moves type 3 from position 350 to 1. Its strip grows 39.035 mm and only 37 copies of piece10 at two per set fit, limiting it to 18. U1 reaches 20 on a longer 6111.894 mm strip. This is a material strip loss with tied sheet WA.
* **000787** illustrates the opposite risk. P0 fits 47 copies of piece7 at four per set and 16 of piece8 at one per set. After U0 moves type 9 from 136 to 1, 60 piece7 but only two piece8 fit. The shorter strip gives just two sets. U1 supplies ten on 6349.291 mm versus P1's eleven on 6306.132 mm. Best-sheet WA worsens by 436,128.662 mm² even with four U-only completions.
* **000972** has the sole crossing. With identical initial length order and first type 7 in variant 1, U draws type 9 serial 0 from position 243 in shortlist [27,180,243,324] and moves it to position 1. P1, O1 and M1 each record 6201.411053 mm / four sets. O1 and M1 chose type 2. U1 records 5890.026853 mm / nine, a 311.3842 mm same-index saving. The three control portfolios retain 6016.4567 mm / eight at variant 0, so U saves 126.430 mm of raw length but only 16.457 mm of excess. P0 fits 24 of the 27 required piece10. U1 fits all 27. The losing index-1 controls are native telemetry only.
* **000048** gains length alone. **000401** gains two sets despite a neutral strip change. **000914** contributes roughly 75.2% of the net excess saving and gains two sets. These observations show sensitivity to early order and which types spill beyond L. They do not establish a geometric cause for every displaced piece, predict the effect on variable N or prove that GLS will retain the gains. Opposing per-case outcomes motivate a mixed trial with explicit opportunity cost. Combining independently obtained winners would spend two budgets.

<a id="d3-u-p"></a>
## D3-U-P · Nonlocal ordering in the BLF portfolio · 18 December 2026

**Feasibility verdict — technically plausible, conditional on review.** Prefer one fixed split of the existing 16 slots. Expose one ordinary and one U start to the two actual GLS workers. Test whether a changed order produces an additional **published and independently validated final set** under the same clock. No implementation, treatment measurement, allocation search or promotion is authorized. The [active plan](../AI/decisions_log/12_15/Fabric_Nesting_Implementation_Plan_v1.5.md) and [history](Fabric_Nesting_Research_History_v1.0.md#d3-m1-b1) govern subsequent decisions.

### Tested operation and boundaries

1. [Driver lines 194–216](motif_driver.cpp#L194) iterate zero-based variant v, call `variantConfig(v,1)`, bind a per-attempt thread-local Trace and call `motif::construct` with `Mode::ordinary` for U. There is no U value in [Mode](motif.hpp#L15). [build](../solver/src/place/blf.cpp#L613) requests [tokens](motif.cpp#L40). Under `D3_MOTIF_BENCH`, [bench::initial](motif_driver.cpp#L91) copies the original sequence then changes it only for U. [bench::pool](motif.cpp#L324) delegates to [shortlist](motif.cpp#L207).
2. [itemOrder](../solver/src/place/blf.cpp#L724) stable-sorts input type indices by descending original area or MBR length, expands each to N times its quantity and, for nonzero configuration seed, makes one forward pass of 0.15-probability adjacent swaps between unlike types. Attach serials 0,1,… per type **after** this pass. Identity is (type, serial), independent of assigned output set. B1 encodes it as 32 × serial + type. Check the complete demand permutation.
3. Work on a copy of the configuration with seed cleared **only to rank** distinct types by first appearance in `itemOrder(problem,1,copy)`. Keep zero-based positions i ≥ 3 of serial-zero occurrences whose type differs from the actual second type and whose rank is at least rank(actual first type) + 2. This also excludes the anchor. Sort eligible positions by decreasing original type area then increasing input type index, including for length-ordered variants. For m ≤ 4 use all. Otherwise take ranks floor(j(m−1)/3) for j = 0,1,2,3. This is a list of positions, one per eligible type. Orientation lists in telemetry do not weight the draw.
4. [draw](motif_driver.cpp#L47) uses unsigned 64-bit arithmetic. Start x = 1 + v + 0x9e3779b97f4a7c15. Replace x by (x xor (x >> 30)) × 0xbf58476d1ce4e5b9, then (x xor (x >> 27)) × 0x94d049bb133111eb, wrapping each step. Use (x xor (x >> 31)) modulo shortlist size as its index. No rejection sampling, RNG stream, case salt, worker ID, target salt or configuration seed. [Runner lines 124–178](motif_run.py#L124) independently specify draw, sequence and fingerprint checks.
5. For selected original position i, the new sequence is [s₀, sᵢ, s₁, …, sᵢ₋₁, sᵢ₊₁, …]. Exactly one stable rotation of [1,i+1) moves the chosen occurrence left by i−1. The original second occurrence becomes third. All other relative orders and counts survive. Fewer than two tokens bypass selection. An empty pool gives ordinary order. Cancellation, malformed demand or failed construction retain their failure status without a second free attempt.
6. [Residual placement and certification](../solver/src/place/blf.cpp#L617) use ordinary Blf::place for every occurrence. U skips O/M preview, compatibility NFP requests, discovery, witness ranking, replay and fixed insertion. Ordinary BLF still needs its collision geometry, angle policy and NFP cache. Set assignment and full-strip/subset checks follow. In B1 all 61 completed U variants changed order, with shifts 17–569 positions and zero selector NFP requests. The saved eligible lists also reconcile to the unperturbed area and length ranks.

**Differentiation.** [variantConfig](../solver/src/place/portfolio.cpp#L62) has area/length, In4/In2/Hull4/Mbr4 and right-criterion alternatives. Slots 0–6 are unperturbed. Slot 7 and 8–15 use nonzero mix64 seeds derived from global seed × 0x100000001B3 + v + 1 (zero mapped to one). Later B1 indices also perturb. A forward adjacent pass can move an occurrence left by at most one position from the base sequence. U can lift a much later first occurrence into slot 1 after that pass. No enabled ordinary policy performs this operation. Equivalent output is still possible through fallback, repeated geometry, another ordering or convergence. Eleven matched length ties already warn against treating every change as a gain.

### Reuse and alternatives

| Capability | Keep for | U requirement |
|---|---|---|
| Occurrence identities, demand and stable rotation | Reproducible construction and parity checks | Yes. Use the existing ordinary type vector and a transient per-type occurrence count. Retain identity through the move for audit. |
| Residual ledger and cancellation | Partial-prefix fixtures and future conditional insertions | Preserve the invariant that each occurrence is consumed once. Normal full BLF already consumes the entire sequence. No prefix engine needed. |
| Checked insertion, original/proxy contacts, ranked candidates and witness fixtures | M1 regression evidence and a future, separately evidenced dependency | No. Keep isolated. A working insertion primitive cannot justify promoting M or reviving O. |
| Native certification, independent readers, matched ledgers and fingerprints | Correctness, comparable costs and attribution | Yes, adapted to actual variable targets, lineage and final serialized publications. Keep fixed-target extraction outside the solver. |

| Rank | Strategy | Competitive case | Complexity and reuse | Regression exposure and cost |
|---|---|---|---|---|
| 1 | U2 fixed mix | Preserves ordinary opportunities and tests an accessible U start | Small phase-one order hook and passive provenance. Reuses BLF, reduction and GLS | Medium. Every U slot displaces P, can change cache misses, targets and phase-two time. Fixed worker and time limits. |
| 2 | U1 replace all | Largest exposure to the exploratory improvement | Simplest ordering change, same construction machinery | High. Removes ordinary protection on 250 and 787. Fewer B1 completions, uncertain search paths and no guaranteed GLS gain. Reject as initial design. |
| 3 | U3 adaptive | Potential only if a fixed schedule demonstrably wastes scarce slots | Highest. Requires trustworthy online feedback, scheduling and new attribution | High variance and selection bias, with observation and switching cost. Defer until repeated traces show a specific missed opportunity that fixed allocation cannot cover. |

### Smallest meaningful comparison

B1 has already isolated the order change at fixed N. A second strip contest cannot test which N is reached, which worker receives a strip or whether GLS erases a gain. Propose deterministic component parity and synthetic integration fixtures as an entry gate, then **one two-arm full pipeline development screen**. No standalone U arm, retrospective union, learned selector or new scheduler. The Lead must accept this entry gate explicitly. The exploratory U result cannot substitute for an approved component pass.

**Control C** is the strongest unchanged ordinary 16-variant policy in the separately accepted matched reference, using the [B-Main-60 configuration](../runs/20261214-111009_b-main-reference/REPORT.md). Preserve the actual B-Main-60 binary and its prior results as historical evidence. Give a corrected reference, instrumented control and treatment distinct identities, e.g. `Ref-S1S2-60`, `C16-60` and `Mix16-60`, with independent source, build, executable and configuration digests. C and Mix use the same instrumented research binary with only the immutable order mask different. Reconcile C to the corrected ordinary reference on deterministic fixtures before freezing. Stop if the strongest approved comparator or its effective settings change.

**Mix** keeps ordinary slots 0,2,4,6,9,11,13,15 and applies U at 1,3,5,7,8,10,12,14. The design gives one ordinary and one U slot to each base row v mod 8, alternates the first eight starting with the ordinary baseline and reverses that assignment for the perturbed half. It preserves all 16 original configuration indices and seeds. It is a balanced design choice, with no ratio fitted to B1. In both arms worker-facing slot v, configuration index v and draw index v coincide. For every N attempted by a U slot, rebuild the actual ordinary vector for N and apply the same single draw rule with that v to the new pool. Do not copy a fixed-target position. Count empty-pool fallbacks as consumed U opportunities. Never backfill a cancelled slot. A nominal eight/eight split does not imply equal completions or equal CPU.

### Actual execution path and ownership

* [main.cpp 259–320](../solver/src/main.cpp#L259) owns elapsed time, initial output, input parsing, Kinds and one shared NfpCache per process. [runPortfolio](../solver/src/place/portfolio.cpp#L80) allocates ascending slots through the atomic queue. It owns the immutable slot mask, original cfg, worker assignment observations and error reporting. Leave deadline checks, exception handling and reduction by greatest n, then shortest feasible length, then first slot intact.
* [searchN](../solver/src/place/portfolio.cpp#L26) and [limits](../solver/src/place/portfolio.hpp#L16) own target changes. Today top = min(ubGap, 10⁶), empty below 1. Start at clamp(round(0.79 top),1,top). Each 3L attempt uses the actual length to move up or down by the bounded floor(NL/length) estimate with neighbour fallback and stop conditions. The cap is five total attempts once feasible, twelve while none is feasible. Save successful strips by N including overlength starts. A cut can leave useful earlier strips. A completed overlength strip supplies no extracted score in this path. Recheck these consumers against the accepted S2 reference before freeze.
* Pass a slot-local context explicitly through a private search helper to the [ordinary BLF loop](../solver/src/place/blf.cpp#L742). Order once per target, apply the optional rotation, then use the same placement, statistics, deadline and assignSets path. Keep public signatures and default behavior. No worker-global selector, M1 Trace binding, new BLF copy, retimed phase or change to fixed/append calls.
* [main.cpp 344–364](../solver/src/main.cpp#L344) publishes the feasible phase-one winner. Current phase-one validation can drop violating sets. A repair or divergence from the expected winner invalidates this comparison. Phase two requires the published count to agree with the portfolio and room under the bound. [improve](../solver/src/opt/explore.cpp#L204) initializes from that incumbent and policy. [Worker start selection](../solver/src/opt/explore.cpp#L278) with [defaults](../solver/src/opt/state.hpp) uses k mod 16 at n₀+1, startSort = 0, appendStart = 0 and restartStall = 0. Workers 0 and 1 therefore try strips 0 and 1 only. A shortest next0 from another slot is a diagnostic. It is invisible to this start rule unless its influence comes through the incumbent. Missing starts and later targets append an ordinary set to the locked incumbent snapshot.
* [explore, adoption and publication](../solver/src/opt/explore.cpp#L338) retain the same worker/N/attempt seeds, sharing tolerance 0.001, shrink, separation, disruption, abort and retry rules. Follow actual shared-state adoption, including replacement by an ordinary origin. Only successful [publishStrict](../solver/src/main.cpp#L179) for exactly N advances solvedN. Record ancestry with the corresponding accepted snapshot. A worker number, a short strip or the presence of U elsewhere in the process is insufficient attribution.

### Proposed implementation inventory and regression impact

Future review scope only. Paths below are relative to the repository root. The corrected reference is a separate prerequisite with its own review and inventory. Reconcile line numbers and identities after any correction. Keep the original freeze and historical sources available byte-for-byte in their original evidence context.

| Proposed file | Sole responsibility | Required regression evidence |
|---|---|---|
| `CMakeLists.txt` | Add opt-in, excluded research solver and test targets. Compile a private core from the same source list with an isolated definition, avoiding duplicate symbols and mixed class layouts. | Production targets, default graph behavior, release flags and L0/M1 isolation unchanged. Compare link maps and dependencies. |
| `research/u_order.hpp` (new) | Pure slot mask, first-occurrence bookkeeping, bounded pool, draw and stable rotation on existing order. Reuse itemOrder, no dependency on benchmark callbacks. | Differential against all 61 saved U sequences, original P vectors, equal keys, perturbed ranks, repeated demand, short/empty sequences, pools 0–5 and larger, fallback, multiple N, large counts and cancellation. |
| `research/u_trace.hpp` (new) | Private immutable run options, explicit per-slot context, bounded worker-local records and synchronized origin IDs. Declare private ordered BLF entry here. | Both masks use identical observation paths. Check concurrent ownership, trace overflow, stale epoch, adoption and publication provenance. |
| `solver/src/main.cpp` | Research-only mode selection, bind trace, record phase boundaries, publication outcomes and final reconciliation. | Same timing origin, defaults, output and watchdog. No change to writers, repair rules or bound. |
| `solver/src/place/portfolio.cpp` | Carry v and context from queue through private search helper, observe each N, retain existing public wrappers. | Ordinary target sequence, cap, tie, partial strip retention, no-fit, expiry, skipped slots and exceptions. |
| `solver/src/place/blf.cpp` | One shared ordinary placement body, optional phase-one transformation after ordering under research guard. | No-op output parity, cold/warm caches, set conservation, identical fixed prefix, append and restart behavior. No contact insertion. |
| `solver/src/opt/explore.cpp` | Observe actual start, incumbent version, share/adopt, retry, successful publication and origin transitions. | Two-worker first starts with/without strips, append, preemption, rejected publication, races, higher targets and zero phase two. No scheduling or search change. |
| `solver/tests/test_u_order.cpp` (new) | Deterministic sequence, BLF differential and pipeline fixtures. | All 16 slots, stable ordinal, ordinary vs disabled hook, circles, mixed and polygon inputs, exact fits, high multiplicity, deadlines and no stale state. |
| `research/u_run.py` (new) | Freeze, supervise, hash, validate, audit lineage and compute paired totals outside the solver. | Synthetic invalid, empty, missing, late, partial, stale and duplicate evidence, mismatched hashes, contradictory validators, penalty, repeat and stop decisions. |

For a future approved change, update `filemap.md`, `docs/AI_USAGE.md` and this record. No planned changes to public `blf.hpp` or `portfolio.hpp`, `state.hpp`, GLS objective or moves, geometry, NFP engine, problem bounds, validators, historical M1/L0 sources or runners. Do not link the benchmark-only selector with its thread-local observer into the solver. The few pure ordering operations need a private implementation checked against the frozen oracle. Preserve the single constructor. Require normal build and tests, prior research fixtures, native/Python differential and C# serialized agreement, existing numerical boundary and publication-failure suites, and zero unexplained regressions before a freeze request. No additional solver, package or language.

### Correctness and authorization boundary

**S1 and S2 remain open.** An isolated sequence test on synthetic data and already recorded orders can be interpreted without either correction. A decision-grade integrated comparison needs both under the current plan.

* S1 concerns loss of a good incumbent on failed replacement and metadata reporting success independently of durable bytes. A fresh output directory protects prior experiments but cannot recover an overwritten in-process best. Require separately accepted failure-safe publication on both paths with fault tests and consistency between callback, metadata and saved bytes.
* S2 concerns hard pruning. A shared uncertified bound can censor the very extra target under study and change the starting N, early stop and phase-two eligibility. Common code alone cannot establish that both searches had a valid opportunity. Require an accepted safe bound or approved relaxation under a separate reference identity and rerun its qualification fixtures before comparison. Never infer optimality from reaching a limit.
* Preserve every stronger valid incumbent in separate immutable evidence. No fallback to archived layouts for scoring. S1/S2 changes belong outside this proposal. The Lead must approve the component entry evidence, reference status, allocation, cohort, prospective gates, toolchain and frozen digests before any execution. If those prerequisites cannot be met, stop at planning. No uncorrected comparative claim.

### Development manifest proposed before treatment

Use only the exposed 30-row [historical audit ZIP](../runs/audit-fd5ae264.zip), dataset `74dc598ba24ae50e4b483cc6d452a932927db66c`, manifest SHA-256 `ad45082ed1e565dfb7f5cbcddefc87c8da218f933e10160a017a680df0b3b724`. Join `manifest.csv` by file to historical `runs/20261210-212648_B1/results.csv`. Exclude the six M1-B1 cases above, the six [L0 cases](lookahead.md) 388/679/364/715/678/352 and the B-Main quartet 048/071/329/332. Fifteen distinct rows remain. Require complete valid historical records, L = 6,000 and matching identities before use. Split by whether historical n exceeded solver_n0 and whether solver_next0 ≤ 1.03L. Take the smallest numeric filename in each nonempty cell. This separates near and farther targets with and without historical GLS gains. Use ascending ID for the schedule.

| Proposed case | Historical n₀ → n | Historical next0 mm | Cell size | Manifest input SHA-256 |
|---|---|---:|---:|---|
| 000065 | 13 → 14 | 6379.8 | 2 | `de0fc7841d85e1169aaf13761610bc745e303109f65526e18f6c99adb17fb836` |
| 000076 | 17 → 17 | 6275.3 | 5 | `2b465867873185a3ecb3fc73ffb78681596a69fc397d088b678c40f0fcdef7d4` |
| 000168 | 12 → 13 | 6118.2 | 4 | `c12a7ba39c2f1037668b4d95f150efd5833b9cae560df33f0d77f1491004710f` |
| 000286 | 26 → 26 | 6053.9 | 4 | `09bef25c222c8096d7b27b1e6fd7752c2285e3142e141c363acc630377eac1e9` |

These are archive-derived development selections. Verify raw bytes against the manifest during a future authorized preflight. No substitutions, re-stratification or selection by U output. The historical n₀ and next0 never set solver targets. The six discovery cases remain regression diagnostics only. No holdout was accessed. Four development cases can reject a weak hypothesis or justify further review. They cannot establish generalization. Any later independent evaluation requires the plan's separate approval, locked candidate, 200 disjoint stratified cases and unseen synthetic fixtures, with no feedback tuning.

### Proposed matched execution and evidence contract

1. **Freeze before launching.** Pin the two arm identities, corrected baseline, compiler and flags, host and power profile, code and binary hashes, all inputs and original areas, tolerances, geometry policies, seed, effective defaults, validators, environment, schedule, maximum runs, failure costs and evidence schema. One host, one cold solver at a time, same affinity and priority, fresh process/cache/output directory. No cross-arm warmup, saved incumbent, outside preprocessing, background solver or retry. Include selection and tracing overhead in both clocks.
2. **Two rounds, 16 launches maximum.** For ascending cases 065/076/168/286 use C–Mix, Mix–C, C–Mix, Mix–C. Round two reverses case order and reverses each case's pair. Eight matched pairs, seed 1 unchanged to measure scheduling sensitivity. Run both rounds regardless of interim quality unless a hard stop fires. No best-of-two. This is a small repeatability check, with no inference of statistical significance.
3. **Same effective budget.** Both arms use `--time 60 --threads 2 --seed 1 --free-rot 0 --stall 0 --variants 16`, no iteration cap, phase-one-only flag, debug logging or parameter overrides. Keep the same default GLS settings, 3L construction, native safety margins and angle policies. From process t₀ the phase-one deadline is 12 s including setup, with a 2.5 s reserve and phase-two cutoff at 57.5 s. Actual phase two receives the remaining time after phase one and publication. The internal watchdog is 59.75 s. Record any watchdog exit even on code zero. Measure external spawn through exit including I/O and teardown. Require ≤60 s observed wall for this screen, stricter than the plan's 110 s guard. Enforce a separate 120 s external kill. No extra time to balance slower slots. Time offline independent checking separately.
4. **Account for every slot and target.** Record requested/ran/skipped/cut/error, thread, v, configuration and draw, actual N, initial/final occurrence hashes, eligible positions and shortlist, selected occurrence, i and fallback. Include setup, NFP counts and time, attempts, failed work, completed lengths, per-slot best, phase-one winner, actual published n₀, availability versus use of each n₀+1 strip, remaining GLS seconds, starts, moves, evals, adoptions, first/best publication times, final n, wall, CPU, peak memory, exit and validation costs. A routine phase cut is charged. Preserve completed earlier work. Report matched (case,round,v,N) differences separately from unsampled targets and foregone P variants. Missing intersections earn no direct credit.
5. **Preserve lineage and bytes.** Record immutable candidate IDs with process, stage, v, N, worker, attempt, parent and accepted origin. Record the actual start source, policy and adoption replacement under the existing synchronization. Retain and hash serialized accepted incumbents and final files in isolated evidence, charge capture to the budget and reconcile the final file to the highest accepted count. Record rejected proposals separately. Validate saved publications with native, Python and independent C# readers on the original sheet, including completeness, rigid transforms, bounds, gaps, IDs, set count and WA from original areas. Require unanimous validity and count agreement. These are local checks. The official checker remains separate.
6. **Attribute conservatively.** Count a treatment surplus set only for a successful publication at N above that paired control's final n, retained in the final count. Require a nonfallback U rotation with a different sequence from completed C at matching (v,N of source strip), and an unbroken documented path from that construction through the winning phase-one incumbent, actual strip start or an adopted U-derived layout. Append inherits the actual parent. Adoption replaces the previous lineage. An ordinary replacement, unknown ancestry or timing-only improvement receives no U credit. Distinguish direct phase-one gains from GLS-mediated gains. This rule establishes traceable contribution, with scheduling and cache interactions still possible.

### Proposed decision and stop rules

These prospective rules apply only to Mix versus C. They confer no retrospective gate on U.

* Score each case and round separately as Q = LW − nA. Valid empty output earns zero sets. Missing, invalid, incomplete, inconsistent, crashed, late or unlaunched cells carry zero sets and full LW in the planned ledger, labelled separately. Keep failed cells in all totals. A failed control cannot supply win credit. Preserve the last good bytes for diagnosis even if a later failure disqualifies the run.
* **Hard stop** on identity or budget drift, unapproved input, invalid or repaired publication, lost incumbent, mismatched verdicts, unexpected exception, damaged or incomplete evidence, watchdog, missed deadline or resource violation. Stop further launches, retain all records and mark the screen blocked or failed. No automatic replacement or extrapolation. Ordinary target failure, unavailable start and planned phase expiry remain measured outcomes.
* **Advance only to independent review** with 16/16 comparable on-time valid runs, zero hard failures and all eight pairs complete. In **each** round require Σ(Q_C − Q_Mix) ≥ 0.01 mm² using unrounded areas, no case losing even one final set and at least one additional attributable final set on the **same case in both rounds**. Require at least one repeated surplus publication through an actual U-derived GLS path for a GLS contribution claim. Report phase-one-only wins separately. A repeated direct gain that survives GLS can justify review without claiming GLS produced it.
* Report per-round and pooled paired WA, n, wins/ties/losses, worst regression, timings including mean/P95/max wall, process overhead, cancellation and unused variants. Report completion ratios as diagnostics. No efficiency advancement on a tie. With intact evidence, any missed quality or repeatability gate closes this fixed allocation. Preserve the negative result and usable machinery. If no altered start or incumbent ever reaches a scoring path, record that exposure failure explicitly. Consider U3 only on separate approval with a measured allocation limitation. No in-wave remapping, schedule tuning, replacement cases, M2, D3-B or automatic qualification.
