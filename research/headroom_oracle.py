"""ALGO §14.15 item 1: oracle ceiling of a per-file choice among existing bench runs.

Usage: python research/headroom_oracle.py

Groups the bench runs in runs/*/ by (data set, file list, --time, --threads) and, per group, reports
the mean total WA of one run, the total WA of the best run per file (oracle) and the gap. The noise
part is measured with runs of the *same* configuration (defaults; all solver runs use --seed 1, so
two such runs differ only by thread scheduling and machine load): the oracle gap of k same-config
runs against the oracle gap of k runs of mixed configurations, and the "systematic" gain of choosing
the best configuration per file from per-config means against the same estimator on pseudo-configs
drawn from default runs. No solver run; reads results.csv and meta.json only.
"""
from __future__ import annotations

import csv
import itertools
import json
import os
import random
import statistics as st

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUNS = os.path.join(ROOT, "runs")


def load(name: str) -> dict:
    d = os.path.join(RUNS, name)
    meta = json.load(open(os.path.join(d, "meta.json")))
    rows = {r["file"]: r for r in csv.DictReader(open(os.path.join(d, "results.csv")))}
    return {"name": name, "meta": meta, "wa": {f: float(r["WA"]) for f, r in rows.items()},
            "n": {f: int(r["n"]) for f, r in rows.items()}, "A": {f: float(r["A_set"]) for f, r in rows.items()}}


def find(label: str) -> str:
    hits = [d for d in os.listdir(RUNS) if d.endswith("_" + label) and os.path.isdir(os.path.join(RUNS, d))]
    assert len(hits) == 1, (label, hits)
    return hits[0]


# Configuration of each run. "def" = default flags of the code at the time (T5 params became the
# defaults; the robustness fix of §14.14 does not change training-file phase 1). Same label = same config.
TUNE20 = {  # tuning sample (seed 11), 20 s, 4 threads
    "t5_share": "def", "t5b_repeat": "def", "s14_base20a": "def", "s14_base20b": "def", "s14_base20c": "def",
    "fa_base_s11": "def", "fa_base_s11b": "def", "train_rob4": "def", "q_headr": "def", "q_head2r": "def",
    "q_treer": "def", "q_tree2r": "def",
    "t1_alg5": "t1", "t2_split": "t2", "t3_cont": "t3", "t4_n50": "t4", "t6_frot": "t6", "t7_cheap": "t7",
    "t8_share0": "t8", "t9_append": "t9", "s14_startsort": "ss", "s14_rs5m0": "rs5m0", "s14_rs5m1": "rs5m1",
    "s14_ins": "ins", "s14_ins_as2": "ins_as2", "s14_v32": "v32", "s14_v32s": "v32s", "s14_v32s_b": "v32s",
    "fa9_s11": "fa9", "fa9r0_s11": "fa9r0", "fa9r0p2_s11": "fa9r0p2", "fa9r0p2_s11b": "fa9r0p2",
    "fa9p2_s11": "fa9p2", "fa9p2_s11b": "fa9p2", "fa1_s11": "fa1", "fa4_s11": "fa4",
    "abE0": "def", "abE1": "v32s",   # 1000-file A/B, restricted to the 50 tuning files
}
GROUPS = {
    "tuning 50, 20 s": TUNE20,
    "tuning 50, 60 s": {"stall60": "def", "full1000": "def", "s14_rs15_t60": "rs15", "s14_v32s_t60": "v32s"},
    "tuning 50, 100 s": {"s14_t100": "def", "t100default": "def"},
    "seed-14 50, 20 s": {"fa_base_s14": "def", "q_head14r": "def", "q_tree14r": "def", "fa9p2_s14": "fa9p2"},
    "seed-12 50, 20 s": {"s14_s12_base20": "def", "s14_s12_v32s": "v32s"},
    "seed-13 50, 20 s": {"s14_s13_base20": "def", "s14_s13_v32s": "v32s"},
    "weak 10, 60/100 s": {"s14_weak_t60": "t60", "s14_weak_t100": "t100"},
    "1000 files, 20 s": {"abE0": "def", "abE1": "v32s"},
    "synthetic 60 (pre-fix), 20 s": {"synth_base": "def", "fa_base_synth": "def", "fa9p2_synth": "fa9p2",
                                     "fa9r0p2_synth": "fa9r0p2"},
}


