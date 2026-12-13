# Evidence from saved benchmark runs

Generated from saved CSV/meta files, not a fresh solve or checker run. Validity and timeout columns are reported as recorded. SHA-256 binds these input files, not the solver binary or source revision used in the historical runs.

| Run | Files | Total WA (mm²) | Sets | Valid | Timeouts | Max seconds | Better/worse/same vs first |
|---|---:|---:|---:|---:|---:|---:|---|
| 20261213-151723_c0a | 40 | 81416815.190 | 467 | 40 | 0 | 37.602 | 0 / 0 / 40 |
| 20261213-152958_c0b | 40 | 79345381.028 | 471 | 40 | 0 | 37.598 | 5 / 1 / 34 |
| 20261213-154234_c1 | 40 | 79280339.301 | 471 | 40 | 0 | 37.579 | 5 / 1 / 34 |

## Provenance

### 20261213-151723_c0a
- Recorded start: 2026-12-13T15:17:23
- Jobs: 2; solver args: --threads 4 --time 40
- results.csv SHA-256: `50b0f3137eb5be9f27bdfaa5d6b51ee628fd74dbf038f54f95d4a9581a4d4902`
- meta.json SHA-256: `d22e0521975ee54eeee8214c43180fb1f8b9c6049deba265a3347af532c7b425`

### 20261213-152958_c0b
- Recorded start: 2026-12-13T15:29:58
- Jobs: 2; solver args: --threads 4 --time 40
- results.csv SHA-256: `356141c41e02c269628e189256f203a41dd5cc37ae3dd947c2c1aca49e72ab95`
- meta.json SHA-256: `3cf8af6319fecd2592ef6ef8cf470933ca84565f456c81f52e2c2bace4882ac3`

### 20261213-154234_c1
- Recorded start: 2026-12-13T15:42:34
- Jobs: 2; solver args: --threads 4 --time 40 --param compress=1
- results.csv SHA-256: `4a9f9f28e71fba486d11662f01c58bdde20efe2582dfbe525877e174a6c79ef3`
- meta.json SHA-256: `91a1e75ee4b08cafbb6f3daaecd91ea915f331298946312fb6c3d2d09d096e56`

## Interpretation limits
A single candidate run and two baseline runs do not establish statistical significance. A fixed biased sample does not establish hidden-test performance. Compare like-for-like builds and time budgets; retain default-off experiments until repeated measurements support a gain.
