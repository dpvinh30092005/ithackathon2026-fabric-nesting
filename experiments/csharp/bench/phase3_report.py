"""Export existing Phase 3 run evidence. Never launches or scores a solver."""
import argparse
import csv
import hashlib
import json
import shutil
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[3]
LABELS = {"repeat": "C1-R", "lns": "C2-L", "adaptive": "C2-A", "adaptive-mix": "C2-A2", "lns-eject": "C2-E", "fidelity": "C2-F"}
LABELS.update({"lns-failure-random":"Uniform", "lns-failure-ranked":"Ranked"})
ARMS = ("Off", "Uniform", "Ranked")
PROFILE = """initial_n gain_n first_gain_s time_best_s peak_working_set_bytes clip_worker_s
repair_clip_calls repair_clip_worker_s repair_checks repair_candidates repair_nfp_requests repair_nfp_misses
partial_improvements failed_type_probes greedy_inserts failed_slots eligible_slots replacement_attempts
generated_poses blocker_queries free_poses distinct_actions empty_fallbacks replacements victims removed_area
blocker_worker_s cold_blocker_worker_s generation_worker_s selection_worker_s replacement_repair_worker_s
replacement_complete direct_gains inherited_gains direct_partial inherited_partial""".split()


def records(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def write(path, rows):
    if not rows:
        return
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)


def screen_gate(modes):
    scores = {}
    safe = True
    for arm in ARMS:
        rows = list(modes[arm].values())
        safe &= len(rows) == 4
        for r in rows:
            safe &= (all(r.get(k) == "True" for k in ("valid","repository_valid","vector_valid","screen_pass"))
                     and r.get("returncode") == "0" and r.get("timeout") == "False"
                     and bool(r.get("time_s")) and 0 < float(r["time_s"]) <= 110)
        scores[arm] = dict(sets=sum(int(r["n"]) for r in rows), WA=sum(float(r["WA"]) for r in rows),
                           replacements=sum(int(r.get("solver_replacements") or 0) for r in rows))
    off, uniform, ranked = (scores[k] for k in ARMS)
    def improves(score):
        return (safe and score["replacements"] > 0 and score["sets"] > off["sets"]
                and score["WA"] < off["WA"] - 0.01)
    return dict(execution_gate=safe, scores=scores, uniform_over_off=improves(uniform),
                ranked_over_off=improves(ranked), ranked_followup=improves(ranked) and ranked["WA"] <= uniform["WA"],
                ranking_superior=improves(ranked) and ranked["WA"] < uniform["WA"] - 0.01)


def screen_export(dest, modes):
    if set(modes) != set(ARMS):
        raise ValueError("Expected fresh Off, Uniform and Ranked")
    profile, deltas = [], []
    for arm in ARMS:
        for name,r in modes[arm].items():
            row = dict(mode=arm, file=name)
            for key in ("n","WA","time_s","returncode","timeout","repository_valid","vector_valid","screen_pass"):
                row[key] = r.get(key)
            for key in PROFILE:
                row[key] = r.get("solver_"+key)
            for key in ("attempts","complete","gains","seconds"):
                values = r.get("solver_op_"+key)
                row["op_"+key] = sum(map(float,values.split(","))) if values else None
            profile.append(row)
            for ref in ARMS:
                if arm == ref: continue
                prior = modes[ref][name]
                deltas.append(dict(file=name,mode=arm,reference=ref,delta_n=int(r["n"])-int(prior["n"]),
                                   delta_WA=float(r["WA"])-float(prior["WA"])))
    write(dest/"profile.csv",profile)
    write(dest/"deltas.csv",deltas)
    (dest/"screen.json").write_text(json.dumps(screen_gate(modes),indent=2),encoding="utf-8")


