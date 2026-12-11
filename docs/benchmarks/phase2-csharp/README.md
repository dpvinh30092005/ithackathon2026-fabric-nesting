# C1 — C# construction baseline

C1 is the Release build measured in `runs/20261211-232418_phase2-C1/` on branch `QTest1`. The checkout was based on C++ reference commit `fd5ae2647698e876e6db535065989b3f5433c83e`. The C# sources are part of this review checkpoint.

| Pinned 30 inputs | C1 | C++ construction (B0) |
|---|---:|---:|
| Total WA (mm²), lower is better | 67,001,015.78 | 62,886,351.18 |
| Complete sets | 531 | 543 |
| Mean whole-process time (s) | 9.21 | 10.65 |
| Maximum whole-process time (s) | 12.388 | 12.73 |
| Repository checker accepted | 30/30 | 30/30 |

**Local correctness and runtime gates passed.** The recorded Release suite passed 35/35 tests. The independent vector validator also accepted all 30 C1 layouts. There were zero timeouts. Mean time to the best validated incumbent was 4.77 s.

**The WA target remains unmet.** C1 used 4,114,664.60 mm² more than B0 (+6.54%). **Authoritative checker compatibility remains unresolved.** In the separate public-demo replay, the importer blocked 14 layouts and the demo checker rejected the other 16.

## Reproduce the comparison

The recorded Windows host used an AMD Ryzen 7 7735HS. The build targeted .NET 8 with SDK 8.0.428 and vendored Clipper2 C# 1.5.4. The reference checker environment used Python 3.10.11, NumPy 2.2.6 and Shapely 2.1.2. The runner checked the manifest and all 30 input hashes. The dataset sampling seed was 20261210.

From the repository root in PowerShell, with the preserved archive at `runs/audit-fd5ae264.zip` and the Python checker dependencies available:

```powershell
Push-Location experiments/csharp
dotnet test tests/Nesting.Tests.csproj -c Release
Pop-Location
python -B experiments/csharp/bench/phase2.py
```

The runner uses the full construction portfolio, manifest stride 1, four concurrent processes and two solver threads per process. Its solver arguments are `input.json output.json --time 60 --threads 2 --seed 1`. Construction has a shared 12 s cutoff and the external process timeout is 120 s. B0 and B1 measurements come from the preserved archive. Whole-process timings include startup and output publication. The runner checks the exported layouts after timing. Scheduling and wall-clock cutoffs can affect results across runs.

## Review evidence

- [summary.json](summary.json) contains aggregate scores, timings and counters. [paired.csv](paired.csv) records per-input comparisons against B0 and B1 and both local validator results.
- [demo.json](demo.json) records the separate offline public-demo replay. The replay script and its JavaScript inputs are in the audit archive. [meta.json](meta.json) records the measured solver arguments, hashes and reference provenance. All four files are byte-for-byte copies from the C1 run.
- The audit archive SHA-256 is `9d008a74faccb55314adfe8ef1a945e598afc2993038fcff616f69f811a5b30f`. Supply this archive separately for a fresh checkout. The original run directory holds the measured binary, layouts and logs outside Git.
- The measured `Nesting.dll` SHA-256 is `85ce563496884ac4a4407df1f4ad6894ba8efb66276e6f27fd58176a2883e239`. At freeze time its CodeView identity matched the existing Release portable PDB. All 11 solver source files and seven vendored C# files matched their compiler-recorded SHA-256 checksums.
