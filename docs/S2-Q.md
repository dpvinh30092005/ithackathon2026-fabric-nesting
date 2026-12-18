# S2-Q · Scoring, clearance and exact-fit qualification

**18 December 2026 · Independent architecture review requested**

The approved scope covers a local scoring correction and fixture-only boundary tests. S1 is accepted for its tested Windows NTFS behavior and S2 for its documented capacity assumptions. The plan had no prior S2-Q identifier. This entry follows [S2](S2-bounds.md) and preserves its original results.

**Decision proposed — proceed to preparation of a matched B-Main development reference under separate approval.** The three findings do not require waiting for full release qualification on this limited path. The 64 mm² discrepancy is corrected locally. An exact tolerance endpoint still splits two readers, and ordinary construction misses legal edge contacts. An official-score claim remains blocked. No reference identity was established or executed.

## 1. Authority and expected result

The supplied competition brief `02 - Đề thi IT Hackathon 2026.docx` has SHA-256 `b0e64e4a649cec2a66ef7ba09a742405beb210a18669635be782c6da443271a2`. Paragraph numbers below count Word document XML paragraphs from zero. See also [the repository transcription](SPEC.md).

* ¶18, 81, 86, 100–101. Original vertices have at most six fractional digits. Sheet dimensions and radii are integer millimetres. For a polygon use half the absolute cyclic determinant sum, for a disk use πr². For a complete set, A = Σ qᵢAᵢ. A valid file contributes WA = LW − nA in mm². Every distinct integer set ID must contain exactly the specified multiplicities. An empty valid file and an invalid file each score LW, with different validity. Invalid or over two minutes still contributes LW. Sum all files. A difference **strictly below** 0.01 mm² ties on waste and invokes the runtime rule. Equality at 0.01 is significant.
* ¶28, 30–31, 34. Fit the ordered polygon by a proper rotation and translation, then use fitted geometry. The sheet is closed. Edge contact and exactly 1 mm between original shapes are legal. Intersecting, touching or contained pieces have distance zero. Checker arithmetic is IEEE double with absolute ε = 10⁻⁶ mm, maximum fit deviation ≤ ε, bounds [−ε,L+ε] × [−ε,W+ε], distance ≥ 1−ε. No relative tolerance. Print at least nine decimal places as recommended and allow safety margin. The mathematical acceptance endpoint is inclusive. The tolerance is not a search target.
* **Mathematical comparison** uses original JSON tokens for the cyclic Decimal oracle (70-digit working precision, decimal π approximation) and a separate rational polygon test. This separates score arithmetic from each reader's accepted n. **Local readers** are project Python, experimental C# and stricter native certification. Python's “reference” label has local scope. **Organizer authority** rests with the actual grader. No identified organizer binary, versioned code or official verdict was available here. No external checker was changed or its equivalence inferred.

## 2. Scoring path and minimal change

[Translated input](../runs/s2-q-20261218/capacity/translated/sheet.json) starts at (1000000002,1000000000). Subtract that first point. The remaining edges span 6000 × 1500, twice-area 18000000, q = n = 1. All readers validate the [serialized placement](../runs/s2-q-20261218/capacity/translated/witness.json). Products around 10¹⁸ in absolute coordinates lose bits before they cancel.

