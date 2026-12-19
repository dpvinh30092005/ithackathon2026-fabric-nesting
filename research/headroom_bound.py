"""ALGO §14.15 items 3 and 4: distance to the area bound, the fraction of a set still missing, and
systematic geometric slack of the solver's collision shapes.

Usage: python research/headroom_bound.py [run_label=full1000] [run_label ...]

Needs research/headroom_features.csv (python research/headroom_features.py). Per file of each run:
  n_area   = floor(L*W / A_infl), A_infl = sum q * area(round 0.5 mm offset) (the 1 mm gap shared
             by two pieces); n_ub = floor(L*W / A_set) (no gap);
  len      = best strip length reached for N = n + 1 (last `nest: phase2 N=n+1 len=..` line; the
             phase-1 next0 when phase 2 logged none);
  excess   = len / L - 1;  delta = (n + 1) * (1 - L / len) = the part of set n + 1 that still sticks
             out of the sheet at the density reached for n + 1 (0 = fits, 1 = a whole set);
WA decomposition (per run, summed over files): L*W - n_ub*A_set (floor remainder, out of reach),
(n_ub - n_area)*A_set (the gap's area, out of reach), (n_area - n)*A_set (packing headroom against
a 100 %-dense bound), and the part of it one more set per file is worth, by excess.
Item 4: colShape (miter 0.501 + outward simplification) against the exact 0.5 mm offset, per set and
as strip length at N = n + 1.
"""
from __future__ import annotations

import csv
import json
import math
import os
import statistics as st
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from imp_logs import parse_log  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUNS = os.path.join(ROOT, "runs")
SIMPL_MEAN = 0.00162   # research/results.md §2: mean area added by simplifyOutward at the 0.25 % budget
SIMPL_MAX = 0.0025     # its budget (upper bound)


def find(label: str) -> str:
    hits = [d for d in os.listdir(RUNS) if d.endswith("_" + label)]
    assert len(hits) == 1, hits
    return os.path.join(RUNS, hits[0])


def rows_for(label: str) -> list[dict]:
    d = find(label)
    feats = {r["file"]: r for r in csv.DictReader(open(os.path.join(ROOT, "research", "headroom_features.csv")))}
    out = []
    for r in csv.DictReader(open(os.path.join(d, "results.csv"))):
        f = r["file"]
        ft = feats[f]
        L, W, A = float(ft["L"]), float(ft["W"]), float(ft["A_set"])
        a_inf = float(ft["a_round"])
        n = int(r["n"])
        p = parse_log(os.path.join(d, "out", f[:-5] + ".log"))
        ln, src = p["best_len"], "p2"
        if math.isnan(ln):
            ln, src = (float(r["solver_next0"]), "next0") if n == int(r["solver_n0"]) else (float("nan"), "none")
        ubg = int(r["solver_ub_gap"])
        out.append({"file": f, "L": L, "W": W, "A": A, "a_inf": a_inf, "a_miter": float(ft["a_miter"]), "n": n,
                    "n0": int(r["solver_n0"]), "n_ub": math.floor(L * W / A), "n_area": math.floor(L * W / a_inf),
                    "ub_gap": ubg, "len": ln, "src": src, "WA": float(r["WA"]), "pieces": int(ft["pieces"]),
                    "perim": float(ft["perim"])})
    return out


def q(v, p):
    return float(np.quantile(v, p)) if len(v) else float("nan")


