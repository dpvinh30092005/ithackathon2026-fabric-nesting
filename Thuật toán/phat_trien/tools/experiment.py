"""Reproducible, resumable offline heuristic tuning and validation.

Keeps separate tuning/holdout samples, validates every output, ranks by total WA,
and archives the best observed layout per input. No archive is read during solving.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import hashlib
import json
import os
from pathlib import Path
import random
import time

import bench
from keep_best import collect

CONFIGS = {
    "baseline": [],
    "jitter035": ["--order-jitter", "0.35"],
    "jitter070": ["--order-jitter", "0.70"],
    "sorted": ["--order-jitter", "0.35", "--param", "startSort=1", "--param", "startTop=4"],
    "free_rot": ["--order-jitter", "0.35", "--free-rot", "1"],
    "expanded32": ["--variants", "32"],
    "mixed48": ["--variants", "48"],
    "mixed64": ["--variants", "64"],
    "islands": ["--variants", "32", "--param", "startSort=1", "--param", "diverseWorkers=1"],
    "restart": ["--variants", "32", "--param", "startSort=1", "--param", "diverseWorkers=1", "--param", "restartSeconds=8"],
    "contact": ["--variants", "32", "--param", "startSort=1", "--param", "contactSamples=2"],
    "contact_restart": ["--variants", "32", "--param", "startSort=1", "--param", "contactSamples=2", "--param", "diverseWorkers=1", "--param", "restartSeconds=8"],
    "large25": ["--variants", "32", "--param", "startSort=1", "--param", "contactSamples=2", "--large-first", "0.25"],
    "large50": ["--variants", "32", "--param", "startSort=1", "--param", "contactSamples=2", "--large-first", "0.50"],
    "large25_batch2": ["--variants", "32", "--param", "startSort=1", "--param", "contactSamples=2", "--large-first", "0.25", "--large-batch", "2"],
}


def split_files(files, size, seed):
    files = sorted(files)
    train = sorted(random.Random(seed).sample(files, min(size, len(files))))
    remain = sorted(set(files) - set(train))
    holdout = sorted(random.Random(seed + 1).sample(remain, min(size, len(remain))))
    return {"train": train, "holdout": holdout, "all": files}


def atomic_json(path, value):
    path = Path(path)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(value, indent=2), encoding="utf-8")
    os.replace(tmp, path)


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def verify_sheet_dimensions(paths, expected=None):
    """Verify the supplied sheets without modifying or normalizing any input."""
    dimensions = {}
    for path in paths:
        inp = json.loads(Path(path).read_text(encoding="utf-8"))
        actual = [inp.get("L"), inp.get("W")]
        if expected is not None and actual != list(expected):
            raise ValueError(f"{Path(path).name}: fabric {actual} differs from required {list(expected)} mm; input left unchanged")
        dimensions[Path(path).name] = {"L": actual[0], "W": actual[1]}
    return dimensions


def run_config(paths, args, name, root):
    run_dir = root / name
    out_dir = run_dir / "out"
    out_dir.mkdir(parents=True, exist_ok=True)
    extra = ["--threads", str(args.threads), "--time", str(args.time), "--seed", str(args.solver_seed)] + CONFIGS[name]
    signature = {"solver_sha256": digest(args.solver), "solver_args": extra,
                 "inputs": {p.name: digest(p) for p in paths}}
    meta_path = run_dir / "meta.json"
    journal = run_dir / "rows.json"
    if meta_path.exists():
        old = json.loads(meta_path.read_text())
        if old["signature"] != signature:
            raise ValueError(f"{run_dir}: executable/data/options changed; use a new --output directory")
    else:
        atomic_json(meta_path, {"signature": signature, "solver": str(Path(args.solver).resolve()),
                               "solver_args": extra, "jobs": args.jobs, "timeout": 120,
                               "input_sheet_dimensions": args.verified_dimensions,
                               "required_sheet_mm": args.sheet_size,
                               "files": [p.name for p in paths]})
    rows = json.loads(journal.read_text()) if journal.exists() else []
    done = {r["file"] for r in rows}
    started = time.monotonic()
    todo = [p for p in paths if p.name not in done]
    print(f"{name}: {len(done)}/{len(paths)} completed, {len(todo)} remaining", flush=True)
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        pending = {pool.submit(bench.run_one, str(p), str(out_dir), str(args.solver), extra, 120): p for p in todo}
        for future in as_completed(pending):
            row = future.result()
            rows.append(row)
            rows.sort(key=lambda r: r["file"])
            atomic_json(journal, rows)
            bench.write_csv(str(run_dir / "results.csv"), rows)
            print(f"{name} [{len(rows)}/{len(paths)}] {row['file']} n={row['n']} "
                  f"valid={row['valid']} time={row['time_s']:.2f}s", flush=True)
    summary = bench.summarize(rows)
    summary["config"] = name
    summary["elapsed_this_invocation"] = time.monotonic() - started
    atomic_json(run_dir / "summary.json", summary)
    return summary


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--data", type=Path, default=Path(bench.DEFAULT_DATA))
    ap.add_argument("--solver", type=Path, default=Path(bench.DEFAULT_SOLVER))
    ap.add_argument("--output", type=Path, required=True)
    ap.add_argument("--group", choices=["train", "holdout", "all"], default="train")
    ap.add_argument("--selected", type=Path, help="optional JSON array of filenames within the selected group")
    ap.add_argument("--split", type=Path, help="predefined experiment JSON with train/holdout filenames")
    ap.add_argument("--sheet-size", type=int, nargs=2, metavar=("L", "W"),
                    help="reject mismatching input sheets before any solver starts; never resize inputs")
    ap.add_argument("--sample", type=int, default=50)
    ap.add_argument("--seed", type=int, default=1212)
    ap.add_argument("--solver-seed", type=int, default=1)
    ap.add_argument("--configs", choices=list(CONFIGS), nargs="+", default=list(CONFIGS))
    ap.add_argument("--time", type=float, default=20)
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--threads", type=int, default=4)
    a = ap.parse_args()
    if not (0 < a.time <= 120 and a.jobs > 0 and a.threads > 0 and a.sample > 0):
        ap.error("time must be in (0,120], jobs/threads/sample must be positive")
    if a.jobs * a.threads > (os.cpu_count() or 1):
        ap.error("jobs * threads must not exceed available logical processors")
    groups = split_files(list(a.data.glob("set_*.json")), a.sample, a.seed)
    if a.split:
        supplied = json.loads(a.split.read_text(encoding="utf-8"))
        for group in ("train", "holdout"):
            groups[group] = [a.data / n for n in supplied[group]]
        if set(groups["train"]) & set(groups["holdout"]):
            ap.error("train and holdout must be disjoint")
    paths = groups[a.group]
    if a.selected:
        names = json.loads(a.selected.read_text())
        available = {p.name: p for p in paths}
        if not isinstance(names, list) or any(n not in available for n in names):
            ap.error("--selected must list filenames belonging to the selected group")
        paths = [available[n] for n in sorted(set(names))]
    if not paths:
        ap.error("no inputs in the selected group")
    try:
        a.verified_dimensions = verify_sheet_dimensions(paths, a.sheet_size)
    except (OSError, ValueError) as error:
        ap.error(str(error))
    a.output.mkdir(parents=True, exist_ok=True)
    atomic_json(a.output / "split.json", {"seed": a.seed, "group": a.group, "selected": [p.name for p in paths],
                "train": [p.name for p in groups["train"]], "holdout": [p.name for p in groups["holdout"]]})
    summaries = []
    for name in a.configs:
        summaries.append(run_config(paths, a, name, a.output))
        collect([a.output / name], a.data, a.output / "best")
        ranked = sorted(summaries, key=lambda s: (s["total_WA"], s["mean_time_s"]))
        atomic_json(a.output / "ranking.json", ranked)
    print(json.dumps(ranked, indent=2))
    return int(any(s["valid_pct"] < 100 or s["timeouts"] for s in summaries))


if __name__ == "__main__":
    raise SystemExit(main())