def export(directories, dest):
    metadata = [json.loads((source / "meta.json").read_bytes()) for source in directories]
    screen = any("screen_arm" in m for m in metadata)
    if screen:
        from phase2 import SCREEN, CASES, MANIFEST
        if len(metadata) != 3 or {m.get("screen_arm") for m in metadata} != set(ARMS):
            raise ValueError("C2-G requires exactly three distinct arms")
        for source,m in zip(directories,metadata):
            args = m["solver_args"]
            if (args[:-1] != ["--time","60","--threads","2","--seed","1","--phase"] or
                    SCREEN[args[-1]] != m["screen_arm"] or m["reused_runs"] or m["jobs"] != 4 or
                    m["timeout_s"] != 120 or m["manifest_sha256"] != MANIFEST or
                    [r["file"] for r in records(source/"paired.csv")] != CASES or
                    hashlib.sha256((source/"binary/Nesting.dll").read_bytes()).hexdigest() != m["assembly_sha256"]):
                raise ValueError(f"Invalid C2-G configuration in {source}")
            for key in ("host","assembly_sha256","input_sha256","checker_sha256","bench_sha256","runner_sha256",
                        "python","numpy","shapely","geos","construction_ceiling_s","improvement_cutoff_s","contrast_runs"):
                if m[key] != metadata[0][key]:
                    raise ValueError(f"Unmatched {key}")
    dest.mkdir(parents=True, exist_ok=not screen)
    summaries, operators, cohorts = [], [], {}
    for source,meta in zip(directories,metadata):
        summary = json.loads((source / "summary.json").read_bytes())
        args = meta["solver_args"]
        mode = args[args.index("--phase") + 1]
        rows = records(source / "paired.csv")
        label = meta.get("screen_arm",LABELS[mode])
        cohort = "full" if len(rows) == 30 else "contrast" if meta.get("contrast_runs") else "diagnostic"
        output = dest / cohort / label
        output.mkdir(parents=True, exist_ok=True)
        for file in ["summary.json", "meta.json", "paired.csv"]:
            shutil.copyfile(source / file, output / file)
        cohorts.setdefault(cohort, {})[label] = {r["file"]: r for r in rows}
        totals = dict(cohort=cohort, mode=label, run=source.name, files=len(rows), sets=summary["sets"],
                      scored_WA=summary["total_WA"], valid=sum(r["repository_valid"]=="True" and r["vector_valid"]=="True" for r in rows),
                      timeouts=summary["timeouts"], mean_s=summary["mean_time_s"], p95_s=summary["p95_process_s"],
                      max_s=summary["max_time_s"], mean_best_s=summary["mean_time_best_s"],
                      peak_MiB=summary["peak_working_set_bytes"]/2**20,
                      gained_sets=summary["within_run_set_gain"], gained_WA=summary["within_run_WA_gain"],
                      c1_wtl="/".join(map(str,summary["C1_wins_ties_losses"])),
                      b0_wtl="/".join(map(str,summary["B0_wins_ties_losses"])),
                      b1_wtl="/".join(map(str,summary["B1_wins_ties_losses"])))
        totals["timed_files"] = sum(bool(r.get("time_s")) for r in rows)
        for key in ["repair_clip_worker_s","repair_checks","partial_improvements","failed_type_probes","refine_probes","refine_fits","contact_probes","contact_fits",
                    "restarts","ejections","direct_contacts","missed_contacts"]:
            values = [float(r["solver_"+key]) for r in rows if r.get("solver_"+key)]
            totals["mean_"+key] = mean(values) if values else ""
        summaries.append(totals)
        if any(not r.get("solver_op_attempts") for r in rows):
            continue
        for i in range(len(rows[0]["solver_op_attempts"].split(","))):
            repair_count = 3 if mode in ("adaptive","adaptive-mix","fidelity") else 2
            def value(row, key):
                return float(row["solver_op_"+key].split(",")[i])
            operators.append(dict(cohort=cohort, mode=label, destroy=["random","frontier","cluster"][i%3],
                                  repair=["BLF","best fit","regret-2"][i//3%repair_count],
                                  removal=[.05,.10,.20][i//(repair_count*3)], attempts=int(sum(value(r,"attempts") for r in rows)),
                                  completed=int(sum(value(r,"complete") for r in rows)),
                                  published=int(sum(value(r,"gains") for r in rows)),
                                  WA_gain=sum(value(r,"gains")*float(r["A_set"]) for r in rows),
                                  worker_s=sum(value(r,"seconds") for r in rows)))
    write(dest/"comparison.csv",summaries)
    write(dest/"operators.csv",operators)
    comparisons=[]
    for cohort, modes in cohorts.items():
        first = next(iter(modes.values()))
        if any(set(m)!=set(first) for m in modes.values()):
            raise ValueError("Cannot compare different inputs")
        paired=[]
        for name,r in first.items():
            row={"file":name}
            for ref in ("C1","B0","B1"):
                row[ref+"_n"],row[ref+"_WA"]=r[ref+"_n"],r[ref+"_WA"]
            for label,lookup in modes.items():
                row[label+"_n"],row[label+"_WA"]=lookup[name]["n"],lookup[name]["WA"]
            paired.append(row)
        write(dest/cohort/"paired-arms.csv",paired)
        for label,lookup in modes.items():
            for ref in (ARMS if screen else ("C1","C1-R","C2-L","C2-A","B0","B1")):
                if ref==label: continue
                prior=modes.get(ref,cohorts.get("full",{}).get(ref))
                if prior is None and ref+"_WA" not in next(iter(lookup.values())): continue
                delta=[float(r["WA"])-float(prior[name]["WA"] if prior is not None else r[ref+"_WA"])
                       for name,r in lookup.items()]
                comparisons.append(dict(cohort=cohort,mode=label,reference=ref,delta_WA=sum(delta),
                                        wins=sum(d<=-0.01 for d in delta),ties=sum(abs(d)<0.01 for d in delta),
                                        losses=sum(d>=0.01 for d in delta)))
                if screen:
                    comparisons[-1]["delta_n"] = sum(int(r["n"])-int(prior[name]["n"]) for name,r in lookup.items())
    write(dest/"pairwise.csv",comparisons)
    if screen:
        screen_export(dest,cohorts["contrast"])


if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("runs",nargs="+",type=Path)
    p.add_argument("--dest",type=Path,default=ROOT/"docs/benchmarks/phase3-csharp")
    a=p.parse_args()
    export(a.runs,a.dest)
