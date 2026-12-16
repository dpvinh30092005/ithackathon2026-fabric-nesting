"""Convert ESICUP strip-packing instances (sparrow JSON format) into the contest input format.

Usage:
    python tools/esicup_convert.py [--src data/external/esicup] [--out data/external/esicup_contest]

Held-out benchmark only (checks that solver changes generalise beyond the organisers' samples);
never used for training or tuning. Source: github.com/JeroenGar/sparrow, data/input (MIT
licence for the repository); the instances are the public ESICUP nesting datasets (albano,
dagli, mao, marques, shirts, swim, trousers, ...) plus the sparrow author's gardeyn* sets.

Raw format: {"name", "strip_height", "items": [{"id", "demand", "orientation", "shape":
{"type": "simple_polygon", "data": [[x, y], ...]}}]}. strip_height is the fixed strip side.

Conversion (deterministic, no randomness):
  * uniform scale s = 1500 / strip_height, so the strip width maps to W = 1500 mm; L = 6000
    (every training file uses L = 6000, W = 1500);
  * one set = the instance's full demand: one contest piece per item type, "id" "piece<k>",
    "quantity" = demand (the way training files express a set);
  * the raw orientation constraints are dropped (the contest allows any rotation);
  * vertices: closing duplicate and repeated consecutive points dropped, translated so that
    min x = min y = 0, rounded to 6 decimals, made CCW, checked simple/valid with shapely;
  * an instance whose items are identical to another instance's (the *_c continuous-rotation
    twins) is skipped as a duplicate: without orientation constraints it converts to the same
    file;
  * an instance is skipped when some piece fits the sheet at no angle (checked at the
    minimum-width rotation from the convex hull, every hull-edge angle and a 0.05 deg grid);
  * output file: <out>/set_<name>.json (the set_ prefix lets tools/bench.py --all pick it up);
  * expected sets at 80 % density: floor(0.8 * L * W / A_set). When it is < 1 an extra
    variant with L x 2 (or x 3 if x 2 is still < 1) is written as <name>_L2 / <name>_L3.

Statement limits (<= 30 types, <= 40 pieces per set, <= 256 vertices) are NOT enforced: the
shapes are kept as published. The printed table flags files that exceed them.
"""
from __future__ import annotations

import argparse
import glob
import json
import math
import os
import sys

import numpy as np
from shapely.geometry import LinearRing, Polygon

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_SRC = os.path.join(ROOT, "data", "external", "esicup")
DEFAULT_OUT = os.path.join(ROOT, "data", "external", "esicup_contest")

L_DEFAULT = 6000
W_TARGET = 1500
DECIMALS = 6
DENSITY = 0.80
GRID_DEG = 0.05
LIMIT_TYPES, LIMIT_PIECES, LIMIT_VERTS = 30, 40, 256


# ----------------------------------------------------------------------------- geometry
def shoelace(pts) -> float:
    P = np.asarray(pts, dtype=float)
    x, y = P[:, 0], P[:, 1]
    return 0.5 * float(np.dot(x, np.roll(y, -1)) - np.dot(np.roll(x, -1), y))


def _dedupe(pts):
    out = []
    for p in pts:
        if not out or p != out[-1]:
            out.append(p)
    while len(out) > 1 and out[0] == out[-1]:
        out.pop()
    return out


def fmt_num(v: float) -> str:
    s = f"{v:.{DECIMALS}f}".rstrip("0")
    if s.endswith("."):
        s += "0"
    if s in ("-0.0", "-0"):
        s = "0.0"
    return s


def normalise_shape(raw_pts, scale: float):
    """Scale, translate to the origin, round, CCW. Returns list of (x, y) floats."""
    pts = _dedupe([(float(x), float(y)) for x, y in raw_pts])
    P = np.asarray(pts, dtype=float) * scale
    P -= P.min(axis=0)
    r = _dedupe([(float(fmt_num(x)), float(fmt_num(y))) for x, y in P])
    if shoelace(r) < 0:
        r.reverse()
    if len(r) < 3:
        raise ValueError("fewer than 3 vertices after rounding")
    if not (LinearRing(r).is_simple and Polygon(r).is_valid and Polygon(r).area > 0):
        raise ValueError("polygon not simple/valid after rounding")
    return r


def fit_info(pts, L: float, W: float):
    """(fits, min_width, length_at_min_width). Fits if some angle puts the piece in L x W."""
    H = np.asarray(Polygon(pts).convex_hull.exterior.coords[:-1], dtype=float)
    edges = np.roll(H, -1, axis=0) - H
    edge_angles = -np.arctan2(edges[:, 1], edges[:, 0])  # rotate each hull edge onto the x axis
    grid = np.deg2rad(np.arange(0.0, 180.0, GRID_DEG))
    ang = np.concatenate([edge_angles, grid])
    c, s = np.cos(ang)[:, None], np.sin(ang)[:, None]
    X = c * H[:, 0] - s * H[:, 1]
    Y = s * H[:, 0] + c * H[:, 1]
    ext_x = X.max(axis=1) - X.min(axis=1)
    ext_y = Y.max(axis=1) - Y.min(axis=1)
    # minimum width (rotating calipers: attained at a hull-edge angle, as the y extent)
    k = int(np.argmin(ext_y[: len(edge_angles)]))
    min_w, len_at = float(ext_y[k]), float(ext_x[k])
    fits = bool(np.any(((ext_x <= L) & (ext_y <= W)) | ((ext_y <= L) & (ext_x <= W))))
    return fits, min_w, len_at