def group_runs(spec: dict) -> tuple[list[dict], list[str]]:
    runs = [load(find(lbl)) for lbl in spec]
    for r, lbl in zip(runs, spec):
        r["cfg"] = spec[lbl]
        r["label"] = lbl
    files = sorted(set.intersection(*(set(r["wa"]) for r in runs)))
    return runs, files


def total(r: dict, files: list[str]) -> float:
    return sum(r["wa"][f] for f in files)


def oracle(runs: list[dict], files: list[str]) -> float:
    return sum(min(r["wa"][f] for r in runs) for f in files)


def oracle_gap(runs: list[dict], files: list[str]) -> tuple[float, float, float]:
    m = st.mean(total(r, files) for r in runs)
    o = oracle(runs, files)
    return m, o, m - o


def oracle_sets(runs: list[dict], files: list[str]) -> float:
    """Sets of the best-WA run per file minus the mean sets of one run."""
    best = sum(min(runs, key=lambda r: r["wa"][f])["n"][f] for f in files)
    return best - st.mean(sum(r["n"][f] for f in files) for r in runs)


def mean_gap_k(runs: list[dict], files: list[str], k: int, cap: int = 400, rng=None) -> float:
    """Mean oracle gap over k-subsets of runs (all subsets, or `cap` random ones)."""
    combos = list(itertools.combinations(range(len(runs)), k))
    if len(combos) > cap:
        rng = rng or random.Random(1)
        combos = rng.sample(combos, cap)
    return st.mean(oracle_gap([runs[i] for i in c], files)[2] for c in combos)


def per_config_oracle(cfgs: dict[str, list[dict]], files: list[str]) -> tuple[float, float]:
    """Best single config (by mean total) and the oracle over per-config mean WA per file."""
    means = {c: {f: st.mean(r["wa"][f] for r in rs) for f in files} for c, rs in cfgs.items()}
    best_single = min(sum(m.values()) for m in means.values())
    orc = sum(min(means[c][f] for c in means) for f in files)
    return best_single, orc


