# IT Hackathon 2026 — agent notes

Workspace for IU (ĐHQG-HCM) IT Hackathon 2026, round 1: **2D irregular nesting / fabric marker making**.

Contest docs (Downloads, not in repo): đề thi `02`, thể lệ `03`, hồ sơ `01`. Official pack: https://bit.ly/TaiLieuITHackathon2026
Checker / SVG demo: https://it-hackathon-2026.vercel.app/
Training inputs (copied locally): `dataset/train/set_000000.json` … `set_000999.json` (1000 files). Upstream: https://github.com/miqua2308/ITHackathon.git

Vendor nest engine (cloned here, **do not edit in `%TEMP%`**):

- Path: `u-nesting/` (own git remote; parent repo does not track its `.git`)
- Upstream: https://github.com/iyulab/u-nesting.git (also `iyulab/U-Nesting`)
- Version in tree: workspace **0.30.0**, MIT, Rust 1.89+
- Role: **library** for 2D nesting (NFP, GA/BRKGA, GDRR, ALNS, SA, BLF) + C FFI / Python / WASM. Domain-agnostic — contest rules (no flip, g=1 mm, complete sets, JSON I/O, 2 min/file) live in **our** wrapper, not upstream.
- Update: `git -C u-nesting pull`
- Do not fork contest-specific hacks into `u-nesting/` if they belong in a sibling crate/app; keep upstream pullable.

## Goal

Place as many **complete garment sets** as possible on one rectangle **L=6000 × W=1500 mm**. Maximize `n` (equiv. minimize waste `WA = L*W − n * A_set`). Tie if `|ΔWA| < 0.01 mm²` then faster runtime wins.

Invalid layout or **> 2 minutes per set** → `n = 0`, `WA = L*W`. One constraint violation invalidates the whole file.

## Geometry (must match checker)

- Rigid motion only: **rotate** any θ ∈ [0, 2π), **translate**. **No flip**.
- Pieces fully inside `[0,L]×[0,W]`; touching fabric edge OK.
- Pairwise Euclidean gap **g = 1 mm** (not vs fabric edge). Touching/overlap = distance 0 = fail. Nested in a concavity OK if gap ≥ 1 mm.
- Incomplete sets forbidden. Same `set_id` must have every piece type with exact `quantity`.
- Coords: origin bottom-left, **y up**, CCW vertices. Print ≥ 9 decimal places. Checker ε = 1e-6 mm.
- Circles (if present): submit `center` only, not a polygon approximation.

Do **not** trust bitmap packing at 1 mm/px for the 1 mm gap. Final check must be vector (e.g. Shapely). SVG y-axis is inverted vs the spec.

Forbidden at runtime: network; identifying tests by filename/hash to emit canned layouts. Layout must be computed from the JSON.

## I/O

Input:

```json
{"L": 6000, "W": 1500, "pieces": [
  {"id": "R1", "quantity": 2, "vertices": [[0,0],[60,0],[60,80],[0,80]]},
  {"id": "C1", "quantity": 1, "radius": 50}
]}
```

Output:

```json
{"placements": [
  {"set_id": 1, "piece_id": "R1", "vertices": [[0,0],[60,0],[60,80],[0,80]]},
  {"set_id": 1, "piece_id": "C1", "center": [260, 50]}
]}
```

`vertices` order must match input (rigid image of the same polygon). Empty `placements` is valid (`n=0`).

Train set: 6–16 types, 8–40 pieces/set, simple polygons ~52–75 verts, each piece fits in a 583 mm diameter disk (always rotatable within W). Hidden tests may differ.

## Contest calendar (VN)

- Register + round-1 proposal: **by 2026-12-20 23:59**. Form on CSE IU fanpage only.
- Round 1 judged **2026-12-21**; max **10 teams** to finals.
- Finals on-site 24+h: **2026-12-26 09:00 – 2026-12-27 11:00**. Final product **must extend** round-1 solver. New git repo after problem drop; commit ~every 2h; tag at deadline.
- Pitch 5 min + 3 min Q&A 27 Dec 13:00.
- Team 3–5 people. AI tools allowed if declared. Pre-existing own code only if public before opening and declared (does not score creativity/tech).

Round-1 scoring for the **algorithm** is WA (then time). Finals scoring is a 100-pt rubric (tech/AI 25, creativity 20, feasibility 20, demo 15, pitch 10, responsible AI 10) — keep a demo path in mind (viz, UX) but round 1 is packing quality.

## How to work in this repo

- Put solver, checker helpers, and viz in this repo (`it-hackathon/`), not under `%TEMP%`.
- `dataset/` is large (~10 MB JSON); do not rewrite those files.
- `u-nesting/` is the upstream clone; treat as vendor. Our adapter (JSON in/out, set copies, 1 mm offset, no-flip) sits **outside** that folder unless a patch is unavoidable.
- Minimum code; no speculative framework. Prefer a correct slow packer + local search over an unused architecture.
- Never invent commands that are not in the tree. When a CLI exists, document it in this file.

## Style

- Surgical diffs. Match existing style.
- State assumptions; if the spec and code disagree, the spec (đề + checker) wins.
- User often works in Vietnamese; keep user-facing contest text Vietnamese, code/identifiers English.

## Source check (2026-12-13)

Rules Article 8 explicitly schedules shortlist publication for **22/12/2026**, not 23/12; all dates are provisional. Registration includes the proposal under Article 7.2. Source excerpts and limitations: `docs/proposal/submission-basis.md`.
