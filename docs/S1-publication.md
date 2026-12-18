# S1 output publication · 18 December 2026

**Ready for independent architecture review on local Windows NTFS.** The incumbent survived the tested failures with identical bytes and counts. This is a correctness checkpoint. Release, S2, corrected reference creation and U2 execution remain outside it.

The Lead approved the specific writer, mutex, error propagation and isolated verification plan under [Implementation Plan v1.5 §6](../AI/decisions_log/12_15/Fabric_Nesting_Implementation_Plan_v1.5.md) and the [General Coding Skill](../AI/skill/General-Coding-Skill-v1.0.md). No conflicting acceptance requirement was found. The solver is a local C++17 CLI. API, database, broker, UI architecture and schema migrations do not apply. The existing UI process and cancellation tests remain relevant to the CLI exit contract.

## Defect and reproduction

The original [main.cpp lines 115–131](../runs/s1-20261218/before/solver/src/main.cpp#L115) opened a predictable sibling with truncation, wrote and closed it, then attempted rename. On any rename error it opened the published path itself with truncation, wrote without checking the final stream state and discarded the staged file. That branch could expose incomplete output, lose the previous valid layout and let a caller record a success despite a failed write. A fixed temporary name could also overwrite a file owned by someone else.

**Observed on C: NTFS.** Two disposable copies of a validated one-set layout were held open with read and write sharing but no delete sharing. This denies replacement while allowing direct writing. Each CLI was given an intentionally absent input so the path stopped before construction.

| CLI | Outcome before any search | SHA-256 of the published file afterwards |
|---|---|---|
| [Pre-S1 executable result](../runs/s1-20261218/before-lock.log) | Rename failed, direct fallback overwrote the one-set layout with an empty layout. Input open then failed, exit 2. | `a29e52b619d1000522c8c890b150e1b3b3bae812fb92990911392690d37c6216` |
| [S1 result](../runs/s1-20261218/s1-lock.log) | Initial replacement reported access denied and exited 2 before reading input. The original one-set file survived unchanged. | `ebc58858cf352795202b67192a2a5e142a9d72203439d4929b670f37a85ebd02` |

[Before hashes](../runs/s1-20261218/before-bytes.log) and [after hashes](../runs/s1-20261218/s1-bytes.log) record both initial and final values. The observed overwrite establishes the failure path. A torn disk write is a risk of that old path, not an event claimed from this probe. A **successful** startup still publishes the empty layout for a new invocation. The solver has no cross-run resume contract.

## Implementation and invariants

1. [io/publication.hpp](../solver/src/io/publication.hpp) and [io/publication.cpp](../solver/src/io/publication.cpp) own checked file publication. The caller supplies the fully serialized byte string. Create a sibling exclusively, using the process ID and an atomic counter, up to 16 collision attempts. Never reclaim an existing name. Check descriptor creation, stream attachment, full byte count, stream state, explicit buffered flush and close. Close even after a failed write or flush. Failed attachment closes the descriptor. A failed close is never retried.
2. Issue one same-directory replacement. No pre-delete, cross-volume copy flag, direct destination stream, backup shuffle or retry after a replacement error. On failure the staged-file owner attempts to unlink only its own name and reports a cleanup error. On success disarm cleanup immediately. The successful replacement is the commit point. Pre-commit exceptions cannot advance the reported count.
3. [Output::writeLocked](../solver/src/main.cpp#L116) serializes, publishes and latches exceptions under the original output mutex. [Initial publication](../solver/src/main.cpp#L272) reports failure and exits 2. [Phase one](../solver/src/main.cpp#L148) retains assignment, validation, drop-and-recheck and the strict improvement predicate. Only after publication do n, n₀ and variant change. [Phase two](../solver/src/main.cpp#L177) retains exact-N validation, no repair and strict improvement. Only after replacement does it set n and return true.
4. [Worker publication](../solver/src/opt/explore.cpp#L395) continues to own the shared incumbent, solvedN and gain log. A publication exception reaches the worker error path without a successful callback. The sticky failure flag survives later success and produces exit 2 on [normal shutdown](../solver/src/main.cpp#L400) or [watchdog shutdown](../solver/src/main.cpp#L125). Invalid candidates, ties and cancellation remain distinct from I/O failures. Unrelated exceptions retain their existing handling.
5. Lock order is unchanged. A producer can stop before submission. Once a publication is under the mutex it finishes or fails before the watchdog takes its snapshot. No new cancellation point between replacement and metadata updates. An external forced process kill may leave a staged sibling. No cleanup sweep runs on a later invocation.

### Platform evidence and limits

Windows uses [_wopen exclusive creation](https://learn.microsoft.com/en-us/cpp/c-runtime-library/reference/open-wopen) and [MoveFileExW](https://learn.microsoft.com/en-us/windows/win32/api/winbase/nf-winbase-movefileexw) with MOVEFILE_REPLACE_EXISTING alone. The same call handles first creation and replacement. [Windows sharing modes](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-createfilew) explain the open-reader test. [ReplaceFileW](https://learn.microsoft.com/en-us/windows/win32/api/winbase/nf-winbase-replacefilew) documents failure states in which the old name may already have moved. This implementation avoids those multi-step semantics.

POSIX uses open with O_CREAT and O_EXCL followed by [rename](https://man7.org/linux/man-pages/man2/rename.2.html). A Linux smoke check in an offline, read-only Debian-based container using temporary memory verified an open reader retained old bytes, reopening returned new bytes, and a failed directory-over-file rename retained the destination. This exercised the OS primitive via Perl. No Linux C++ compiler was available in that container. The POSIX translation unit and complete fixture remain unverified on a native POSIX build.

Scope is a trusted local directory and a single solver owning the destination. External mutation, hostile directory substitution, unsupported filesystems, network shares, unusual path encodings, ACL/attribute preservation and unbounded I/O stalls are outside the evidence. Windows results do not establish atomicity on every provider. Buffered flush and checked close do not establish power-loss durability. No fsync, directory sync or equivalent durability claim. A failed unlink can leave a diagnostic sibling. Unexpected termination and device-level corruption require separate operational handling.

## Regression and fault evidence

All project tests below were run by Codex. The independent reviewer owns acceptance. The [fixture](../solver/tests/test_publication.cpp) includes the CLI implementation in a private translation unit to exercise its real internal publishers. [CMake](../CMakeLists.txt#L58) links the new writer into nest and a separate opt-in test executable. No fault mechanism is exposed to production at runtime. No geometry, tolerances, scoring, BLF, GLS, bounds, seeds or benchmark gates changed.

| Path and risk | Before / required outcome | Observed evidence |
|---|---|---|
| Startup and replacement · HIGH | Direct overwrite risk. Require exclusive ownership and a complete file. | Empty output, one-set replacement and later six-set output passed. Real missing parent, directory target and delete-sharing denial failed safely. A pre-existing sibling survived. |
| Initial, phase one and strict publication · HIGH | Do not expose staged bytes or advance a failed count. | [15 injected failures](../runs/s1-20261218/publication.log) across creation, short write, flush, close and replacement on each path. No file after failed first creation, original one-set bytes and metadata after later failures, no leaked owned siblings. Flush and close faults simulate reported errors. |
| Candidate acceptance · HIGH | Keep validation distinct from I/O. | Strict tie, wrong count and overlap rejected. Phase-one repair to a tie preserved the incumbent. Expected validator diagnostics appear in the fixture log. |
| Workers and cancellation · HIGH | A false success could advance solvedN or overwrite a better file. | A pre-cancelled two-worker improve call produced zero callbacks. Both workers then failed replacement on already-fitting synthetic starts, leaving n=1 and no gains. With the fault removed, one publication advanced to n=2. Eight concurrent submissions ended at six with one winning maximum. No new optimization measurements. |
| Watchdog · HIGH | Exit must see consistent bytes and count. | Synchronized at the replacement boundary. [Success](../runs/s1-20261218/watch-success.json) exited 0 with n=2. [Failure](../runs/s1-20261218/watch-failure.json) exited 2 with n=1. Both preserved n₀=1 and variant 7. Fixture calls the real exit routine in child processes, bypassing the elapsed-time wait. |
| Cleanup and portability · MEDIUM | Never unlink a colliding file. | Selected a different name after collision. Normal and failure paths left no owned siblings. Forced cleanup-denial and power-loss behavior remain untested. |
| Downstream readers · HIGH | Final bytes must be readable with the recorded n. | [21/21 verdicts](../runs/s1-20261218/verdicts.json) across seven saved outputs. S1 native validator, Python checker and independent C# validator agreed on 0, 1, 6, 1, 0, 2 and 1 sets. No official checker claim. |
| Existing solver and tooling · LOW | Preserve established behavior and consumer compatibility. | [51,925 native checks](../runs/s1-20261218/native-full.log), [696 L0 checks](../runs/s1-20261218/l0.log), [3,184 M1 assertions](../runs/s1-20261218/motif-exports.log), [15 focused C# tests](../runs/s1-20261218/dotnet.log) and [101 Python tests](../runs/s1-20261218/pytest-host.log) passed. The 369-case differential had 272 agreements, 85 stricter native gap and 12 stricter bounds results, zero unexpected disagreements. |

The initial isolated native run lacked the existing training fixtures. The complete run supplied only the 20 public training files named in test_main.cpp. The first Python run passed 100/101 because sandboxed Windows tasklist failed to enumerate fake solver processes. The host rerun passed the entire unchanged suite. The C# run used the existing Release test assembly and its validation and cancellation fixtures. The full unrelated C# research suite, organizer checker, optimization benchmarks and holdout were outside this checkpoint.

## Reproduction and build boundary

Use a fresh isolated source copy because the existing CMake project sends default executables to the source tree's build directory. Copy solver, tools, research and CMakeLists.txt and supply the existing native test fixture list. Use Release, Ninja and C++17. Commands below assume a configured compiler environment and unused fixture directory names.

```powershell
cmake -S . -B obj -G Ninja -DCMAKE_BUILD_TYPE=Release
cmake --build obj --target test_publication nest_tests test_lookahead test_motif
./obj/test_publication.exe cases
./obj/test_publication.exe watch-success success
./obj/test_publication.exe watch-failure failure
./build/nest_tests.exe
./obj/test_lookahead.exe
./obj/test_motif.exe motif-exports
cmake --build obj --target nest
python -B -m pytest tools/tests -q -s -p no:cacheprovider
```

The failure watchdog child deliberately exits 2. Validate retained outputs against cases/input.json using the three readers recorded in verdicts.json. The C# test filter was `FullyQualifiedName~ValidationTests|FullyQualifiedName~CancellationKeepsFirstCompleteCheckpoint`. For the sharing probe hold a disposable one-set destination open with FileShare.ReadWrite, run the CLI with a nonexistent input and compare original and final bytes before considering the exit code.

The harness used the preserved GCC 16.2 w64devkit toolchain. The configured CLion location was absent. All four test targets built. The production CLI linked, then the existing [post-build copy](../runs/s1-20261218/build.log) failed because this compiler distribution has no libwinpthread-1.dll. The linked executable ran successfully. [Import inspection](../runs/s1-20261218/imports.log) showed KERNEL32.dll and msvcrt.dll only. No packaging change or successful packaged build is claimed. Recheck with the intended deployment toolchain before reference qualification.

## Identity, preservation and review decision

QTest1, HEAD and local upstream `a53b9ef1acd19418a3c68e83a105fc8a6bf0fd70`, committed placement tree `7bbfd386d795da30749a2f24ad7defdf4401e0ff`. [Starting inventory](../runs/s1-20261218/start.json) and [ending inventory](../runs/s1-20261218/end.json) record each pending path, fingerprints, index identity, prior binaries, B-Main references, B0 lock differences and historical B1 evidence identities. The local runs folder is ignored. No fetch, staging, commit or other Git mutation.

The start had six modified tracked paths and seven untracked files. S1 modifies main.cpp and appends the correctness note to ALGO.md, adds the writer pair, fixture and this report, and extends pre-existing CMake, plan, AI log and filemap edits. All prior M1 and L0 code, the historical catalog, motif report, research results and B-Main artifacts remain intact. The two **live** B0 pin differences are CMakeLists.txt and main.cpp. Their original bytes are saved under [before](../runs/s1-20261218/before/). The historical 61-file lock still describes the prior experiment. Never regenerate it against this checkout. No rollback of unrelated pending edits is required. To withdraw S1, isolate only the documented S1 delta against those before-images, retain the historical binaries and withhold qualification.

| Identity | SHA-256 |
|---|---|
| Starting index entries | `a0dcb76b747753ad4f6c79d418d5196941c783c80780efe6f979ac5d528c6ce7` |
| Original B0 protocol | `ac774eacc88e41a8dd81bb094e473e4d66a51ef129048e878eed1a32a4bf0f1a` |
| Historical B1 archive | `0167bac58d66e4aa2c42ac6573f135d3db8aa475596389d9f673fe8463bcd7f9` |
| Isolated S1 verification CLI | `8f2822f9312943aedd40bb17afa427ad3ebfd8db8b40fa27b5f9ce23f778527f` |
| Focused fixture executable | `fba96a7cdf6c281364b17e2bafbea425665eb4384c499ea2105d229c537a3f57` |

**Decision requested.** Review S1 for the tested local filesystem and failure model. The verification CLI is a new identity with no benchmark standing. S2 still requires separate proof and review of numerical acceptance, conservative hard bounds, all pruning consumers and exact-fit witnesses. Requalify and assign a new corrected reference only under separate authorization. The accepted [U2 proposal](../research/motif.md#d3-u-p) retains eight ordinary and eight U slots and their original indices. M and O remain closed, U1 rejected, U3/M2/D3-B deferred. No promotion, reference freeze or integration run follows from S1.

Suggested commit text for later authorization only — `fix(io): preserve validated incumbents on publication failure`.
