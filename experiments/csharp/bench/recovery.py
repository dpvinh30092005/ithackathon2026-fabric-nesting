"""Recover completed solver outputs without inferring missing process timings."""
import csv
import json
import shutil

import bench


def prior_runs(paths, meta):
    sources = []
    for path in paths:
        saved = json.loads((path/"meta.json").read_text())
        for key in ("assembly_sha256","checker_sha256","manifest_sha256","solver_args","host","jobs","timeout_s"):
            if saved[key] != meta[key]:
                raise ValueError(f"Incompatible {key} in {path}")
        paired = {}
        if (path/"paired.csv").exists():
            with (path/"paired.csv").open(newline="") as stream:
                paired = {r["file"]: r for r in csv.DictReader(stream)}
        sources.append((path,paired))
    return sources


def recover(path, run, sources):
    for source, paired in sources:
        layout = source/"out"/path.name
        log = layout.with_suffix(".log")
        if not layout.exists() or not log.exists():
            continue
        lines = log.read_text().strip().splitlines()
        kv = bench.parse_kv(lines[-1]) if lines else {}
        if "final_n" not in kv:
            continue
        raw = source/"rows"/path.name
        if raw.exists():
            row = json.loads(raw.read_text())
        else:
            inp = json.loads(path.read_bytes())
            checked = bench.check(inp,json.loads(layout.read_bytes()))
            bounds = bench.bounds(inp)
            n = checked["n"]
            if checked["valid"] and n != int(kv["final_n"]):
                raise ValueError(f"Archived checkpoint and final solver log disagree for {path.name}")
            saved = paired.get(path.name,{})
            row = dict(file=path.name, n=n, valid=checked["valid"], WA=checked["WA"],
                       utilization=round(checked["utilization"],6), ub=bounds["ub"], ub_gap=bounds["ub_gap"],
                       n_over_ub_gap=round(n/bounds["ub_gap"],6) if bounds["ub_gap"] else 0,
                       A_set=round(bounds["A_set"],6), n_errors=len(checked["errors"]),
                       first_error=next(iter(checked["errors"]),""), timeout=False,
                       time_s=float(saved["time_s"]) if saved.get("time_s") else None,
                       returncode=int(saved["returncode"]) if saved.get("returncode") else None)
            row.update({"solver_"+k:v for k,v in kv.items()})
        for artifact in (layout,log):
            shutil.copyfile(artifact,run/"out"/artifact.name)
        row["reused_from"] = source.name
        return row
    return None