# ----------------------------------------------------------------------------- convert
def load_raw(path: str) -> dict:
    with open(path, encoding="utf-8") as f:
        d = json.load(f)
    for key in ("name", "strip_height", "items"):
        if key not in d:
            raise ValueError(f"{path}: missing {key!r}")
    for it in d["items"]:
        if it["shape"]["type"] != "simple_polygon":
            raise ValueError(f"{path}: unsupported shape type {it['shape']['type']!r}")
    return d


def items_key(d: dict):
    """Geometry + demand of an instance, ignoring orientation constraints and name."""
    return (float(d["strip_height"]),
            tuple((int(it["demand"]), tuple(tuple(map(float, p)) for p in it["shape"]["data"]))
                  for it in sorted(d["items"], key=lambda it: it["id"])))


def convert(d: dict, L: int = L_DEFAULT, W: int = W_TARGET) -> dict:
    """Return {"pieces", "a_set", "n_pieces", "n_types", "max_verts", "fits", "bad"}."""
    scale = W / float(d["strip_height"])
    pieces, a_set, bad = [], 0.0, []
    for it in sorted(d["items"], key=lambda it: it["id"]):
        pts = normalise_shape(it["shape"]["data"], scale)
        pid = f"piece{it['id']}"
        q = int(it["demand"])
        ok, min_w, len_at = fit_info(pts, L, W)
        if not ok:
            bad.append(f"{pid}: min width {min_w:.1f} (length {len_at:.1f}) vs sheet {L}x{W}")
        pieces.append({"id": pid, "quantity": q, "vertices": pts})
        a_set += q * shoelace(pts)
    return {
        "pieces": pieces,
        "a_set": a_set,
        "n_pieces": sum(p["quantity"] for p in pieces),
        "n_types": len(pieces),
        "max_verts": max(len(p["vertices"]) for p in pieces),
        "fits": not bad,
        "bad": bad,
    }


def dumps_instance(L: int, W: int, pieces) -> str:
    """Contest input text in the training files' layout (one piece per line)."""
    lines = []
    for p in pieces:
        verts = ",".join(f"[{fmt_num(x)},{fmt_num(y)}]" for x, y in p["vertices"])
        lines.append(f'{{"id":"{p["id"]}","quantity":{p["quantity"]},"vertices":[{verts}]}}')
    return f'{{"L":{L},"W":{W},"pieces":[\n' + ",\n".join(lines) + "\n]}\n"


def expected_sets(L: float, W: float, a_set: float) -> int:
    return int(math.floor(DENSITY * L * W / a_set))


def run(src: str, out: str, L: int = L_DEFAULT, W: int = W_TARGET, verbose: bool = True):
    """Convert every *.json in src. Returns (written rows, skipped [(name, reason)])."""
    os.makedirs(out, exist_ok=True)
    files = sorted(glob.glob(os.path.join(src, "*.json")))
    raws = [(os.path.splitext(os.path.basename(f))[0], load_raw(f)) for f in files]
    seen: dict = {}
    rows, skipped = [], []
    # base names first so that the *_c twin is the one reported as the duplicate
    for stem, d in sorted(raws, key=lambda t: (t[0].endswith("_c"), t[0])):
        key = items_key(d)
        if key in seen:
            skipped.append((stem, f"duplicate of {seen[key]} (same items; orientation constraints dropped)"))
            continue
        seen[key] = stem
        c = convert(d, L, W)
        if not c["fits"]:
            skipped.append((stem, "piece fits the sheet at no angle: " + "; ".join(c["bad"])))
            continue
        variants = [(stem, L)]
        if expected_sets(L, W, c["a_set"]) < 1:
            for k in (2, 3):
                if expected_sets(k * L, W, c["a_set"]) >= 1 or k == 3:
                    variants.append((f"{stem}_L{k}", k * L))
                    break
        for name, LL in variants:
            path = os.path.join(out, f"set_{name}.json")  # set_ prefix: tools/bench.py --all
            with open(path, "w", encoding="utf-8", newline="\n") as f:
                f.write(dumps_instance(LL, W, c["pieces"]))
            flags = []
            if c["n_types"] > LIMIT_TYPES:
                flags.append(f"types>{LIMIT_TYPES}")
            if c["n_pieces"] > LIMIT_PIECES:
                flags.append(f"pieces>{LIMIT_PIECES}")
            if c["max_verts"] > LIMIT_VERTS:
                flags.append(f"verts>{LIMIT_VERTS}")
            rows.append({"name": name, "path": path, "L": LL, "W": W, "types": c["n_types"],
                         "pieces": c["n_pieces"], "max_verts": c["max_verts"],
                         "a_set": c["a_set"], "n80": expected_sets(LL, W, c["a_set"]),
                         "flags": flags})
    rows.sort(key=lambda r: r["name"])
    if verbose:
        print(f"{'file':<16}{'L':>6}{'types':>6}{'pcs/set':>8}{'maxV':>6}{'A_set mm2':>14}"
              f"{'n@80%':>7}  flags")
        for r in rows:
            print(f"{r['name']:<16}{r['L']:>6}{r['types']:>6}{r['pieces']:>8}{r['max_verts']:>6}"
                  f"{r['a_set']:>14.0f}{r['n80']:>7}  {','.join(r['flags'])}")
        print(f"\nwrote {len(rows)} files to {out}")
        for name, why in skipped:
            print(f"skipped {name}: {why}")
    return rows, skipped


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Convert sparrow/ESICUP instances to contest inputs.")
    ap.add_argument("--src", default=DEFAULT_SRC)
    ap.add_argument("--out", default=DEFAULT_OUT)
    a = ap.parse_args(argv)
    if not os.path.isdir(a.src):
        print(f"source dir not found: {a.src}", file=sys.stderr)
        return 2
    run(a.src, a.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
