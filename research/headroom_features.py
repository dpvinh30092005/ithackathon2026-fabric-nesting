"""ALGO §14.15: generic statement features and offset areas per input file (input to the other
headroom_* scripts).

Usage: python research/headroom_features.py [--data data/raw/train] [--out research/headroom_features.csv]
       [--procs 4]

Per file (statement features only, nothing from solver output):
  L, W, n_types, pieces (per set), max_verts, mean_verts, A_set, aset_lw = A_set / (L*W),
  maxpiece_lw / meanpiece_lw = largest / mean piece area over L*W, aspect = mean MBR long/short side
  (per piece copy), convexity = area-weighted area / hull area, maxlen_w = longest MBR side / W,
  rect_share = area share of pieces with area / MBR area >= 0.95, axis_share = share of pieces whose
  longest edge is within 1 deg of an axis,
  and per set: perim, a_round = sum q * area(round 0.5 mm buffer, 64 segments per quarter; inscribed
  arcs, so <= the exact offset area by < 1e-5 relative), a_steiner = A + 0.5 * perimeter + pi/4 per
  piece (exact for convex pieces, an over-estimate at reflex corners), a_miter = sum q * area(Clipper
  miter offset 0.501 mm, miter limit 2) = the solver's colShape before simplification.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import os
import sys
from multiprocessing import Pool

import numpy as np
from shapely.geometry import Point, Polygon

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from geom import inflate  # noqa: E402  (pyclipper miter offset, same joins as the solver)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KEYS = ["file", "L", "W", "n_types", "pieces", "max_verts", "mean_verts", "A_set", "aset_lw", "maxpiece_lw",
        "meanpiece_lw", "aspect", "convexity", "maxlen_w", "rect_share", "axis_share", "perim", "a_round",
        "a_steiner", "a_miter"]


def piece_poly(p: dict):
    """(shapely polygon, vertex array or None for a circle)."""
    if "vertices" in p:
        return Polygon(p["vertices"]), np.asarray(p["vertices"], float)
    return Point(0.0, 0.0).buffer(float(p["radius"]), quad_segs=256), None


def file_features(path: str) -> dict:
    d = json.load(open(path))
    L, W = float(d["L"]), float(d["W"])
    A = per = a_round = a_st = a_mit = 0.0
    nverts, areas, asp, hull_w, rect_a, axis_n, maxlen = [], [], [], 0.0, 0.0, 0, 0.0
    npieces = 0
    for p in d["pieces"]:
        q = int(p["quantity"])
        P, v = piece_poly(p)
        a = P.area
        npieces += q
        A += q * a
        per += q * P.length
        a_round += q * P.buffer(0.5, quad_segs=64).area
        a_st += q * (a + 0.5 * P.length + math.pi * 0.25)
        if v is not None:
            a_mit += q * Polygon(inflate(v, 0.501)).area
            nverts.append(len(v))
            ex = [(v[(i + 1) % len(v)] - v[i]) for i in range(len(v))]
            le = max(ex, key=lambda e: e[0] ** 2 + e[1] ** 2)
            ang = math.degrees(math.atan2(le[1], le[0])) % 90.0
            axis_n += q * (min(ang, 90.0 - ang) <= 1.0)
        else:
            a_mit += q * math.pi * (p["radius"] + 0.501) ** 2
            nverts.append(0)
        mrr = P.minimum_rotated_rectangle
        xs, ys = mrr.exterior.xy
        s1 = math.hypot(xs[1] - xs[0], ys[1] - ys[0])
        s2 = math.hypot(xs[2] - xs[1], ys[2] - ys[1])
        lo, hi = min(s1, s2), max(s1, s2)
        maxlen = max(maxlen, hi)
        asp += [hi / max(lo, 1e-9)] * q
        areas += [a] * q
        hull_w += q * P.convex_hull.area
        if a / max(mrr.area, 1e-9) >= 0.95:
            rect_a += q * a
    return {
        "file": os.path.basename(path), "L": L, "W": W, "n_types": len(d["pieces"]), "pieces": npieces,
        "max_verts": max(nverts), "mean_verts": float(np.mean(nverts)), "A_set": A, "aset_lw": A / (L * W),
        "maxpiece_lw": max(areas) / (L * W), "meanpiece_lw": float(np.mean(areas)) / (L * W),
        "aspect": float(np.mean(asp)), "convexity": A / hull_w, "maxlen_w": maxlen / W, "rect_share": rect_a / A,
        "axis_share": axis_n / npieces, "perim": per, "a_round": a_round, "a_steiner": a_st, "a_miter": a_mit,
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=os.path.join(ROOT, "data", "raw", "train"))
    ap.add_argument("--out", default=os.path.join(ROOT, "research", "headroom_features.csv"))
    ap.add_argument("--procs", type=int, default=4)
    a = ap.parse_args()
    files = sorted(os.path.join(a.data, f) for f in os.listdir(a.data) if f.endswith(".json"))
    with Pool(a.procs) as pool:
        rows = pool.map(file_features, files, chunksize=8)
    with open(a.out, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=KEYS)
        w.writeheader()
        w.writerows(rows)
    print(len(rows), "files ->", a.out)


if __name__ == "__main__":
    main()
