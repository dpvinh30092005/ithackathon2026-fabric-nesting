# Fabric nesting solver — IT Hackathon 2026 (qualifier)

Continued experiments in the `Thuật toán` bundle: [NFP contact results and commands](docs/ROUND2_TRAINING.md).
The candidate is `--variants 32 --param startSort=1 --param contactSamples=2` using `build/nest_contact.exe`.

On 2026-12-14, **800 paired cases completed**: the frozen original leader binary and NFP contact ran simultaneously on identical JSON (`400` train, `400` holdout). Results are in `D:\Hackathon\leader_contact_20261214\runs_paired`; see [LEADER_VS_CONTACT_20261214.md](docs/LEADER_VS_CONTACT_20261214.md).
The original binary cannot consume the Vietnamese workspace path, so both executables used byte-identical JSONs from a verified ASCII-only staging folder. A failed Unicode-path attempt was quarantined and excluded.

Places as many complete sets of polygon/circle pieces as possible on a 6000 × 1500 mm sheet,
with free rotation, no flipping and a 1 mm gap between every pair of pieces.
C++17 core solver plus Python tooling (checker, benchmark, visualisation).

Leader's original benchmark on the 1000 training files: 100 % valid, mean n = 18.37 sets, mean n/ub_gap = 0.826,
≤ 58 s per file — see [docs/results.md](docs/results.md).

## Build

Requirements: CMake ≥ 3.16, a C++17 compiler (tested with MinGW g++ 15.2 + Ninja on Windows 11).

```powershell
powershell -File scripts/build.ps1          # uses the MinGW/CMake/Ninja bundled with CLion (path set in the script)
```

Any other toolchain:

```sh
cmake -S . -B build/cmake -DCMAKE_BUILD_TYPE=Release
cmake --build build/cmake
```

Output: `build/nest.exe`, `build/nest_tests.exe`. With MinGW, keep `libwinpthread-1.dll` next to `nest.exe` (the build copies it).

## Run

```sh
build/nest.exe <input.json> <output.json> [--time S] [--seed K] [--threads T]
```

- `--time` (default 60 s): wall-clock budget; the output file always holds the last validated layout.
- `--threads` (default: hardware threads, max 16); `--threads 1 --iters N --seed K` gives byte-identical output.
- `--phase1-only`: constructive placement only (a few seconds).
- `build/nest.exe --validate <input.json> <layout.json>`: run the internal validator.

## Check, test, benchmark (Python 3.11)

```sh
pip install -r tools/requirements.txt
python tools/checker.py <input.json> <output.json>        # contest rules: valid?, n, WA
python -m pytest tools/tests                               # Python tests
build/nest_tests.exe                                       # C++ tests
python tools/bench.py --sample 50                          # many files in parallel, CSV in runs/
python tools/viz.py <input.json> <output.json> -o out.svg  # draw a layout
```

The training data goes in `data/raw/train/` (not in the repo).

## Experiments on this machine (2026-12-12)

The 1000 official training inputs are now in `data/raw/train/`. A portable toolchain and Python
packages are in `../setup/`. Build without CLion/CMake using `./scripts/build-portable.ps1`.
See [the experiment report](docs/EXPERIMENTS_20261212.md) for measured results and limitations.

The candidate `--order-jitter 0.35` adds seeded type-priority diversification to the original
NFP-BLF portfolio, followed by the existing strip-shrink/GLS search. `0` keeps the original
search. `--variants N` changes the portfolio size (default 16).

```powershell
# One fresh solve, within the contest's 120-second limit:
build/nest.exe data/raw/train/set_000000.json out.json --time 120 --threads 16 --order-jitter 0.35
# Offline only: validate and retain out.json, then try another seed; never overwrite it with fewer sets:
build/nest.exe data/raw/train/set_000000.json out.json --time 120 --threads 16 --order-jitter 0.35 --seed 2 --resume
# Compare five generic heuristics on a fixed 50-file tuning sample:
./scripts/train.ps1
# Independently evaluate the selected configuration on 50 disjoint holdout files:
./scripts/train.ps1 -Group holdout -Configs baseline,jitter035
```

`train.ps1` uses 4 processes × 4 solver threads by default on this 16-thread machine. Every output
is checked with `tools/checker.py`. `-Output <existing-directory>` resumes interrupted experiments
only when executable, inputs and flags match. Each directory contains CSV results, logs, a ranking
by total WA, and an offline `best/` archive. That archive is never a solver input or a contest
submission; submit a fresh layout computed from the supplied input. No network is used during solving.

## Documentation

- [docs/MULTISIZE_DATASET_20261213.md](docs/MULTISIZE_DATASET_20261213.md) — generated leader-schema JSON with unchanged piece geometry and an explicit train/holdout dimension split
- [runs/multisize_20261213/](runs/multisize_20261213/) — multi-size screen results; these inputs are synthetic cloth-size augmentations, not official new tests

- [docs/SPEC.md](docs/SPEC.md) — problem and architecture (Vietnamese)
- [docs/ALGO.md](docs/ALGO.md) — algorithm: safe offset for the gap, NFP bottom-left-fill portfolio, strip-shrink + guided local search
- [docs/results.md](docs/results.md) — benchmark on 1000 files
- [filemap.md](filemap.md) — file index

## Third-party code and AI use

- Clipper2 (Boost Software License) and nlohmann/json (MIT), vendored in `solver/third_party/` — see [THIRD_PARTY.md](THIRD_PARTY.md). The placement algorithm is our own; no nesting engine is used.
- AI coding assistants were used and are declared in [docs/AI_USAGE.md](docs/AI_USAGE.md).