| Path | Before | S2-Q disposition |
|---|---|---|
| [Python checker](../tools/checker.py#L54), input and result at lines 84–158 | Two absolute NumPy dot products gave 8999936, WA 64. | Translate to vertex zero, sum successive cross products in a 50-digit Decimal context using the parsed numbers' decimal spellings, absolute value / 2, convert once to float. A = 9000000, **WA 0**. Geometry still uses the original point arrays. |
| [Python runner](../tools/bench.py#L61) | Absolute per-edge subtraction gave 9000064, diagnostic ub and ub_gap both 0. The actual score field came from the checker. | Share polygon_area and the π × r² expression. A = 9000000, both diagnostics 1. Neither diagnostic is an S2 proof or solver stop. |
| [Native parser](../solver/src/io/problem.cpp#L97) and [capacity](../solver/src/io/capacity.hpp) | S2 already checked raw signed area (9000064 here) against the local enclosure and recomputed locally when outside. | Area 9000000, cap 1. Circle area uses double π × r × r and setArea sums quantity products. [CLI validation](../solver/src/main.cpp#L60) reports valid and n, **no WA**. Implied WA 0. Utilization logs are diagnostic. No source change. |
| [C# geometry](../experiments/csharp/src/Geometry.cs#L44), [problem](../experiments/csharp/src/Problem.cs#L22), [validator](../experiments/csharp/src/Validator.cs#L11), [CLI](../experiments/csharp/src/Program.cs#L16) | Exact translated integer determinants of parsed binary coordinates, reduced to 53 significant bits by truncation and scaled. Analytic double π × r × r, sequential double quantity sum. | Unchanged. All sets must be complete. JSON reports n = 1, WA 0. Directed capacity rounding is separate from scoring. |

Python and the runner now use `math.fsum` for weighted areas. [Set validation](../tools/checker.py#L160) still rejects extra, unknown or missing members and invalid geometry for the entire output. WA uses the original pieces, never fitted, inflated or rounded placement area. [run_one](../tools/bench.py#L136) retains checker WA or the full sheet for timeouts and unreadable output. The existing default runner timeout of 130 s and millisecond display field do **not** establish compliance with 120 s. The runner can also parse output on nonzero exit. A future protocol must explicitly capture exit, timeout, publication status and full timing, including the S1 nonzero exit with a valid incumbent.

[Summary and comparison](../tools/bench.py#L221) use fsum for total reporting and Decimal for differences of reported values, preserving provided CSV spellings. A_set loses its former six-place pre-rounding. Python JSON and CSV keep floating scores, six decimals are shown for summary and comparison totals. Individual text rows are diagnostic. `WA_matched_tie` covers the matched subset only, unknown with missing score accounting or no scored matches. Per-file classifications do not decide an overall tie. A legacy missing WA may be estimated from n and available set area. Do not use that fallback or unmatched rows to qualify a new comparison. The helper does not decide runtime ranking.

**Limits.** Ordinary JSON decoding may already merge distinct real inputs at very large translations. Decimal(str(value)) cannot recover those tokens. π, weighted products, final subtraction and scores remain finite precision. For close decisions independently recompute from original tokens, n and penalties with additional precision. Escalate a difference that could cross the threshold. No clamping or rounding away a small negative WA from a tolerated witness.

[Score audit](../runs/s2-q-20261218/score-audit.json) matched all 19 S2 fixture pairs by hash, both caps and hint, and all 57 validity/count outcomes. Two Python values changed on rechecking saved synthetic geometry. The translated WA fell from 64 to 0. The six-decimal witness moved from −0.0015000011771917343 to −0.001499999314546585 (ideal −0.0015). Historical files retain their original values. Across 26 current comparisons the largest absolute differences from the decimal score **at each reader's own n** were 7.45058 × 10⁻¹⁰ mm² for Python and 1.4901161 × 10⁻⁹ for C#. This is observed error, not a universal bound.

## 3. Clearance reconstruction

Two unit disks at (1,1) and (x,1) have decimal clearance x−3. [Raw boundary fixture](../runs/s2-q-20261218/qualification3/threshold/proposal.json) and [full observations](../runs/s2-q-20261218/qualification3/results.json) preserve coordinate spellings, binary hex, 12-place reconstruction, hashes, subtractive and summed calculations, reader errors and scores. Bits below always mean **native / Python / C#**, 1 for valid. The preserved Python reader and current Python agree on validity, n and errors throughout.

| Decimal gap in mm | Written rule | Bits |
|---:|:---:|:---:|
| 0.999998999999 | fail | 000 |
| 0.9999989999999994 | fail | 000 |
| 0.999999 | pass | **001** |
| 0.9999990000000003 | pass | 011 |
| 0.999999000001 | pass | 011 |
| 1 | pass | 011 |
| 1.000099999999 | pass | 011 |
| 1.0001 | pass | 011 |
| 1.000100000001 | pass | 111 |

* [Python](../tools/checker.py#L244) uses an STRtree with 1 + 0.01 mm broad-phase padding. That slack only selects pairs. GEOS returns polygon or centre distances. Subtract each relevant radius then compare against 1−ε. At x = 3.999999 the double centre separation prints as 2.999999. Subtracting 1 twice yields 0.9999989999999999, one binary step below the threshold. This is a local false rejection relative to the exact decimal contract, not a deliberate extra margin. Python scores 9000000 at n = 0.
* [C#](../experiments/csharp/src/Validator.cs#L97) can dismiss separated boxes, otherwise compares Hypot to r₁+r₂+Gap, with equality allowed. The summed threshold rounds to the same 2.999999. It accepts, n = 1, WA 8999993.716814693. Polygon pairs use edge/intersection and containment tests. Mixed pairs compare centre-to-edge distance with radius plus Gap. No global epsilon change can establish the organizer's exact operation order.
* [Native](../solver/src/validate/validate.hpp#L13) deliberately requires 1.0001 mm and 10⁻⁹ mm bounds and fit. [Validation](../solver/src/validate/validate.cpp#L46) reconstructs [12-place coordinates](../solver/src/io/problem.cpp#L151) and tests original geometry. [Circle distance](../solver/src/geom/polygon.cpp#L247) is max(0, norm − r₁ − r₂). Adjacent doubles around 3.999999 collapse at 12 places. At x = 4.0001 the computed gap is 1.0000999999999998, just below even the native threshold. The next 10⁻¹² mm control passes. The stricter production margin independently excludes the disputed competition endpoint.

**Clarification for the organizer.** Supply the authoritative checker version or expected verdicts for the three central serialized neighbours, including input rounding, fitting, radius addition versus sequential subtraction or squared distance and the equality rule in double. Confirm polygon summation, π, score precision before aggregation, runtime measurement and tie handling on the translated and ±0.01 cases. The written inequality is clear. Exact grader behavior on rounded ties remains unknown. Do not silently substitute either local reader.

## 4. Why the ceiling permits a set that construction misses

An S2 upper bound of one only removes a count exclusion. It cannot provide a placement. The translated score fixture and unshifted construction fixture deliberately isolate arithmetic from search.

1. [Slot zero](../solver/src/place/portfolio.cpp#L69) uses In4 and area order. [BLF](../solver/src/place/blf.cpp#L116) enumerates policy kinds, using rotated **original** boxes for strip containment. With scale S = 10000 units/mm, y runs from ceil(−box.y0 S)+1 through floor((W−box.y1) S)−1. The x analogue uses the current origin and 3L strip. At zero angle the full-height rectangle needs y = 7500000. The permitted endpoints are 7500001 and 7499999. The kind is skipped before collision testing. A quarter turn of the tall rectangle is present, but transformed bounds and outward grid rounding give 7500002 and 7499998. A full-length shape can fit the longer strip yet lose sheet fit to the x inset.
2. [Region construction](../solver/src/place/blf.cpp#L205) subtracts translated no-fit polygons and enumerates surviving vertices. A raw degenerate interval can supply a vertex without clipping, as the just-inside case shows. A zero-area line or point cannot be assumed to survive polygon difference. Dropping both one-unit insets alone would provide no general guarantee. [Direct checks](../solver/src/place/blf.cpp#L278) still use collision shapes.
3. [Shape building](../solver/src/io/problem.cpp#L37) uses a 0.501 mm offset per piece and an additional 0.001 mm for NFP geometry. [Circumscribed 32-gons](../solver/src/geom/offset.cpp#L210) reach (r+0.501)/cos(π/32) on the x axis at angle zero. For r = 750 the combined reach exceeds 1502 mm. Thus even two valid disks with 2 mm clearance can collide in the proxy. These offsets govern inter-piece construction. They did not cause the empty original-box interval for one piece.
4. [State::ifp](../solver/src/opt/state.cpp#L166) shrinks each side by 10⁻⁷ mm. Equality in either dimension creates an inverted interval. [GLS](../solver/src/opt/gls.cpp#L84) skips invalid rotation domains and clamp cannot manufacture a feasible domain. [Fresh and appended starts](../solver/src/opt/explore.cpp#L302) can depend on BLF. The null append branch at line 336 assumes a deadline, but the uninterrupted single-piece example can also fail geometrically. An externally supplied start and other policies are distinct paths. No general impossibility or all-angle failure is inferred.

### Prescribed contact test

[Fixture probe](../solver/tests/test_s2q_boundary.cpp) calls ordinary variant zero with one set and checks the chosen rotation's actual-sheet IFP. Separately it rounds prescribed lower-left anchors to the existing grid in reference-point coordinates. It requires cap ≥ 1, original bounds at native tolerance, no direct proxy collisions, complete multiplicity and native validation both before and after writing and reparsing at 12 places. [Harness](../solver/tests/check_s2q.py) verifies every eligible proposal independently with native CLI, Python and C#. Rejected diagnostic proposals are also retained for negative tests. Nothing is inserted into BLF, GLS or published as solver output.

| Input or prescribed gap | Math for serialized pose | Bits | Eligible | Explanation |
|---|:---:|:---:|:---:|---|
| 6000 × 1500 | pass | 111 | yes | Closed contact at all edges |
| 1500 × 6000 turned 90° | pass | 111 | yes | Existing policy orientation |
| r = 750 | pass | 111 | yes | Analytic disk touches both y edges |
| 6000 × 1499.9998 | pass | 111 | yes | Ordinary strip returned, length exceeds L |
| 6000 × 1499.9999 | pass | 111 | yes | Snapped bottom +0.00005 |
| 6000 × 1499.99986 | fail | 000 | no | Snapped bottom −0.00003, though an unsnapped pose fits |
| 6000 × 1500.0002 | fail | 000 | no | Oversize, cap zero |
| Two 2999 × 1500, gap 2 | pass | 111 | yes | Direct test clears |
| Same, 1.0002 | pass | 111 | no | Proxy collision despite certification |
| Same, 1 | pass | 011 | no | Proxy and native margin |
| Same, 0.9999 | fail | 000 | no | Below written threshold |
| Two r = 750, gap 2 | pass | 111 | no | Circumscribed vertices |
| Same, 10 | pass | 111 | yes | Wider spacing clears |

[Observations](../runs/s2-q-20261218/qualification3/observations.json) show no ordinary strip of length ≤ L in these 13 trials, and no tested angle with a nonempty actual-sheet IFP. Seven prescribed contacts qualified, all with n = 1 in all readers. No invalid pose qualified. This is a feasibility demonstration without a search-quality estimate.

Two early fixture assertions failed and were retained in `qualification.log` and `qualification2.log`. The half-grid case rounded inward, and the 2 mm disk proxy collided. After tracing those outcomes, the final test records both and adds the outward snap and 10 mm positive control. The native probe and thresholds were unchanged.

**Classification and separate proposal.** This is conservative construction loss, not invalid publication or an unsafe hard ceiling. If authorized separately, consider a narrow equality-contact fallback for an otherwise empty inset domain at an already available angle. Verify the closed original interval before and after snapping, handle point or line candidates explicitly, retain all inter-piece checks, deadlines, complete-set checks, incumbent policy and independent serialized certification. Reject off-grid excursions and uncertainty. Review GLS seeding and clamping separately before permitting a new start. The probe supplies coordinates directly and proves neither automatic discovery nor safe production integration.

## 5. Verification and reproduction

Windows, isolated Release build with Ninja, GNU 16.2.0 from the preserved w64devkit, Python 3.10.11, NumPy 2.2.6, Shapely 2.1.2 and existing .NET 8 assemblies. Only ordinary correctness fixtures, synthetic cases and the existing exposed training subset used by tests were in scope. No holdout, tuning, new dependency or competitive run. Risk and impact by call path follow.

| Scope | Evidence |
|---|---|
| High · local score and comparison | [14 focused tests](../tools/tests/test_s2q_scoring.py) passed. Rational cyclic areas at five offsets through 10¹², both windings, concavity, mixed quantities, nonconsecutive IDs, duplicate and incomplete penalties, empty output, both signs at 0.0099999999, 0.01 and 0.0100000001, cumulative and cancelling changes. |
| High · independent geometry | [26 comparisons](../runs/s2-q-20261218/qualification3/results.json) passed, comprising 13 contacts, nine gap probes and four score controls. [S2](../runs/s2-q-20261218/capacity/results.json) passed 19 cases and 57 reader outcomes. Expected disagreement is explicit above. |
| Existing local consumers | [115 Python passes](../runs/s2-q-20261218/pytest.log), including the 14. The existing 369-case differential gave 272 agreements, 85 stricter native gaps and 12 stricter native bounds, zero unexplained differences. Its coverage is distinct from the added endpoint test. [29 C# passes](../runs/s2-q-20261218/dotnet.log), filtered geometry, validation, exact fit and cancellation. |
| Native and S1 | [51925 native checks](../runs/s2-q-20261218/native.log), zero failures. [Publication faults and contention](../runs/s2-q-20261218/publication.log) passed. Watchdog children on replacement success and injected failure returned 0 and 2, Python independently recovered n = 2 and n = 1 respectively. |
| Preserved research | [696 L0 checks](../runs/s2-q-20261218/l0.log) and [3184 M1 assertions](../runs/s2-q-20261218/motif.log) passed in isolated targets. No historical launch repeated. |

The working evidence root is `runs/s2-q-20261218`. The [build and test record](../runs/s2-q-20261218/commands.md) gives isolation, commands and filters. For a repeat of only the new checks from the repository root with the existing isolated build, use a fresh output directory.

```powershell
$s = 'runs/s2-q-20261218'
python -B -m pytest tools/tests/test_s2q_scoring.py -q -p no:cacheprovider
python -B solver/tests/check_s2q.py --out "$s/fresh-contact" --probe "$s/obj/test_s2q_boundary.exe" --native "$s/src/build/nest.exe" --csharp experiments/csharp/src/bin/Release/net8.0/Nesting.dll --before "$s/before/tools" --capacity "$s/capacity"
```

## 6. Provenance, preservation and review gates

[Start](../runs/s2-q-20261218/start.json) to [end](../runs/s2-q-20261218/end.json) on QTest1. HEAD and local upstream `a53b9ef1acd19418a3c68e83a105fc8a6bf0fd70`, unchanged staged index SHA-256 `a0dcb76b747753ad4f6c79d418d5196941c783c80780efe6f979ac5d528c6ce7`. Pending paths 28 → 34. The two local Python modules, three new tests, this report and dated appendices to S2, plan, history, filemap and AI usage constitute the entire 11-file delta from entry. No solver production code, C#, release packaging or research algorithms changed. Use the review patch and saved before-images only for an authorized rollback, preserving unrelated and earlier pending edits.

| Identity | SHA-256 |
|---|---|
| Original Python checker | `e5afa2b99c829dafa346cb842332ac4903a30ef11c037b1afb9f79581efb2fc0` |
| Corrected local checker | `20d23fce92fa0ca7c47e9909198beaf69347688a69aea9d8b620e2df8bd9a2ad` |
| Original bench | `dde3ee308fbd35231a92c4801ca447c3162a2561699e6c40f920cdad253fa821` |
| Corrected local bench | `6d588f2dc1337fb704c355b9d141ce832e269c52effc147253c29b67d06d934a` |
| Verification CLI only | `fe19bac69bb9e205486ee21f5aadb45217439b58cf25b4535564f49e1d5a7e3f` |
| C# Nesting.dll | `24affcec8d5dc00a8717e09eb7e0e17a97c2b47b80458e63544c67d2163043b9` |
| S2-Q results | `1895e6883e3d05f24af469d34427a31c2758e79db6468e32fc531f81e33e8c93` |

The original B0 protocol, B1 evidence archive, B-Main artifacts and S1/S2 archives remain preserved. Of 61 B0 pins, seven live paths already differed at entry. The local checker is the eighth. This checkout cannot stand in for that historical freeze. Preserve original scores, negative results and U feasibility findings without reassignment or promotion.

| Issue | Classification and decision |
|---|---|
| Translated local WA and strict reported comparison | **Resolved and verified** within the tested numeric domain. Newly scored comparisons need a new version identity. |
| Native margins, exact-fit misses and proxy exclusions | **Accepted conservative limitation** for a matched unchanged development control. Record misses. No completeness or release claim. |
| Exact 0.999999 split, very large coordinate parsing and fine score rounding | **Unresolved but nonblocking for a narrowly defined development reference** when all retained outputs pass the independent checks and original-token scoring resolves the result. |
| Missing rows, mixed scorer versions, unexplained reader split, result within arithmetic uncertainty, ambiguous timeout or S1 failure accounting | **Blocking reliable benchmark accounting** if encountered. Preserve every row and applicable penalty, suspend comparisons and investigate. Never select the favorable reader or silently drop a case. |
| Organizer implementation and timing equivalence, unqualified release package and unsupported platforms | **Blocking competition qualification**. Organizer owns grader answers. Release engineering owns Windows DLL packaging, clean deployment and any claimed additional platform checks. These were not run here. S1 remains limited to its tested failure model. |

**Next bounded checkpoint proposed to the architecture reviewer** — matched development-reference preparation only. Require an explicit decision on the unchanged contact limitation before fixing a baseline. Pin source including pending changes, executable and dependencies, hardware, input manifest, arms, budgets, seeds, workers, order, deadlines, exit and penalty handling, raw timing, evidence and both scorer versions. Check the prospective accounting against synthetic controls and obtain separate execution approval. A later production boundary fix would require a newly matched control. No release test, organizer equivalence, reference creation, benchmark or U2 work is authorized by this report.

U2 remains the preferred later proposal with eight ordinary and eight original-index U slots and the previously verified ordering. M/O remain closed, U1 rejected, U3/M2/D3-B deferred. No new quality or promotion conclusion.

Suggested Conventional Commit subject if separately authorized — `fix(tools): stabilize local nesting scores and qualify boundary cases`.
