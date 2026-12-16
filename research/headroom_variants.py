"""ALGO §14.15 item 2: is the winning phase-1 variant predictable from generic statement features?

Usage: python research/headroom_variants.py [run_label=abE0] [--folds 5]

Reads the per-file solver logs of a 1000-file bench run (`nest: phase1 ... n per variant: ...`,
thread time from `placements=.. (.. us each, thread time)`), the run's results.csv (bestVariant =
`solver_variant`: highest n, then shortest feasible strip) and research/headroom_features.csv
(python research/headroom_features.py). Reports win counts per variant, fixed variant subsets, and
cross-validated selectors (a cost-sensitive decision tree whose leaves pick the variant(s) with the
least WA loss, and a multinomial logistic regression on the bestVariant label), all against
"run all 16" (the current behaviour), plus the phase-1 time a selector could save. numpy only.
"""
from __future__ import annotations

import csv
import itertools
import os
import re
import statistics as st
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUNS = os.path.join(ROOT, "runs")
P1 = re.compile(r"nest: phase1 ([\d.]+) s, variants ran=(\d+) cut=(\d+), n per variant:([\d ]+);.*"
                r"placements=(\d+) \(([\d.]+) us each, thread time\)")
NAMES = ["in4/area/R", "in4/len/R", "in2/area/R", "in4/area/L", "in2/len/R", "hull4/area/R", "mbr4/area/R",
         "in4/area*/R"]
FEATS = ["n_types", "pieces", "max_verts", "mean_verts", "aset_lw", "maxpiece_lw", "meanpiece_lw", "aspect",
         "convexity", "maxlen_w", "rect_share", "axis_share"]


def vname(v: int) -> str:
    return NAMES[v % 8] + ("" if v < 8 else " pert")


def find(label: str) -> str:
    hits = [d for d in os.listdir(RUNS) if d.endswith("_" + label)]
    assert len(hits) == 1, hits
    return os.path.join(RUNS, hits[0])


def load(label: str):
    d = find(label)
    res = {r["file"]: r for r in csv.DictReader(open(os.path.join(d, "results.csv")))}
    feats = {r["file"]: r for r in csv.DictReader(open(os.path.join(ROOT, "research", "headroom_features.csv")))}
    rows = []
    for f, r in sorted(res.items()):
        log = os.path.join(d, "out", f[:-5] + ".log")
        m = None
        for line in open(log, encoding="utf-8", errors="replace"):
            m = P1.search(line) or m
        if not m:
            continue
        nv = [int(x) for x in m.group(4).split()]
        rows.append({"file": f, "p1_wall": float(m.group(1)), "cut": int(m.group(3)), "nv": nv,
                     "thread_s": int(m.group(5)) * float(m.group(6)) * 1e-6, "best": int(r["solver_variant"]),
                     "n0": int(r["solver_n0"]), "n": int(r["n"]), "A": float(r["A_set"]),
                     "x": [float(feats[f][k]) for k in FEATS], "time": float(r["solver_time"])})
    return rows


# ---------- cost-sensitive tree (leaf = variant subset with the least summed WA loss) ----------
def subset_cost(C: np.ndarray, k: int) -> tuple[float, tuple]:
    """Greedy best k-subset of columns of a gain matrix G = -C: min sum over rows of min over subset."""
    chosen: list[int] = []
    cur = np.full(C.shape[0], np.inf)
    for _ in range(k):
        best = None
        for v in range(C.shape[1]):
            if v in chosen:
                continue
            c = np.minimum(cur, C[:, v]).sum()
            if best is None or c < best[0]:
                best = (c, v)
        chosen.append(best[1])
        cur = np.minimum(cur, C[:, best[1]])
    return float(cur.sum()), tuple(chosen)


def build_tree(X, C, k, depth, min_leaf=40):
    cost, sub = subset_cost(C, k)
    node = {"leaf": sub, "cost": cost}
    if depth == 0 or len(X) < 2 * min_leaf:
        return node
    best = None
    for j in range(X.shape[1]):
        for t in np.unique(np.quantile(X[:, j], np.linspace(0.05, 0.95, 19))):
            lm = X[:, j] <= t
            if lm.sum() < min_leaf or (~lm).sum() < min_leaf:
                continue
            c = subset_cost(C[lm], k)[0] + subset_cost(C[~lm], k)[0]
            if best is None or c < best[0]:
                best = (c, j, t)
    if best is None or best[0] >= cost - 1e-9:
        return node
    _, j, t = best
    lm = X[:, j] <= t
    return {"j": j, "t": t, "l": build_tree(X[lm], C[lm], k, depth - 1, min_leaf),
            "r": build_tree(X[~lm], C[~lm], k, depth - 1, min_leaf), "leaf": sub}


