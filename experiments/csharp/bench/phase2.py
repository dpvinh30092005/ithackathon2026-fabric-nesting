"""Paired construction benchmark. Run after a Release build from this checkout."""
import argparse
import csv
import hashlib
import io
import json
import math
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
import recovery

MANIFEST = "ad45082ed1e565dfb7f5cbcddefc87c8da218f933e10160a017a680df0b3b724"
SCREEN = {"lns": "Off", "lns-failure-random": "Uniform", "lns-failure-ranked": "Ranked"}
CASES = [f"set_{n:06d}.json" for n in (787, 401, 71, 332)]


def screen_pass(row):
    elapsed = row.get("time_s")
    return (isinstance(elapsed, (int, float)) and math.isfinite(elapsed) and 0 < elapsed <= 110
            and row.get("returncode") == 0 and row.get("timeout") is False
            and all(row.get(k) is True for k in ("valid", "vector_valid", "repository_valid")))


def apply_penalty(row, sheet):
    if (row["returncode"] not in (None, 0) or row["timeout"]
            or (row["time_s"] is not None and row["time_s"] >= 120)
            or not row["vector_valid"] or not row["repository_valid"]):
        row.update(valid=False, WA=sheet, n=0, utilization=0, n_over_ub_gap=0)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, default=ROOT / "runs/audit-fd5ae264.zip")
    parser.add_argument("--safe-only", action="store_true")
    parser.add_argument("--phase", choices=["repeat",*SCREEN,"lns-restart","lns-eject","adaptive","adaptive-mix","fidelity"])
    parser.add_argument("--c2-g", action="store_true", help="Require the fresh four-case C2-G contrast protocol.")
    parser.add_argument("--contrast", nargs=2, type=Path, metavar=("BASE","NEW"),
                        help="Diagnostic using the extreme differences between two prior full paired CSVs, and a tie.")
    parser.add_argument("--diagnostic", action="store_true", help="Four C1 cases stratified by archived WA difference against B0.")
    parser.add_argument("--time", type=int, default=60)
    parser.add_argument("--binary", type=Path, help="Use a preserved Release executable and its adjacent runtime files.")
    parser.add_argument("--reuse", type=Path, action="append", default=[], help="Reuse completed outputs from a matching benchmark.")
    parser.add_argument("--construction-seconds", type=float, default=12)
    parser.add_argument("--stride", type=int, default=1, help="Use every kth manifest row for a diagnostic run.")
    args = parser.parse_args()
    if args.c2_g and (args.phase not in SCREEN or not args.contrast or args.reuse or args.diagnostic
                      or args.stride != 1 or args.safe_only or args.time != 60 or args.construction_seconds != 12):
        parser.error("C2-G requires a fresh matched 60 s contrast with the 12 s constructor")
    exe = ROOT / "experiments/csharp/src/bin/Release/net8.0" / ("Nesting.exe" if os.name == "nt" else "Nesting")
    if args.binary: exe = args.binary.resolve()
    flags = ["--time", str(args.time), "--threads", "2", "--seed", "1"]
    label = "phase2-C0" if args.safe_only else "phase2-C1"
    if args.phase:
        flags.extend(["--phase", args.phase])
        label = "phase3-" + args.phase
    if args.diagnostic:
        label += "-diagnostic"
    if args.contrast:
        label += "-contrast"
    if not 1 <= args.stride <= 15:
        parser.error("stride must be between 1 and 15")
    if args.stride > 1:
        label += "-sample"
    if args.construction_seconds != 12:
        flags.extend(["--construction-seconds", str(args.construction_seconds)])
        label += "-short"
    if args.safe_only:
        flags.append("--safe-only")
    run = Path(bench.make_run_dir(str(ROOT / "runs"), "phase3e-" + SCREEN[args.phase] if args.c2_g else label))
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
        if args.phase:
            with (ROOT/"docs/benchmarks/phase2-csharp/paired.csv").open(newline="") as f:
                refs["C1"] = {r["file"]: r for r in csv.DictReader(f)}
        if args.diagnostic:
            baseline = sorted(refs["C1"].values(), key=lambda r: float(r["B0_delta_WA"]))
            ties = [r for r in baseline if abs(float(r["B0_delta_WA"])) < 0.01]
            losses = [r for r in baseline if float(r["B0_delta_WA"]) > 0.01]
            sample = [baseline[0], ties[len(ties)//2], losses[len(losses)//2], losses[-1]]
            inputs = {row["file"]: inputs[row["file"]] for row in sample}
        if args.contrast:
            columns=[]
            for f in args.contrast:
                with f.open(newline="") as stream:
                    columns.append({r["file"]:float(r["WA"]) for r in csv.DictReader(stream)})
            baseline,new=columns
            ranked=sorted(inputs,key=lambda name:new[name]-baseline[name])
            ties=[n for n in ranked if abs(new[n]-baseline[n])<0.01]
            selected=[ranked[0],ties[len(ties)//2],*ranked[-2:]]
            if args.c2_g and selected != CASES:
                raise ValueError(f"Unexpected C2-G contrast: {selected}")
            inputs={name:inputs[name] for name in selected}
        for arm in ("B0", "B1"):
            member, = [n for n in z.namelist() if n.endswith("_" + arm + "/results.csv")]
            refs[arm] = {r["file"]: r for r in csv.DictReader(io.StringIO(z.read(member).decode()))}
        meta = dict(executable=str(exe), assembly_sha256=digest(exe.with_suffix(".dll").read_bytes()),
                    checker_sha256=digest((ROOT/"tools/checker.py").read_bytes()), host=platform.node(),
                    solver_args=flags, jobs=4, timeout_s=120, manifest_sha256=MANIFEST, manifest_stride=args.stride,
                    cpp_build=json.loads(z.read("audit-results.json"))["provenance"])
        sources = recovery.prior_runs(args.reuse,meta)
        meta["reused_runs"] = [p.name for p in args.reuse]
        if args.contrast:
            meta["contrast_runs"]=[p.parent.name for p in args.contrast]
        if args.c2_g:
            import numpy
            import shapely
            meta.update(screen_arm=SCREEN[args.phase], input_sha256={n:digest(p.read_bytes()) for n,p in inputs.items()},
                        python=platform.python_version(), numpy=numpy.__version__, shapely=shapely.__version__,
                        geos=shapely.geos_version_string, os=platform.platform(),
                        bench_sha256=digest(Path(bench.__file__).read_bytes()), runner_sha256=digest(Path(__file__).read_bytes()),
                        construction_ceiling_s=12, improvement_cutoff_s=57, engineering_gate_s=110)
        (run/"meta.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
        binary = run / "binary"
        binary.mkdir()
        for file in [exe, exe.with_suffix(".dll"), exe.with_suffix(".deps.json"), exe.with_suffix(".runtimeconfig.json")]:
            shutil.copy2(file, binary)
        exe = binary / exe.name
        (run/"rows").mkdir()

        def solve(path):
            row = recovery.recover(path,run,sources) or bench.run_one(str(path), str(run/"out"), str(exe), flags, 120)
            saved = run/"rows"/path.name
            pending = saved.with_suffix(".tmp")
            pending.write_text(json.dumps(row),encoding="utf-8")
            pending.replace(saved)
            return row

        with ThreadPoolExecutor(max_workers=4) as pool:
            rows = list(pool.map(solve, inputs.values()))

        for row in rows:
            name = row["file"]
            try:
                proc = subprocess.run([str(exe), "--validate", str(inputs[name]), str(run/"out"/name)],
                                      capture_output=True, timeout=110)
                independent = json.loads(proc.stdout) if proc.stdout else {}
                checked = proc.returncode == 0 and independent.get("valid") is True
            except (subprocess.TimeoutExpired, OSError, json.JSONDecodeError) as error:
                independent, checked = {}, False
                row["vector_error"] = str(error)
            row["vector_n"], row["vector_WA"] = independent.get("n"), independent.get("WA")
            row["vector_valid"] = checked and independent.get("n") == row["n"]
            if args.c2_g:
                row["vector_valid"] &= (isinstance(row["vector_WA"], (int,float))
                                        and abs(row["vector_WA"] - row["WA"]) < 0.01)
            row["repository_valid"] = row["valid"]
            row["judge_valid"] = None
            d = json.loads(inputs[name].read_bytes())
            apply_penalty(row, d["L"]*d["W"])
            if args.c2_g:
                row["screen_pass"] = screen_pass(row)
            for arm, ref in refs.items():
                for key in ("n", "WA", "time_s"):
                    row[arm+"_"+key] = ref[name][key]
                row[arm+"_delta_WA"] = row["WA"] - float(ref[name]["WA"])
        bench.write_csv(str(run/"paired.csv"), rows)
        measured = [r["time_s"] for r in rows if r["time_s"] is not None]
        if len(measured)==len(rows):
            summary = bench.summarize(rows)
            summary["p95_process_s"] = statistics.quantiles(measured, n=100, method="inclusive")[94]
        else:
            summary = dict(files=len(rows),valid_pct=100*statistics.mean(r["valid"] for r in rows),
                           total_WA=sum(r["WA"] for r in rows),timeouts=sum(r["timeout"] for r in rows),
                           mean_time_s=None,max_time_s=None,p95_process_s=None)
        summary["timed_files"] = len(measured)
        if args.c2_g:
            summary["screen_pass"] = len(rows) == 4 and all(r["screen_pass"] for r in rows)
        summary["sets"] = sum(r["n"] for r in rows)
        if args.phase:
            summary["peak_working_set_bytes"] = max(int(r.get("solver_peak_working_set_bytes",0)) for r in rows)
            summary["within_run_set_gain"] = sum(int(r.get("solver_gain_n",0)) for r in rows)
            summary["within_run_WA_gain"] = sum(int(r.get("solver_gain_n",0))*float(r["A_set"]) for r in rows)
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
        if args.c2_g:
            return int(not summary["screen_pass"])
        return int(any(not r["valid"] or (r["time_s"] or 0)>110 for r in rows))


if __name__ == "__main__":
    sys.exit(main())
