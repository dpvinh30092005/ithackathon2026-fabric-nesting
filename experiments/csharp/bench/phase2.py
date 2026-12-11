"""Paired construction benchmark. Run after a Release build from this checkout."""
import argparse
import csv
import hashlib
import io
import json
import os
import platform
import shutil
import statistics
import subprocess
import sys
import tempfile
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
import bench

MANIFEST = "ad45082ed1e565dfb7f5cbcddefc87c8da218f933e10160a017a680df0b3b724"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, default=ROOT / "runs/audit-fd5ae264.zip")
    parser.add_argument("--safe-only", action="store_true")
    parser.add_argument("--construction-seconds", type=float, default=12)
    parser.add_argument("--stride", type=int, default=1, help="Use every kth manifest row for a diagnostic run.")
    args = parser.parse_args()
    exe = ROOT / "experiments/csharp/src/bin/Release/net8.0" / ("Nesting.exe" if os.name == "nt" else "Nesting")
    flags = ["--time", "60", "--threads", "2", "--seed", "1"]
    label = "phase2-C0" if args.safe_only else "phase2-C1"
    if not 1 <= args.stride <= 15:
        parser.error("stride must be between 1 and 15")
    if args.stride > 1:
        label += "-sample"
    if args.construction_seconds != 12:
        flags.extend(["--construction-seconds", str(args.construction_seconds)])
        label += "-short"
    if args.safe_only:
        flags.append("--safe-only")
    run = Path(bench.make_run_dir(str(ROOT / "runs"), label))
    with zipfile.ZipFile(args.archive) as z, tempfile.TemporaryDirectory() as temp:
        manifest = z.read("manifest.csv")
        if digest(manifest) != MANIFEST:
            raise ValueError("Unexpected development manifest")
        inputs = {}
        for row in csv.DictReader(io.StringIO(manifest.decode())):
            name, sha = row["file"], row["sha256"]
            data = z.read("dataset/train/" + name)
            if digest(data) != sha:
                raise ValueError("Input hash mismatch: " + name)
            path = Path(temp) / name
            path.write_bytes(data)
            inputs[name] = path
        inputs = dict(list(inputs.items())[::args.stride])
        refs = {}
        for arm in ("B0", "B1"):
            member, = [n for n in z.namelist() if n.endswith("_" + arm + "/results.csv")]
            refs[arm] = {r["file"]: r for r in csv.DictReader(io.StringIO(z.read(member).decode()))}
        meta = dict(executable=str(exe), assembly_sha256=digest(exe.with_suffix(".dll").read_bytes()),
                    checker_sha256=digest((ROOT/"tools/checker.py").read_bytes()), host=platform.node(),
                    solver_args=flags, jobs=4, timeout_s=120, manifest_sha256=MANIFEST, manifest_stride=args.stride,
                    cpp_build=json.loads(z.read("audit-results.json"))["provenance"])
        (run/"meta.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
        binary = run / "binary"
        binary.mkdir()
        for file in [exe, exe.with_suffix(".dll"), exe.with_suffix(".deps.json"), exe.with_suffix(".runtimeconfig.json")]:
            shutil.copy2(file, binary)
        exe = binary / exe.name

        def solve(path):
            return bench.run_one(str(path), str(run/"out"), str(exe), flags, 120)

        with ThreadPoolExecutor(max_workers=4) as pool:
            rows = list(pool.map(solve, inputs.values()))

        for row in rows:
            name = row["file"]
            proc = subprocess.run([str(exe), "--validate", str(inputs[name]), str(run/"out"/name)],
                                  capture_output=True, timeout=110)
            independent = json.loads(proc.stdout) if proc.stdout else {}
            row["vector_n"], row["vector_WA"] = independent.get("n"), independent.get("WA")
            row["vector_valid"] = proc.returncode == 0 and independent.get("n") == row["n"]
            row["repository_valid"] = row["valid"]
            row["judge_valid"] = None
            if row["returncode"] != 0 or row["time_s"] >= 120 or not row["vector_valid"]:
                d = json.loads(inputs[name].read_bytes())
                row.update(valid=False, WA=d["L"]*d["W"], n=0, utilization=0, n_over_ub_gap=0)
            for arm, ref in refs.items():
                for key in ("n", "WA", "time_s"):
                    row[arm+"_"+key] = ref[name][key]
                row[arm+"_delta_WA"] = row["WA"] - float(ref[name]["WA"])
        bench.write_csv(str(run/"paired.csv"), rows)
        summary = bench.summarize(rows)
        summary["p95_process_s"] = statistics.quantiles([r["time_s"] for r in rows], n=100, method="inclusive")[94]
        summary["sets"] = sum(r["n"] for r in rows)
        for key in ("time_best_s","preprocess_s","placement_s","publish_s","clip_worker_s","collision_worker_s","nfp_worker_s"):
            values = [float(r["solver_"+key]) for r in rows if "solver_"+key in r]
            summary["mean_"+key] = statistics.mean(values) if values else None
        for key in ("collision_checks","nfp_builds","nfp_requests","symmetry_reuses","rejected"):
            summary[key] = sum(int(r.get("solver_"+key,0)) for r in rows)
        req = summary["nfp_requests"]
        summary["cache_hit_rate"] = 1-summary["nfp_builds"]/req if req else None
        for arm in refs:
            delta = [r[arm+"_delta_WA"] for r in rows]
            summary[arm+"_wins_ties_losses"] = [sum(d <= -0.01 for d in delta), sum(abs(d)<0.01 for d in delta), sum(d>=0.01 for d in delta)]
        (run/"summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
        print(run, json.dumps(summary), flush=True)
        return int(any(not r["valid"] or r["time_s"]>110 for r in rows))


if __name__ == "__main__":
    sys.exit(main())
