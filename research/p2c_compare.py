"""Phase-2 compression study (docs/ALGO.md §14.17): summarise and compare bench runs.

Usage:
    python research/p2c_compare.py RUN [RUN ...] [--ref RUN] [--data DIR]

RUN is a run directory (runs/<stamp>_<label>) or its label suffix (the newest match). For every run:
total WA, sets, mean excess of the first unsolved N (best phase-2 length / L - 1, from the last
`nest: phase2 N=<n+1> len=...` log line) and a continuous score, the fractional sets
n_c = n + max(0, 1 - delta) with delta = (n + 1)(1 - L / len) (ALGO §14.15: the part of set n + 1 still
outside the sheet). WAc = sum of L*W - n_c * A_set is less noisy than WA (it moves with every shrink,
not only when a set completes). With --ref, each run is compared with the reference over the common
files: dWA, sets gained / lost, dWAc and its paired standard error.
"""
from __future__ import annotations

import argparse
import csv
import glob
import json
import math
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_LEN = re.compile(r"nest: phase2 N=(\d+) len=([0-9.]+)")


def find_run(arg: str) -> str:
    if os.path.isdir(arg):
        return arg
    cands = sorted(glob.glob(os.path.join(ROOT, "runs", "*_" + arg)))
    if not cands:
        raise SystemExit(f"no run dir for {arg}")
    return cands[-1]


def load_run(d: str, data_dirs: list[str]) -> dict:
    rows = {}
    with open(os.path.join(d, "results.csv"), encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            rows[r["file"]] = r
    out = {}
    for fname, r in rows.items():
        n = int(float(r["n"]))
        a_set = float(r["A_set"])
        sheet = float(r["sheet_area"])
        wa = float(r["WA"])
        L = None
        for dd in data_dirs:
            p = os.path.join(dd, fname)
            if os.path.exists(p):
                with open(p, encoding="utf-8") as f:
                    L = float(json.load(f)["L"])
                break
        best = None
        log = os.path.join(d, "out", os.path.splitext(fname)[0] + ".log")
        if os.path.exists(log) and L:
            with open(log, encoding="utf-8", errors="replace") as f:
                for line in f:
                    m = _LEN.search(line)
                    if m and int(m.group(1)) == n + 1:
                        ln = float(m.group(2))
                        best = ln if best is None else min(best, ln)
        exc = best / L - 1.0 if (best and L) else None
        nc = float(n)
        if best and L and n >= 0:
            delta = (n + 1) * (1.0 - L / best)
            nc = n + max(0.0, 1.0 - delta)
        out[fname] = {"n": n, "WA": wa, "A": a_set, "sheet": sheet, "exc": exc, "nc": nc,
                      "WAc": sheet - nc * a_set, "valid": r["valid"] in ("True", "true", "1")}
    return out


def summary(label: str, R: dict) -> str:
    wa = sum(v["WA"] for v in R.values())
    wac = sum(v["WAc"] for v in R.values())
    sets = sum(v["n"] for v in R.values())
    ex = [v["exc"] for v in R.values() if v["exc"] is not None]
    inv = sum(not v["valid"] for v in R.values())
    mex = 100 * sum(ex) / len(ex) if ex else float("nan")
    return (f"{label:<34} files {len(R):4d}  WA {wa / 1e6:10.3f}e6  sets {sets:6d}  WAc {wac / 1e6:10.3f}e6  "
            f"mean excess {mex:5.2f} % ({len(ex)})  invalid {inv}")


def compare(label: str, R: dict, ref: dict) -> str:
    common = sorted(set(R) & set(ref))
    dwa = sum(R[f]["WA"] - ref[f]["WA"] for f in common)
    gained = [f for f in common if R[f]["n"] > ref[f]["n"]]
    lost = [f for f in common if R[f]["n"] < ref[f]["n"]]
    dsets = sum(R[f]["n"] - ref[f]["n"] for f in common)
    d = [R[f]["WAc"] - ref[f]["WAc"] for f in common]
    m = len(d)
    mean = sum(d) / m if m else 0.0
    sd = math.sqrt(sum((x - mean) ** 2 for x in d) / (m - 1)) if m > 1 else 0.0
    se = sd * math.sqrt(m) if m else 0.0   # standard error of the total
    return (f"  vs ref: dWA {dwa / 1e6:+8.3f}e6  sets {dsets:+4d} (gained {len(gained)}, lost {len(lost)})  "
            f"dWAc {sum(d) / 1e6:+8.3f}e6 +- {se / 1e6:.3f}e6 (1 se)")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("runs", nargs="+")
    ap.add_argument("--ref")
    ap.add_argument("--data", action="append", default=[])
    a = ap.parse_args()
    data = a.data or [os.path.join(ROOT, "data", "raw", "train"), os.path.join(ROOT, "data", "synth")]
    ref = load_run(find_run(a.ref), data) if a.ref else None
    if ref is not None:
        print(summary("REF " + os.path.basename(find_run(a.ref)), ref))
    for r in a.runs:
        d = find_run(r)
        R = load_run(d, data)
        print(summary(os.path.basename(d), R))
        if ref is not None:
            print(compare(os.path.basename(d), R, ref))


if __name__ == "__main__":
    main()
