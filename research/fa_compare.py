"""ALGO §14.13 (GeoNest-style repair): compare bench runs by total WA, sets and final excess, any data set.

Usage: python research/fa_compare.py <base_run_dir> <run_dir> [<run_dir> ...] [--min-base-n K] [--same-n0]

Like imp_compare.py, but the excess of the first unsolved N (best strip length reached for N = n + 1,
from the solver log) is divided by each file's own L read from the input JSON (the synthetic set has
sheets other than 6000 x 1500), and --min-base-n K keeps only the files where the first run has
n >= K (the synthetic set has files that phase 1 cannot pack at all). --same-n0 keeps only the files
whose phase-1 n (solver_n0) is the same in every run: a phase-2 change cannot affect phase 1, so this
removes phase-1 noise (on high-vertex files phase 1 is time-bound and varies with machine load).
Files are those common to all runs. Excess is averaged over the files that have it in every run.
"""
from __future__ import annotations

import csv
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from imp_logs import parse_log  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load_run(d: str) -> dict:
    if not os.path.isabs(d) and not os.path.exists(d):
        d = os.path.join(ROOT, "runs", d)
    meta = json.load(open(os.path.join(d, "meta.json")))
    argv = meta.get("argv", [])
    data = argv[argv.index("--data") + 1] if "--data" in argv else "data/raw/train"
    if not os.path.isabs(data):
        data = os.path.join(ROOT, data)
    rows = {r["file"]: r for r in csv.DictReader(open(os.path.join(d, "results.csv")))}
    for f, r in rows.items():
        r["_excess"] = float("nan")
        log = os.path.join(d, "out", f[:-5] + ".log")
        if not os.path.exists(log):
            continue
        p = parse_log(log)
        if math.isnan(p["best_len"]):
            continue
        L = json.load(open(os.path.join(data, f)))["L"]
        r["_excess"] = p["best_len"] / L - 1.0
    return {"dir": d, "rows": rows}


def main() -> None:
    args = sys.argv[1:]
    min_n = 0
    same_n0 = "--same-n0" in args
    if same_n0:
        args.remove("--same-n0")
    if "--min-base-n" in args:
        k = args.index("--min-base-n")
        min_n = int(args[k + 1])
        del args[k:k + 2]
    runs = [load_run(d) for d in args]
    common = set(runs[0]["rows"])
    for r in runs[1:]:
        common &= set(r["rows"])
    base = runs[0]["rows"]
    common = sorted(f for f in common if int(base[f]["n"]) >= min_n)
    if same_n0:
        common = [f for f in common if len({r["rows"][f].get("solver_n0") for r in runs}) == 1]
    ex_files = [f for f in common if all(not math.isnan(r["rows"][f]["_excess"]) for r in runs)]
    print(f"{len(common)} common files (base n >= {min_n}{', same n0' if same_n0 else ''}); "
          f"excess over {len(ex_files)} files")
    print(f"{'run':40s} {'total WA':>13s} {'dWA':>11s} {'sets':>5s} {'dn':>4s} {'better':>6s} {'worse':>5s} "
          f"{'excess':>7s} {'invalid':>7s} {'max t':>6s}")
    for run in runs:
        rows = run["rows"]
        tw = sum(float(rows[f]["WA"]) for f in common)
        dw = tw - sum(float(base[f]["WA"]) for f in common)
        tn = sum(int(rows[f]["n"]) for f in common)
        dn = tn - sum(int(base[f]["n"]) for f in common)
        better = [f for f in common if int(rows[f]["n"]) > int(base[f]["n"])]
        worse = [f for f in common if int(rows[f]["n"]) < int(base[f]["n"])]
        ex = [rows[f]["_excess"] for f in ex_files]
        inval = sum(rows[f]["valid"] != "True" for f in common)
        mt = max(float(rows[f]["time_s"]) for f in common)
        name = os.path.basename(run["dir"])
        print(f"{name:40s} {tw:13.5e} {dw:+11.3e} {tn:5d} {dn:+4d} {len(better):6d} {len(worse):5d} "
              f"{(sum(ex) / len(ex) if ex else float('nan')):7.4f} {inval:7d} {mt:6.1f}")
        if run is not runs[0] and (better or worse):
            print("    better: " + " ".join(f[4:-5] for f in better) + " | worse: " + " ".join(f[4:-5] for f in worse))


if __name__ == "__main__":
    main()
