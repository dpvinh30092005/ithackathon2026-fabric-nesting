"""Offline archive of validated layouts from benchmark runs; never used by the solver.

python tools/keep_best.py runs/<run1> runs/<run2> --output runs/best
The archive is experiment material, not a contest submission or a layout lookup table.
"""
from __future__ import annotations

import argparse
import csv
import json
import os
from pathlib import Path
import shutil

from checker import check
from bench import DEFAULT_DATA


def collect(run_dirs, data_dir, output):
    output = Path(output)
    dest = output / "out"
    dest.mkdir(parents=True, exist_ok=True)
    manifest_path = output / "manifest.json"
    previous = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}
    best = {}
    # Recheck archived files too: never trust an old manifest or a CSV's validity flag.
    for name, record in previous.items():
        inp = Path(data_dir) / name
        layout = dest / name
        if inp.exists() and layout.exists():
            rep = check(json.loads(inp.read_text()), json.loads(layout.read_text()))
            if rep["valid"]:
                best[name] = dict(record, n=rep["n"], WA=rep["WA"])
    for run in map(Path, run_dirs):
        meta_path = run / "meta.json"
        meta = json.loads(meta_path.read_text()) if meta_path.exists() else {}
        with (run / "results.csv").open(encoding="utf-8", newline="") as f:
            rows = list(csv.DictReader(f))
        for row in rows:
            if row["valid"].lower() != "true" or row.get("timeout", "").lower() == "true":
                continue
            name = row["file"]
            if Path(name).name != name:
                raise ValueError(f"invalid dataset filename {name!r}")
            candidate = run / "out" / name
            rep = check(json.loads((Path(data_dir) / name).read_text()), json.loads(candidate.read_text()))
            if not rep["valid"]:
                continue
            old = best.get(name)
            if old and (old["n"] > rep["n"] or (old["n"] == rep["n"] and
                                                 old.get("time_s", float("inf")) <= float(row["time_s"]))):
                continue
            tmp = dest / (name + ".tmp")
            shutil.copyfile(candidate, tmp)
            os.replace(tmp, dest / name)
            best[name] = {"n": rep["n"], "WA": rep["WA"], "utilization": rep["utilization"],
                          "time_s": float(row["time_s"]), "source": str(run.resolve()),
                          "solver_args": meta.get("solver_args", [])}
    tmp = manifest_path.with_suffix(".tmp")
    tmp.write_text(json.dumps(best, indent=2, sort_keys=True), encoding="utf-8")
    os.replace(tmp, manifest_path)
    return best


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("runs", nargs="+")
    ap.add_argument("--data", default=DEFAULT_DATA)
    ap.add_argument("--output", default="runs/best")
    a = ap.parse_args()
    best = collect(a.runs, a.data, a.output)
    print(json.dumps({"files": len(best), "total_sets": sum(x["n"] for x in best.values()),
                      "total_WA": sum(x["WA"] for x in best.values()),
                      "manifest": str(Path(a.output).resolve() / "manifest.json")}, indent=2))


if __name__ == "__main__":
    main()
