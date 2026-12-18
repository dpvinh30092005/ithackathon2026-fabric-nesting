# S2 · Geometric capacity and numerical acceptance

**18 December 2026 · QTest1 · Submitted for independent architecture review**

**Recommendation.** Accept the corrected set-count ceilings under the arithmetic and input assumptions below. Keep exact-fit construction and checker equivalence open. A valid full-sheet rectangle now survives the capacity test. The unchanged BLF and GLS margins can still exclude its only placement. No competitive reference has been established.

The Lead approved a separate S2 proof, original-geometry enclosure, search hint and isolated regression plan under [Implementation Plan §6](../AI/decisions_log/12_15/Fabric_Nesting_Implementation_Plan_v1.5.md). S1 is accepted within its demonstrated Windows NTFS failure model. Its writer, callbacks and watchdog are unchanged. Native POSIX qualification, packaging, durability outside the tested model and organizer acceptance remain separate.

## 1. Contract and decision boundary

The supplied *02 - Đề thi IT Hackathon 2026.docx* sections on rigid copies, sheet containment, cutting gap, precision, limits and input guarantees govern this review. Dimensions are 6000 × 1500 mm. The implementation reads L and W. A set contains at most 30 types and 40 physical pieces. Simple positive-area CCW polygons have 3–256 vertices, no holes or adjacent duplicates, may be concave with collinear vertices and use up to six decimal places. Circles have integral radius ≥1 mm. All required copies, including within a set, must be separated. Reflection, scaling, reordering and deformation are disallowed. Rigid rotation and translation preserve original area.

Use ε = 10⁻⁶ mm and clearance g = 1 mm. The written checker evaluates fitted rigid geometry within [−ε,L+ε] × [−ε,W+ε] and accepts pairwise distance ≥ g−ε. Edge contact with the sheet is allowed. The per-vertex fitting tolerance is not another sheet expansion. Distances use entire filled shapes, including containment. The objective is WA = LW − nA where A is original set area. Numerical envelopes below protect candidates from premature rejection. They grant no permission to generate intentional violations.

The hard question is whether **every feasible n satisfies n ≤ U**. A high U does not make n feasible. A rejected candidate, search cutoff, collision with an enlarged proxy or missed construction cannot certify a lower maximum.

## 2. Mathematical evidence

For filled originals \(P_i\) with multiplicity \(q_i\), write \(a_i=|P_i|\), \(A=\sum_i q_i a_i\). Compute areas in mm². For each nonempty legal piece a rigid copy preserves its area, including at a non-cardinal angle. Separation implies disjoint interiors. Therefore

\[
 nA \le (L+2\varepsilon)(W+2\varepsilon),\qquad
 U_A=\left\lfloor\frac{\overline{(L+2\varepsilon)(W+2\varepsilon)}}{\underline A}\right\rfloor .
\]

Overlines mean upper enclosures, underlines mean lower enclosures. The division is also rounded upward. A zero or uncertain denominator contributes no finite cap.

Choose one representable \(0<r\le(1-\varepsilon)/2\). The Minkowski sums \(P_i+B_r\) have disjoint interiors. Otherwise a shared interior point would imply an original pair separated by less than 2r. Equivalently prove disjointness first for radii strictly smaller than r and take the limit. This avoids any reliance on which touching points a checker counts. Each expansion lies inside a rectangle with sides \(L+2\varepsilon+2r\) and \(W+2\varepsilon+2r\).