def main() -> None:
    print("## Oracle ceiling per group (WA in 1e6 mm^2)\n")
    print("| group | files | runs (configs) | mean total WA of one run | oracle (best run per file) | gap | gap % "
          "| oracle sets | same-config gap, k = 2 | mixed-config gap, k = 2 |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    detail = {}
    for g, spec in GROUPS.items():
        runs, files = group_runs(spec)
        m, o, gap = oracle_gap(runs, files)
        defs = [r for r in runs if r["cfg"] == "def"]
        same2 = mean_gap_k(defs, files, 2) if len(defs) >= 2 else float("nan")
        mixed = [(a, b) for a, b in itertools.combinations(runs, 2) if a["cfg"] != b["cfg"]]
        mix2 = st.mean(oracle_gap([a, b], files)[2] for a, b in mixed) if mixed else float("nan")
        ncfg = len({r["cfg"] for r in runs})
        print(f"| {g} | {len(files)} | {len(runs)} ({ncfg}) | {m / 1e6:.2f} | {o / 1e6:.2f} | {gap / 1e6:.2f} | "
              f"{100 * gap / m:.2f} % | {oracle_sets(runs, files):+.1f} | {same2 / 1e6:.2f} | {mix2 / 1e6:.2f} |")
        detail[g] = (runs, files)

    # tuning sample, 20 s: oracle gap as a function of k, same config vs mixed configs
    runs, files = detail["tuning 50, 20 s"]
    defs = [r for r in runs if r["cfg"] == "def"]
    others = [r for r in runs if r["cfg"] != "def"]
    print("\n## Tuning sample, 20 s: oracle gap vs number of runs k (1e6 mm^2; mean total WA of one default run "
          f"{st.mean(total(r, files) for r in defs) / 1e6:.2f})\n")
    print("| k | k default runs (same seed: thread noise only) | k runs, k distinct configs |")
    print("|---|---|---|")
    rng = random.Random(7)
    for k in (2, 3, 4, 6, 8, len(defs)):
        g_same = mean_gap_k(defs, files, k, rng=rng)
        allr = defs + others
        trials = []
        for _ in range(300):
            pick = rng.sample(allr, k)
            if len({r["cfg"] for r in pick}) == k:   # k distinct configurations
                trials.append(oracle_gap(pick, files)[2])
        g_mix = st.mean(trials) if trials else float("nan")
        print(f"| {k} | {g_same / 1e6:.2f} | {g_mix / 1e6:.2f} |")
    m_all, o_all, gap_all = oracle_gap(runs, files)
    m_def, o_def, gap_def = oracle_gap(defs, files)
    print(f"\nAll {len(runs)} runs: mean {m_all / 1e6:.2f}, oracle {o_all / 1e6:.2f}; "
          f"{len(defs)} default runs only: mean {m_def / 1e6:.2f}, oracle {o_def / 1e6:.2f}.")
    best_run = min(runs, key=lambda r: total(r, files))
    print(f"Best single run: {best_run['label']} ({best_run['cfg']}) {total(best_run, files) / 1e6:.2f}.")

    # systematic per-file config choice: per-config means vs pseudo-configs of default runs
    cfgs = {}
    for r in runs:
        cfgs.setdefault(r["cfg"], []).append(r)
    rep = {c: rs for c, rs in cfgs.items() if len(rs) >= 2 and c != "def"}
    sizes = sorted(len(rs) for rs in rep.values())
    real = []
    for _ in range(200):   # the default config enters with as many runs as the largest other config
        d = rng.sample(defs, max(sizes))
        bs, orc = per_config_oracle({"def": d, **rep}, files)
        real.append((bs - orc, bs))
    pseudo = []
    for _ in range(200):
        pool = rng.sample(defs, sum(sizes) + max(sizes))
        fake, i = {}, 0
        for j, s in enumerate([max(sizes)] + sizes):
            fake[f"p{j}"] = pool[i:i + s]
            i += s
        bs, orc = per_config_oracle(fake, files)
        pseudo.append(bs - orc)
    print("\n## Per-file choice of configuration from per-config means (tuning sample, 20 s)\n")
    print(f"Configs with repeats: def + {', '.join(f'{c} x{len(rs)}' for c, rs in rep.items())}.")
    print(f"Real configs: gain of the per-file best config over the best single config "
          f"{st.mean(g for g, _ in real) / 1e6:.2f}e6 (mean of 200 draws of the default runs).")
    print(f"Pseudo-configs (same sizes, all drawn from default runs, i.e. pure noise): "
          f"{st.mean(pseudo) / 1e6:.2f}e6 (sd {st.pstdev(pseudo) / 1e6:.2f}e6).")

    # files where a non-default config is better in every repeat and default is worse in every run
    print("\n## Files where one configuration beats every default run in all its repeats (tuning, 20 s)\n")
    for c, rs in rep.items():
        wins = [f for f in files if max(r["wa"][f] for r in rs) < min(r["wa"][f] for r in defs)]
        loss = [f for f in files if min(r["wa"][f] for r in rs) > max(r["wa"][f] for r in defs)]
        print(f"- {c}: better than all {len(defs)} default runs in all {len(rs)} repeats on "
              f"{len(wins)} files {wins}; worse than all on {len(loss)} files {loss}")

    # 1000 files: abE0 vs abE1 against the expected 2-run noise gap
    runs, files = detail["1000 files, 20 s"]
    m, o, gap = oracle_gap(runs, files)
    per_file = []
    for g in ("tuning 50, 20 s", "seed-14 50, 20 s"):
        rr, ff = detail[g]
        dd = [r for r in rr if r["cfg"] == "def"]
        per_file.append(mean_gap_k(dd, ff, 2) / len(ff))
    exp = st.mean(per_file) * len(files)
    a, b = runs
    nb = sum(1 for f in files if a["n"][f] != b["n"][f])
    print(f"\n## 1000 files, 20 s: abE0 vs abE1\n\noracle gap {gap / 1e6:.2f}e6 ({100 * gap / m:.2f} % of "
          f"{m / 1e6:.1f}e6); files with different n: {nb}; expected 2-run noise gap from default pairs on the "
          f"tuning + seed-14 samples scaled to {len(files)} files: {exp / 1e6:.2f}e6 "
          f"(per file {st.mean(per_file) / 1e3:.1f}e3).")
    by_q = {}
    A = a["A"]
    qs = sorted(files, key=lambda f: A[f])
    for i, f in enumerate(qs):
        by_q.setdefault(i * 4 // len(qs), []).append(f)
    print("\n| A_set quartile | files | oracle gap (1e6) | share of the gap |")
    print("|---|---|---|---|")
    for q in range(4):
        fs = by_q[q]
        g = sum((a["wa"][f] + b["wa"][f]) / 2 - min(a["wa"][f], b["wa"][f]) for f in fs)
        print(f"| Q{q + 1} ({A[fs[0]] / 1e6:.2f}-{A[fs[-1]] / 1e6:.2f} M) | {len(fs)} | {g / 1e6:.2f} | "
              f"{100 * g / gap:.0f} % |")
    seed_noise(detail["tuning 50, 20 s"][0])


def seed_noise(tune_runs: list[dict]) -> None:
    """Different --seed of the same binary (runs/bin/head) and flags on the 10 tuning files that hold
    the oracle gap (bench --jobs 1, so more CPU per run than the --jobs 4 runs)."""
    labels = [f"headroom_seed{s}" for s in (1, 2, 3)]
    try:
        seeds = [load(find(lb)) for lb in labels]
    except AssertionError:
        print("\n(seed runs runs/*_headroom_seed1..3 not found: skipped)")
        return
    files = sorted(seeds[0]["wa"])
    for r, s in zip(seeds, (1, 2, 3)):
        r["cfg"], r["label"] = f"seed{s}", f"seed{s}"
    defs = [r for r in tune_runs if r["cfg"] == "def"]
    others = [r for r in tune_runs if r["cfg"] != "def"]
    print(f"\n## Seed noise on the {len(files)} tuning files that hold the oracle gap (20 s, 4 threads)\n")
    print("| run | " + " | ".join(f[7:10] for f in files) + " | total WA (1e6) |")
    print("|---|" + "---|" * len(files) + "---|")
    for r in seeds:
        print(f"| {r['label']} (jobs 1) | " + " | ".join(str(r["n"][f]) for f in files) +
              f" | {total(r, files) / 1e6:.2f} |")
    for name, rs in (("13 default runs, seed 1 (jobs 4): min-max", defs), ("25 other-config runs: min-max", others)):
        cells = []
        for f in files:
            lo, hi = min(r["n"][f] for r in rs), max(r["n"][f] for r in rs)
            cells.append(f"{lo}" if lo == hi else f"{lo}-{hi}")
        print(f"| {name} | " + " | ".join(cells) + " | |")
    rng = random.Random(5)
    print("\n| 3 runs drawn from | mean total WA of one run | oracle gap (mean over draws) |")
    print("|---|---|---|")
    m, o, g = oracle_gap(seeds, files)
    print(f"| seeds 1, 2, 3 (same binary and flags, jobs 1) | {m / 1e6:.2f} | {g / 1e6:.2f} |")
    for name, pool, distinct in (("default runs, seed 1 (same seed: thread noise)", defs, False),
                                 ("3 distinct configurations", defs + others, True)):
        gs, ms = [], []
        for _ in range(500):
            pick = rng.sample(pool, 3)
            if distinct and len({r["cfg"] for r in pick}) < 3:
                continue
            mm, _, gg = oracle_gap(pick, files)
            gs.append(gg)
            ms.append(mm)
        print(f"| {name} | {st.mean(ms) / 1e6:.2f} | {st.mean(gs) / 1e6:.2f} |")


if __name__ == "__main__":
    main()