def tree_pred(node, x):
    while "j" in node:
        node = node["l"] if x[node["j"]] <= node["t"] else node["r"]
    return node["leaf"]


def tree_str(node, mu, sd, ind=""):
    """Tree with thresholds in raw feature units."""
    if "j" not in node:
        return f"{ind}-> {[vname(v) for v in node['leaf']]}\n"
    j = node["j"]
    t = node["t"] * sd[j] + mu[j]
    return (f"{ind}{FEATS[j]} <= {t:.4g}\n" + tree_str(node["l"], mu, sd, ind + "  ") +
            f"{ind}{FEATS[j]} > {t:.4g}\n" + tree_str(node["r"], mu, sd, ind + "  "))


# ---------- multinomial logistic regression ----------
def logreg_fit(X, y, K, lam=1e-2, iters=3000, lr=0.5):
    n, d = X.shape
    Wt = np.zeros((d + 1, K))
    Xb = np.hstack([X, np.ones((n, 1))])
    Y = np.eye(K)[y]
    for _ in range(iters):
        Z = Xb @ Wt
        Z -= Z.max(1, keepdims=True)
        P = np.exp(Z)
        P /= P.sum(1, keepdims=True)
        g = Xb.T @ (P - Y) / n + lam * np.vstack([Wt[:-1], np.zeros((1, K))])
        Wt -= lr * g
    return Wt


def logreg_pred(Wt, X):
    return np.argmax(np.hstack([X, np.ones((len(X), 1))]) @ Wt, 1)


