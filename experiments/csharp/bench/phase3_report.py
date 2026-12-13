"""Export existing Phase 3 run evidence. Never launches or scores a solver."""
import argparse
import csv
import json
import shutil
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[3]
LABELS = {"repeat": "C1-R", "lns": "C2-L", "adaptive": "C2-A", "adaptive-mix": "C2-A2", "lns-eject": "C2-E", "fidelity": "C2-F"}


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


def export(directories, dest):
    dest.mkdir(parents=True, exist_ok=True)
    summaries, operators, cohorts = [], [], {}
    for source in directories:
        meta = json.loads((source / "meta.json").read_bytes())
        summary = json.loads((source / "summary.json").read_bytes())
        args = meta["solver_args"]
        mode = args[args.index("--phase") + 1]
        rows = records(source / "paired.csv")
        label = LABELS[mode]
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
        if "solver_op_attempts" not in rows[0]:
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
            for ref in ("C1","C1-R","C2-L","C2-A","B0","B1"):
                if ref==label: continue
                prior=modes.get(ref,cohorts.get("full",{}).get(ref))
                if prior is None and ref+"_WA" not in next(iter(lookup.values())): continue
                delta=[float(r["WA"])-float(prior[name]["WA"] if prior is not None else r[ref+"_WA"])
                       for name,r in lookup.items()]
                comparisons.append(dict(cohort=cohort,mode=label,reference=ref,delta_WA=sum(delta),
                                        wins=sum(d<=-0.01 for d in delta),ties=sum(abs(d)<0.01 for d in delta),
                                        losses=sum(d>=0.01 for d in delta)))
    write(dest/"pairwise.csv",comparisons)


if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("runs",nargs="+",type=Path)
    p.add_argument("--dest",type=Path,default=ROOT/"docs/benchmarks/phase3-csharp")
    a=p.parse_args()
    export(a.runs,a.dest)