def report(label: str) -> None:
    rows = rows_for(label)
    F = len(rows)
    at_bound = [r for r in rows if r["n"] >= r["ub_gap"]]
    for r in rows:
        if r["n"] >= r["ub_gap"] or math.isnan(r["len"]):
            r["exc"] = r["delta"] = float("nan")
        else:
            r["exc"] = r["len"] / r["L"] - 1.0
            r["delta"] = (r["n"] + 1) * (1.0 - r["L"] / r["len"])
    srcs = {s: sum(r["src"] == s for r in rows) for s in ("p2", "next0", "none")}
    print(f"\n# run {label}: {F} files; n = ub_gap on {len(at_bound)}; len of N = n + 1 from phase-2 log "
          f"{srcs['p2']}, from next0 {srcs['next0']}, missing {srcs['none']}\n")

    tot = sum(r["WA"] for r in rows)
    floor_rem = sum(r["L"] * r["W"] - r["n_ub"] * r["A"] for r in rows)
    gapc = sum((r["n_ub"] - r["n_area"]) * r["A"] for r in rows)
    head = sum((r["n_area"] - r["n"]) * r["A"] for r in rows)
    print("## WA decomposition (1e6 mm^2)\n")
    print("| part | WA | % of total |")
    print("|---|---|---|")
    for name, v in (("floor remainder L*W - n_ub*A_set (no packing can use it)", floor_rem),
                    ("1 mm gap: (n_ub - n_area)*A_set", gapc),
                    ("packing headroom vs a 100 %-dense inflated bound: (n_area - n)*A_set", head),
                    ("total", tot)):
        print(f"| {name} | {v / 1e6:.1f} | {100 * v / tot:.1f} % |")
    gaps = [r["n_area"] - r["n"] for r in rows]
    print(f"\nn_area - n: mean {st.mean(gaps):.2f} sets, median {st.median(gaps):.0f}, max {max(gaps)}; "
          f"n / n_area mean {st.mean(r['n'] / r['n_area'] for r in rows):.4f}; n_area vs solver ub_gap "
          f"((L+1)(W+1)): equal on {sum(r['n_area'] == r['ub_gap'] for r in rows)} files")

    # by A_set quartile
    srt = sorted(rows, key=lambda r: r["A"])
    print("\n## Fraction of set n + 1 still outside the sheet, by A_set quartile\n")
    print("| A_set quartile | files | mean n | n_area - n (mean) | excess of n + 1: p25 / median / p75 | "
          "delta (sets): p25 / median / p75 | delta < 0.25 | 0.25-0.5 | 0.5-1 | >= 1 | WA of one more set where "
          "delta < 0.5 (1e6) |")
    print("|---|---|---|---|---|---|---|---|---|---|---|")
    for k in range(4):
        part = srt[k * F // 4:(k + 1) * F // 4]
        ex = [r["exc"] for r in part if not math.isnan(r["exc"])]
        de = [r["delta"] for r in part if not math.isnan(r["delta"])]
        c = [sum(1 for d in de if lo <= d < hi) for lo, hi in ((-9, .25), (.25, .5), (.5, 1), (1, 99))]
        wa_near = sum(r["A"] for r in part if not math.isnan(r["delta"]) and r["delta"] < 0.5)
        print(f"| Q{k + 1} ({part[0]['A'] / 1e6:.2f}-{part[-1]['A'] / 1e6:.2f} M) | {len(part)} | "
              f"{st.mean(r['n'] for r in part):.1f} | {st.mean(r['n_area'] - r['n'] for r in part):.2f} | "
              f"{100 * q(ex, .25):.1f} / {100 * q(ex, .5):.1f} / {100 * q(ex, .75):.1f} % | "
              f"{q(de, .25):.2f} / {q(de, .5):.2f} / {q(de, .75):.2f} | {c[0]} | {c[1]} | {c[2]} | {c[3]} | "
              f"{wa_near / 1e6:.1f} |")

    # sets gained if every n + 1 strip were compressed by a further x % of L
    print("\n## One more set per file if the N = n + 1 strip were x % shorter\n")
    print("| further compression x | files gaining | WA gain (1e6) | % of total WA | of which top-half A_set |")
    print("|---|---|---|---|---|")
    med_a = st.median(r["A"] for r in rows)
    for x in (0.5, 1, 2, 3, 5, 10):
        g = [r for r in rows if not math.isnan(r["exc"]) and r["exc"] <= x / 100]
        wa = sum(r["A"] for r in g)
        top = sum(r["A"] for r in g if r["A"] > med_a)
        print(f"| {x} % | {len(g)} | {wa / 1e6:.1f} | {100 * wa / tot:.2f} % | {100 * top / max(wa, 1):.0f} % |")

    # density reached for n + 1 vs the area bound
    dens = [(r["n"] + 1) * r["a_inf"] / (r["len"] * r["W"]) for r in rows if not math.isnan(r["exc"])]
    dens_n = [r["n"] * r["a_inf"] / (r["L"] * r["W"]) for r in rows]
    print(f"\nInflated-area density: of the final layout (n sets in L x W) mean {st.mean(dens_n):.4f}; of the best "
          f"N = n + 1 strip (len x W) mean {st.mean(dens):.4f}, p90 {q(dens, .9):.4f}, max {max(dens):.4f}.")

    # item 4: systematic slack of colShape against the exact 0.5 mm offset
    print("\n## Item 4: colShape slack against the exact 0.5 mm offset (per set; strip length at N = n + 1)\n")
    print("| slack | % of A_set (mean) | mm^2 per set (median) | strip length at N = n + 1, mm (median / p90) |")
    print("|---|---|---|---|")
    items = []
    for r in rows:
        miter = r["a_miter"] - r["a_inf"]                         # miter corners + 0.001 mm (0.501 vs 0.5)
        thin = 0.001 * r["perim"]                                 # the 0.001 mm part of it (first order)
        simp = SIMPL_MEAN * r["a_miter"]                          # outward simplification (mean measured)
        items.append((r, miter - thin, thin, simp))
    for name, idx in (("miter corners (limit 2) vs round", 1), ("0.001 mm extra offset (0.501 vs 0.5)", 2),
                      ("outward simplification (mean 0.162 % of the offset area)", 3)):
        pct = [it[idx] / it[0]["A"] * 100 for it in items]
        mm2 = [it[idx] for it in items]
        sl = [(it[0]["n"] + 1) * it[idx] / it[0]["W"] for it in items]
        print(f"| {name} | {st.mean(pct):.3f} % | {st.median(mm2):.0f} | {st.median(sl):.1f} / {q(sl, .9):.1f} |")
    tot_sl = [(it[0]["n"] + 1) * (it[1] + it[2] + it[3]) / it[0]["W"] for it in items]
    tot_pct = [(it[1] + it[2] + it[3]) / it[0]["L"] * (it[0]["n"] + 1) / it[0]["W"] * 100 for it in items]
    print(f"| all three (upper bound: every mm^2 of slack would have to be in a contact) | "
          f"{st.mean((it[1] + it[2] + it[3]) / it[0]['A'] * 100 for it in items):.3f} % | "
          f"{st.median(it[1] + it[2] + it[3] for it in items):.0f} | {st.median(tot_sl):.1f} / {q(tot_sl, .9):.1f} "
          f"(= {st.median(tot_pct):.2f} % of L) |")
    gain = [it[0] for it, s in zip(items, tot_sl) if not math.isnan(it[0]["exc"]) and it[0]["exc"] * it[0]["L"] <= s]
    print(f"\nFiles whose N = n + 1 strip is within that upper bound of L: {len(gain)} "
          f"(WA {sum(r['A'] for r in gain) / 1e6:.1f}e6); with half of it: "
          f"{sum(1 for it, s in zip(items, tot_sl) if not math.isnan(it[0]['exc']) and it[0]['exc'] * it[0]['L'] <= s / 2)}.")
    gapw = [(r["n"] + 1) * (r["a_inf"] - r["A"]) / r["W"] for r in rows]
    print(f"For scale: the statement's 1 mm gap itself (round 0.5 mm offset) is {st.mean((r['a_inf'] - r['A']) / r['A'] * 100 for r in rows):.2f} % "
          f"of A_set, {st.median(gapw):.0f} mm of strip at N = n + 1 (median).")


def main() -> None:
    labels = sys.argv[1:] or ["full1000"]
    for lb in labels:
        report(lb)


if __name__ == "__main__":
    main()