def main() -> None:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    label = args[0] if args else "abE0"
    folds = int(sys.argv[sys.argv.index("--folds") + 1]) if "--folds" in sys.argv else 5
    rows = load(label)
    V = len(rows[0]["nv"])
    rows = [r for r in rows if len(r["nv"]) == V]
    N = np.array([r["nv"] for r in rows])
    n0 = N.max(1)
    A = np.array([r["A"] for r in rows])
    C = (n0[:, None] - N) * A[:, None]            # WA lost in phase 1 by running only variant v
    X = np.array([r["x"] for r in rows])
    mu, sd = X.mean(0), X.std(0)
    X = (X - mu) / sd
    best = np.array([r["best"] for r in rows])
    F = len(rows)
    print(f"run {label}: {F} files, {V} variants; files with a cut variant: {sum(r['cut'] > 0 for r in rows)}; "
          f"n0 from the log = solver_n0 on {sum(int(n0[i]) == rows[i]['n0'] for i in range(F))} files\n")

    print("## Win counts\n")
    print("| variant | config | reaches n0 (ties count) | unique max | bestVariant (n, then shortest strip) | "
          "phase-1 sets lost if run alone | WA lost (1e6) |")
    print("|---|---|---|---|---|---|---|")
    for v in range(V):
        reach = int((N[:, v] == n0).sum())
        uniq = int(((N[:, v] == n0) & ((N == n0[:, None]).sum(1) == 1)).sum())
        print(f"| {v} | {vname(v)} | {reach} | {uniq} | {int((best == v).sum())} | {int((n0 - N[:, v]).sum())} | "
              f"{C[:, v].sum() / 1e6:.2f} |")
    nwin = (N == n0[:, None]).sum(1)
    print(f"\nVariants reaching n0 per file: median {int(np.median(nwin))}, files where all {V} tie: "
          f"{int((nwin == V).sum())}, where only one reaches n0: {int((nwin == 1).sum())}.")
    print(f"Spread of n over variants (max - min): " +
          ", ".join(f"{k}: {int(((N.max(1) - N.min(1)) == k).sum())}" for k in range(0, 4)))

    print("\n## Fixed subsets vs all 16 (phase-1 n0; in-sample, greedy)\n")
    print("| k variants | subset | files losing n0 | sets lost | WA lost (1e6) | % of total WA of the run |")
    print("|---|---|---|---|---|---|")
    res = {r["file"]: r for r in csv.DictReader(open(os.path.join(find(label), "results.csv")))}
    wa_total = sum(float(res[r["file"]]["WA"]) for r in rows)
    for k in (1, 2, 4, 8):
        cost, sub = subset_cost(C, k)
        lost = (C[:, list(sub)].min(1) > 0)
        sets = int((n0 - N[:, list(sub)].max(1)).sum())
        print(f"| {k} | {list(sub)} | {int(lost.sum())} | {sets} | {cost / 1e6:.2f} | {100 * cost / wa_total:.2f} % |")

    print(f"\n## Cross-validated selectors ({folds}-fold, phase-1 WA lost vs running all 16; 1e6 mm^2)\n")
    rng = np.random.default_rng(11)
    perm = rng.permutation(F)
    fold = np.empty(F, int)
    fold[perm] = np.arange(F) % folds
    print("| selector | k | WA lost (CV) | sets lost | files losing n0 | label accuracy |")
    print("|---|---|---|---|---|---|")
    for k in (1, 4):
        for name, depth in (("best fixed subset (CV)", 0), ("cost-sensitive tree, depth 2", 2),
                            ("cost-sensitive tree, depth 3", 3)):
            lost = sets = files = 0.0
            for q in range(folds):
                tr, te = fold != q, fold == q
                tree = build_tree(X[tr], C[tr], k, depth)
                for i in np.where(te)[0]:
                    sub = list(tree_pred(tree, X[i]))
                    c = C[i, sub].min()
                    lost += c
                    sets += n0[i] - N[i, sub].max()
                    files += c > 0
            print(f"| {name} | {k} | {lost / 1e6:.2f} | {int(sets)} | {int(files)} | - |")
    # logistic regression on the bestVariant label
    lost = sets = files = acc = 0.0
    maj_acc = 0.0
    for q in range(folds):
        tr, te = fold != q, fold == q
        Wt = logreg_fit(X[tr], best[tr], V)
        p = logreg_pred(Wt, X[te])
        idx = np.where(te)[0]
        lost += C[idx, p].sum()
        sets += (n0[idx] - N[idx, p]).sum()
        files += (C[idx, p] > 0).sum()
        acc += (p == best[idx]).sum()
        maj = np.bincount(best[tr], minlength=V).argmax()
        maj_acc += (best[idx] == maj).sum()
    print(f"| logistic regression on bestVariant | 1 | {lost / 1e6:.2f} | {int(sets)} | {int(files)} | "
          f"{acc / F:.3f} (majority class {maj_acc / F:.3f}) |")
    orc_files = int((C.min(1) > 0).sum())
    print(f"| oracle (a variant that reaches n0) | 1 | 0.00 | 0 | {orc_files} | 1.000 |")
    print("\nTree on all files (k = 1, depth 2):\n")
    print(tree_str(build_tree(X, C, 1, 2), mu, sd))

    print("## Phase-1 time\n")
    wall = np.array([r["p1_wall"] for r in rows])
    th = np.array([r["thread_s"] for r in rows])
    tt = np.array([r["time"] for r in rows])
    print(f"phase-1 wall (4 threads): median {np.median(wall):.2f} s, mean {wall.mean():.2f} s, p90 "
          f"{np.quantile(wall, 0.9):.2f} s, max {wall.max():.2f} s; share of the run: median "
          f"{np.median(wall / tt) * 100:.1f} %")
    print(f"phase-1 thread time (placements x us each): median {np.median(th):.2f} s; per variant "
          f"{np.median(th / V):.2f} s; thread time / wall median {np.median(th / wall):.2f}")
    for k in (1, 4):
        # running k variants on 4 threads: wall ~ max(k/4, 1 variant) of the mean variant time
        est = th / V * max(1.0, k / 4.0)
        print(f"k = {k}: estimated phase-1 wall at 4 threads {np.median(est):.2f} s (median), saving "
              f"{np.median(wall - est):.2f} s = {np.median((wall - est) / wall) * 100:.0f} % of phase 1, "
              f"{np.median(wall - est) / 20 * 100:.1f} % of a 20 s run, {np.median(wall - est) / 100 * 100:.1f} % "
              f"of a 100 s run")


if __name__ == "__main__":
    main()