The planar [Brunn–Minkowski inequality for nonempty compact sets](https://androma.org/theorems/4114) yields

\[
 |P_i+B_r|\ \ge\ (\sqrt{a_i}+r\sqrt{\pi})^2,\qquad
 U_D = \left\lfloor
 \frac{\overline{(L+2\varepsilon+2r)(W+2\varepsilon+2r)}}
 {\underline{\sum_i q_i(\sqrt{a_i}+r\sqrt{\pi})^2}}
 \right\rfloor,\qquad U=\min(U_A,U_D).
\]

This holds for arbitrary simple concave polygons, narrow channels, changing offset topology, collinear vertices and mixed sets. For a disk of radius R the expression equals π(R+r)² in exact arithmetic. For a polygon it may be loose. A nonempty piece still accounts for a disk when its area lower bound is zero. No convex perimeter assumption, sampled orientation, NFP, simplification, collision proxy, tessellated area or constructed length enters either denominator.

**Numerical implementation.** [capacity.hpp](../solver/src/io/capacity.hpp) is private to input preprocessing and the native fixture. The proof assumes finite legal geometry representable in the original input model, IEEE binary64 basic operations with normal rounding and gradual underflow, and no unsafe reassociation. The header asserts IEEE binary64 and rejects the fast-math build mode. The tested GCC build uses Release −O2.

1. Enclose each parsed coordinate by its two adjacent floats, then subtract the first vertex with outward endpoint rounding. For every translated fan triangle use all four interval product extrema, round lower operations toward −∞ and upper operations toward +∞ with nextafter. Sum signed cross terms before taking absolute value. For doubled signed interval [l,h] the lower area is max(0, l, −h)/2 rounded down. Uncertain sign gives zero. Overflow of the accumulated interval falls back to [0,∞]. The bound covers the binary inputs and decimals that round into the enclosures. It does not recover vertices already lost at parse time.
2. For analytic circles use the downward constant 3.14159265358979 and downward products with positive radius. The fitted-circle contract uses the input radius. Verify each nonnegative trial square root by checking an upper enclosure of its square against the lower argument. A failed check returns zero. Multiply and sum nonnegative expanded charges downward, including every quantity. Use an upward ε and downward half-gap. Use the same r on both sides of the proof.
3. Expand each sheet dimension upward, multiply upward, divide upward and floor only after a finite range test. An unusable quotient or value ≥2⁶³ yields LLONG_MAX as the disabled-cap sentinel. This sentinel is not a claim about physical capacity. Under the written sheet dimensions the disk term alone limits total occurrences to fewer than 12 million. Integer target fields have adequate range for the certified count. Memory feasibility is separate.
4. [problem.cpp](../solver/src/io/problem.cpp#L98) keeps the old area value when consistent with the enclosure. Zero, nonfinite or out-of-interval raw sums trigger a translated shoelace retry. An unrepresentable zero remains an input error. The scoring formula and BLF comparator are unchanged. Correcting a corrupt area can change a numeric ordering key or summary. The lower enclosure is never substituted for the scoring area. The validator-only and full parser paths now have identical hard limits.
5. The authority is the written fitted-geometry contract. Unbounded source offsets, collapsed double vertices, invalid rings, pathological centroid conditioning, unsupported floating environments and unknown organizer implementation error are not certified. Contract-valid near-degeneracies that cannot be represented or preprocessed remain qualification risks. No claim of exact official checker equivalence follows.

## 3. Source and consumer inventory

Classes use **1** certified for its stated purpose, **2** conservative but potentially loose, **3** heuristic or restricted search only, **4** uncertified in a hard exclusion role and **5** demonstrated failure. Where a rule is safe only on a restricted domain, that domain is stated. Lengths are mm, areas mm², counts dimensionless. Unless specified, geometry arithmetic is double. “Could lose” refers to a feasible count or candidate, independent of whether a competitive loss has been measured.

| Bound, geometry and rounding | Actual consumers and effect | Class and disposition |
|---|---|---|
| Old floor(LW/A), original double shoelace, analytic πR² and quantity sum | [Original parser](../runs/s2-20261218/before/solver/src/io/problem.cpp#L131) capped ubGap even if the gap estimate allowed more. This could stop all construction and improvement. | **5**. Both tolerated size and cancellation witnesses below. Removed as a hard cap. |
| Old floor((L+1)(W+1)/Σq offsetArea). [Round polygon offset](../solver/src/geom/offset.cpp#L220) uses 0.5−0.0005, precision 4, deduplication, signed loop sum then absolute value. Circles use π(R+0.5)². Without shapes, polygon term is original area. | Former ubGap used a denominator without a proven lower enclosure and an untolerated model. Quantization, topology and circle radius differ from the proof. An overestimate could suppress N. | **4 → 3**. Only a starting estimate. No claim that Clipper itself undercounted the feasible witnesses. The historical function name is retained. |
| New U_A and U_D above, min as ubGap | [Problem fields](../solver/src/io/problem.hpp#L41), [assignment](../solver/src/io/problem.cpp#L138), [searchN](../solver/src/place/portfolio.cpp#L26), [main](../solver/src/main.cpp#L349), [improve](../solver/src/opt/explore.cpp#L219). Main also records both in logs and summary. | **2**. One-sided proof above. U_A does not independently prune another path. No search estimate tightens U. |
| Starting hint = integral part of the smaller legacy ratio, bounded by U, fallback 1 when U>0. Phase-one top = min(U, 10⁶). First N = clamp(round(0.79 min(hint,top)),1,top). | [Portfolio loop](../solver/src/place/portfolio.cpp#L26) for every ordinary variant. A nonpositive U returns immediately. The million-set limit can cap phase-one discovery on tiny pieces. GLS has no such million-set cap. | **3** for hint and work limit. The million-set limit is a resource restriction, unsafe as a mathematical impossibility claim. A 10⁻³ mm square on 2 mm pitch already admits 3000 × 750 occurrences. No resource-policy change. |
| BLF length ℓ from original transformed right edges. Feasible test ℓ≤L. Next N uses floor(NL/ℓ), clipped before integer conversion, neighbour fallback, no-fit as infinity. | searchN saves strips by N, stops at tested neighbours, cap, expiry or five attempts after finding feasibility / twelve while none. runPortfolio reduces greatest n then shortest strip then earlier index. | **3**. A single length and sign change need not be monotone in N. These decisions can miss a count. The attempt limits count total attempts, without a reset at first success. |
| [BLF](../solver/src/place/blf.cpp#L112) uses original rotated AABBs, circle ±R, finite policy kinds and [3L × W](../solver/src/place/blf.hpp) strips. Anchor limits are ceil(lower ×10⁴)+1 and floor(upper ×10⁴)−1. | Initial and append construction, fixed prefixes and isolated variants. Terminal failure can discard an exact-height fit. [Used length](../solver/src/place/blf.cpp#L694) also determines GLS append offset and phase-one ties. | **5** as a complete feasibility test, **3** as search. Exact-fit rejection observed. Original AABB containment itself is exact geometrically for a fixed orientation. |
| Left-to-right 120 mm slabs, cached exhausted slab indices, criterion lower bound x_left + fixed orientation offset, tie allowance 10⁻⁶ mm. | BLF place/region and candidate comparison. For fixed kind, later x cannot improve that criterion beyond tolerance. Previously placed obstacles only accumulate within one engine. | **1** for monotone criterion on the represented ordered grid. **3** for slab traversal, region vertices and empty-region inference outside that grid. No whole-sheet infeasibility follows. |
| [Offset construction](../solver/src/geom/offset.hpp), [piece proxies](../solver/src/io/problem.cpp#L37). Polygon miter inflation 0.501 plus 0.0005 rounding compensation, miter limit 2, largest outer loop, outward simplification budget 0.0025 of area, then extra 0.001 inflation for NFP. Circles use circumscribed 32-gons at radius (R+d)/cos(π/32). | Kinds, BLF collision checks, NFP generation, GLS state, penalties. A filled inlet or extra margin can rule out legal pockets and exact 1 mm gaps. Omissions could admit invalid proposals, which still require original checks. | **2** for the mathematical circumscribed disk enclosure. **3** for search proxies, **4** if treated as universal numerical certificates. Neither proxy area enters U. |
| [NFP](../solver/src/place/nfp.cpp#L65) transforms proxy vertices with llround at 10⁴ units/mm, integer Minkowski operations, discards holes below 100 mm². [BLF](../solver/src/place/blf.cpp) uses padded grid queries and quantized anchors. | NfpCache, forbidden regions, prefix commit and append. Removing holes enlarges the represented forbidden set and may erase a valid pocket. Rounding can act either way. | **3**. Safe only for candidate generation with subsequent checks. No certified area or count. |
| [Pole search](../solver/src/geom/poles.cpp#L28) cell upper estimate d(center)+√2 h for half-side h by the Lipschitz property of signed free distance. Precision clamp(0.01 min side,0.005,1), radius reduced by 10⁻⁶+10⁻⁹ max side, coverage and radius cutoffs. | [Collision](../solver/src/collide/collide.cpp#L44) uses boxes, pole overlaps, segment tests and containment. AABB separation is sound for enclosed shapes. Pole overlap is sufficient only for interior poles. | **1** for geometric cell bound and exact enclosure logic, **3** for numerical pole construction and coverage. Can change proxy rejection, not U. |
| [GLS](../solver/src/opt/state.cpp#L165) uses original rotated boxes inset 10⁻⁷ on every side of the current container. [Initialization and shrink](../solver/src/opt/explore.cpp#L56) load at 3L, test best length ≤L, then try max(L, ℓ_best(1−shrink)) or retry paths. | State::ifp, clampIfp, setLc, sampling, disruption, ordinary append and separation. Empty inset intervals rule out some orientations. Bounded iterations, time, sharing, progress and restart decisions can miss legal fits. | **5** for exact-fit completeness of the inset, **3** for search guidance. A feasible strip requires strict publication. No clearance or GLS policy change. |
| [Collision penalty](../solver/src/collide/collide.cpp#L80) uses diameter 2 max‖vertex‖, λ=√hull area, smoothed nonnegative pole penetration times the smaller diameter, then √α √(λ₁λ₂). [State::eval](../solver/src/opt/state.cpp#L207) accumulates weighted terms until sum ≥ candidate cutoff. | [GLS](../solver/src/opt/gls.cpp#L22) uses worst retained/current penalty, diameter-scaled step, focus and diversity filters. Research penalty instrumentation observes this local cutoff. | **1** for early exit against a strict improvement test with finite nonnegative terms. **3** for the penalty in mm² and sampling heuristics. It cannot certify geometric fit or maximum count. |
| [Main gate](../solver/src/main.cpp#L349) requires matching published n₀, enabled phase two and n₀<U. [Improve](../solver/src/opt/explore.cpp#L219) exits if U≤n₀, stops before N>U at line 281 and after accepted N≥U at line 408. | Initial worker selection, strip n₀+1 or ordinary append, later solvedN+1. A false-low U would eliminate all subsequent improvements. | **1** for comparison against a valid U. All three sites consume the same corrected field. Only successful strict publication advances solvedN. |
| [Original validator](../solver/src/validate/validate.cpp#L74) checks fitted coordinates, rigid/bounds tolerance 10⁻⁹ and gap 1.0001. AABBs grown by gap/2+0.001, grid cells ≥40, polygon cutoff gap+1, [edge-box squared distance](../solver/src/geom/polygon.cpp#L48) against best squared distance. | Native validation, repair and strict publication. Boxes lower-bound pair distance, containment/intersection give zero, circles use true radii. A cutoff above the rejection threshold permits early exit. | **1** for geometric screening on exact enclosing boxes. Finite-precision predicate equivalence remains unproved. **5** for equivalence of the tighter native policy to the written acceptance set, demonstrated below. Preserved by instruction. |
| [Python bounds](../tools/bench.py#L79) use nominal area and A+0.5 perimeter+π/4 per piece, integer floor after double division. [Historical estimates](../research/bounds_simplify.py) and [prototype](../research/blf_proto.py#L283) include their own area statistics and initial targets. | bench.run_one, viz, UI server and recovery reporting use Python diagnostics. The prototype uses a fractional initial target. Solver stderr fields and Python CSV fields named ub_gap need not match. | **5** as a general hard bound for concave shapes, **3** in these diagnostic/initialization uses. No production termination through Python. No historical comparisons rewritten. |
| [Separate C# model](../experiments/csharp/src/Problem.cs#L44) uses tolerated area, BitIncrement/BitDecrement, [translated integer shoelace](../experiments/csharp/src/Geometry.cs#L44) and analytic disks. Nullable if out of range. | [Construction](../experiments/csharp/src/Construction.cs#L110), [Alns](../experiments/csharp/src/Alns.cs#L227), [SparrowExperiment](../experiments/csharp/src/SparrowExperiment.cs#L50) use it as a stop or target clamp. Program reports it. | **2** under that model's input and arithmetic assumptions. No native dependency. Separate optimizer and research endpoints remain disabled. The C# validator was used only as an independent reader. |

The baseline and corrected native call sites were checked against actual source. Diagnostic fields, research-only penalty cutoffs, geometric screens and complete-set ceilings have different units and responsibilities. No new solver mode was introduced.

## 4. Proof checks, counterexamples and limits

### A. Exact original area and sheet tolerance

* **Translation alone.** The [integer rectangle](../runs/s2-20261218/evidence/translated/sheet.json) begins at (1,000,000,002, 1,000,000,000) and measures 6000 × 1500. Its exact area is 9,000,000. Raw double shoelace from the old loop gives 9,000,064 and floor(9,000,000/9,000,064)=0. Pure translation to the origin gives [one complete set](../runs/s2-20261218/evidence/translated/witness.json) with zero fitting residual. All three readers accepted it. S2 recovered area 9,000,000 and U=1. No tolerance is needed. Python's separate dot-product WA reported 64 mm² while C# reported zero. The mathematical WA is zero. This diagnostic discrepancy remains outside the native correction.
* **Six-decimal witness.** The [6000.000001 × 1500 rectangle](../runs/s2-20261218/evidence/six-decimal/sheet.json) translated by −0.0000005 mm in x has both horizontal extremes within allowed tolerance. Its area exceeds LW by 0.0015 mm². Old nominal U=0, corrected U=1. Python and C# accepted one, native rejected on its tighter boundary tolerance. The preserved [historical witness](../runs/20261214-111009_b-main-reference/bounds-check/sheet.json) reproduced the same verdict pattern. Its 6000.0000005 input uses seven decimal places, so it is supporting diagnostic evidence only. Neither case is a strategy for exploiting tolerance.
* The 6000.000003 wide negative control exceeds the tolerated span. All readers rejected it although U=1. A count ceiling is necessary and can be loose.

### B. Topology and separation

* A [6000 × 1500 rectangle with a 0.1 × 100 notch](../runs/s2-20261218/evidence/notch/sheet.json) has area 8,999,990 and perimeter 15,200. The convex expansion expression gives 9,007,590.785… mm², greater than the containing 6001 × 1501 rectangle of 9,007,501 mm². The notch fronts merge. That expression would report zero although the original fits exactly and all readers accept one. The legacy round-offset estimate happened to give one here. S2 gives one without offset topology assumptions.
* Two 2999.5 × 1500 rectangles with a 1 mm gap exactly span 6000. The area ceiling of two is attained under the written rule. Native rejects the tighter-than-native gap. Three radius-750 disks fit in a row. Their centers are confined to a y interval of length at most 2ε. Four would require at least three horizontal separations of √((1501−ε)²−(2ε)²), exceeding the available 4500+2ε span. Thus the maximum is three even though the area-based U is five. No extra orientation or special-case bound was added.
* The 17° mixed fixture, a circle inside a separated concave pocket, 256 vertices including collinear points and 40 disks of one required type all passed three readers. The mixed fixture shows that the old hint 50,229 can be below the certified ceiling 54,871. It does not show that either count is achievable.

### C. Remaining construction and acceptance limits

The [native diagnostic](../runs/s2-20261218/probe-final.log) on a 6000 × 1500 exact rectangle returned U=1, no BLF variant-zero strip and an empty GLS zero-angle inner-fit interval. All three readers accepted the supplied origin-aligned layout. The extra grid unit and 10⁻⁷ mm inset each eliminate an equality-only interval. This is a confirmed **search coverage limitation**. An upper-bound correction alone cannot generate the fit. No BLF order, geometric acceptance or GLS policy was changed to bypass it.

| Requested circle gap mm | Native | Python | C# |
|---|---|---|---|
| 0 and 0.999998 | reject | reject | reject |
| 0.999999 | reject | reject | accept |
| 0.9999995 and 1 | reject | accept | accept |
| 1.0001 | reject | accept | accept |
| 1.000101 | accept | accept | accept |

At 0.999999 the subtract-radii result is 0.9999989999999999. C# compares the center distance against the sum of the radii and required gap. At 1.0001 native computed 1.0000999999999998. Operation order matters at binary thresholds. All verdicts and reported distances are preserved. No reader was retuned and no disagreement was counted as unanimous validation.

## 5. Verification record

[Input pairs and 57 verdicts](../runs/s2-20261218/evidence/results.json) cover 19 independently constructed or replayed inputs. Nine native, 15 Python and 16 C# verdicts accepted. The remainder are negative controls or explained threshold differences. Every accepted n was ≤ U. All 19 hard ceilings agreed with the independent 65-digit decimal minimum. Both parser modes agreed, including cases with different offset estimates. These are empirical checks, separate from the inequality and rounding proof.

| Scope and risk | Tests and outcome |
|---|---|
| HIGH · hard count, parser and search | [Native fixture](../solver/tests/test_capacity.cpp) passed both windings, exact boundaries, 512 additional translated grid rectangles, tiny triangle, collinearity, cancellation, failed area credit, subnormal, infinity, NaN and integer conversion checks. Synthetic starting hint 1 still allowed larger feasible N. An expired search attempted zero targets. |
| HIGH · validator agreement | [Independent harness](../solver/tests/check_capacity.py) completed with zero unexplained capacity or verdict mismatches. [Python regression](../runs/s2-20261218/pytest.log) passed 101 tests. The existing 369-case differential yielded 272 agreements, 85 stricter native gaps and 12 stricter native bounds with zero unexpected disagreements. |
| HIGH · native consumers and S1 | [51,925 native checks](../runs/s2-20261218/native.log) passed with the same 20 exposed public regression files as S1. The [publication fixture](../runs/s2-20261218/publication.log) passed failure, cleanup, cancellation, metadata and concurrency checks against the rebuilt core. No repetition of S1 platform qualification. |
| MEDIUM · independent geometry | [29 focused C# tests](../runs/s2-20261218/dotnet.log) passed, covering geometry, validation, exact fit and cancellation. Existing Release assembly, no C# source changes. |
| MEDIUM · isolated research | [696 L0 checks](../runs/s2-20261218/l0.log) and [3,184 motif assertions](../runs/s2-20261218/motif.log) passed. No competitive wave or historical verdict change. |

The native tests exercise existing deterministic correctness fixtures. No optimization benchmark, timing comparison, ratio selection, holdout access or parameter tuning was performed. The organizer checker, exhaustive platform qualification and unrelated experimental optimizers were outside this checkpoint.

### Reproduction

Use an isolated source copy with the same public regression fixtures and a fresh output directory. In the local evidence directory, src is the source copy, obj the CMake build. GCC 16.2 w64devkit, C++17, Release −O2, Ninja. Build nestcore, nest_tests, test_lookahead, test_motif and test_publication. The two verification executables were linked directly to the isolated CMake libraries with the existing static C++ runtime flags, avoiding the historical post-link winpthread copy step. There is no packaged-build claim. The following commands assume the evidence directory as current directory, the copied source files, g++ on PATH and CMake configured for the same compiler.

```powershell
cmake --build obj --target nestcore nest_tests test_lookahead test_motif test_publication
$flags = @('-std=c++17','-O2','-Wall','-Wextra','-D_USE_MATH_DEFINES','-Isrc/solver/src','-isystem','src/solver/third_party/nlohmann_json','-isystem','src/solver/third_party/Clipper2/include')
$libs = @('obj/libnestcore.a','obj/libclipper2.a','-static-libstdc++','-static-libgcc')
g++ @flags src/solver/src/main.cpp src/solver/src/io/publication.cpp @libs -o src/build/nest.exe
g++ @flags src/solver/tests/test_capacity.cpp @libs -o obj/test_capacity.exe
./obj/test_capacity.exe
./src/build/nest_tests.exe
./obj/test_lookahead.exe
./obj/test_motif.exe fresh-motif-exports
./obj/test_publication.exe fresh-publication
python -B ../../solver/tests/check_capacity.py --probe obj/test_capacity.exe --native src/build/nest.exe --csharp ../../experiments/csharp/src/bin/Release/net8.0/Nesting.dll --saved ../20261214-111009_b-main-reference/bounds-check --out fresh-evidence
Push-Location src
python -B -m pytest tools/tests -q -s -p no:cacheprovider
Pop-Location
dotnet vstest ../../experiments/csharp/tests/bin/Release/net8.0/Nesting.Tests.dll --TestCaseFilter:"FullyQualifiedName~GeometryTests|FullyQualifiedName~ValidationTests|FullyQualifiedName~ExactFitWithZeroOrNonCardinalRotation|FullyQualifiedName~CancellationKeepsFirstCompleteCheckpoint"
```

## 6. Preservation and next review

[Entry inventory](../runs/s2-20261218/start.json) matched the accepted [S1 ending inventory](../runs/s1-20261218/end.json). [Exit inventory](../runs/s2-20261218/end.json) records pending paths, index, before/after digests and B0 pin differences. QTest1, HEAD and local upstream a53b9ef1acd19418a3c68e83a105fc8a6bf0fd70. The isolated S2 CLI SHA-256 is 2211d43123950d73cd1e92d711fa43667d1fd0ef72ff737845a03717296af36b. The final probe SHA-256 is e11ebfbef62134c2cb2b86235a17a177fe4c2a676e668a3e3c4e805c26207f44. The final added grid sweep and exact-fit diagnostic preserved all 19 prior probe rows. The CLI is strictly a verification artifact.

Only input preprocessing, the private bound helper, estimate labels, phase-one target arithmetic, tests and documentation changed. S1, B-Main-60, B0 protocol, B1 archive, original M1/L0 sources and all past experimental conclusions remain preserved. A future rollback should isolate this delta using the saved before-images and retain the evidence. The prior CMake, S1 and research modifications predate this change. No Git mutation was performed.

**Recommended next checkpoint.** Independently review the capacity proof and the observed differences first. Separately decide the original-geometry zero-margin candidate path and checker-equivalence work. A narrow design would test equality-boundary candidates against originals before relying on enlarged proxies, with independent serialized verification and no tolerance exploitation. Review extreme-coordinate representability and Python scoring separately. No such path or policy change is approved here. Resolve those decisions and deployment obligations before separately authorizing a corrected reference. A future matched ordinary/U2 pair must share the same bounds and effective budgets because attempted targets and GLS opportunities can change. U2 remains eight ordinary/eight U slots at the accepted indices. U1 remains rejected, U3/M2/D3-B deferred and standalone M/O closed.

Suggested commit text for a separately authorized change — fix(io): separate conservative set ceilings from BLF target estimates.

## 18 December 2026 · S2-Q follow-up

The Lead accepted S2 within the stated assumptions. [S2-Q](S2-Q.md) corrects the project Python score of the translated rectangle from 64 to 0 mm². The 19 saved geometry pairs retain their hashes, bounds and all 57 validity/count outcomes. At 0.999999 mm, sequential subtraction versus a summed threshold still splits Python and C#. The native margin and the BLF/GLS equality exclusions remain. Seven prescribed contacts passed unchanged independent checks. Preserve this document's original measurements. No production search change or new reference.
