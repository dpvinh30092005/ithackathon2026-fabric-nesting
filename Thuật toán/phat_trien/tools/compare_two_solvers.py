"""Run two frozen solvers simultaneously on identical JSON input files."""
from concurrent.futures import ThreadPoolExecutor, as_completed
from concurrent.futures import ThreadPoolExecutor as PairExecutor
import argparse
import csv
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import shutil
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tools"))
import bench

DATA=ROOT/"data/leader_vs_contact_20261214"
SPLIT=ROOT/"research/leader_vs_contact_split_20261214.json"
OUT=ROOT/"runs/leader_vs_contact_20261214"
TIME=20.0
THREADS=1
JOBS=16 # 8 paired cases at once, two single-threaded solvers per case.
SEED=1
SHEET=(6000,1500)
FROZEN_LEADER_BINARY_SHA256="666a308e89edef55533afcac7718e7ff6fc4e2edf8eb6b732b7f5ed172d76f07"
PROGRAMS={
    "leader": {"path":ROOT/"build/nest_baseline.exe", "args":["--time","20","--threads","1","--seed","1"]},
    "contact": {"path":ROOT/"build/nest_contact.exe", "args":["--time","20","--threads","1","--seed","1","--variants","32",
        "--param","startSort=1","--param","contactSamples=2"]},
}


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def atomic_json(path,value):
    path=Path(path);tmp=path.with_suffix(path.suffix+".tmp")
    tmp.write_text(json.dumps(value,indent=2,ensure_ascii=True)+"\n",encoding="utf-8")
    os.replace(tmp,path)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir",type=Path,default=DATA)
    parser.add_argument("--split-file",type=Path,default=SPLIT)
    parser.add_argument("--output-dir",type=Path,default=OUT)
    parser.add_argument("--time",type=float,default=TIME)
    args=parser.parse_args()
    data_dir=args.data_dir.resolve();split_path=args.split_file.resolve();out_dir=args.output_dir.resolve();budget=args.time
    # The original leader build takes Windows ANSI argv/path strings. Stage exact input
    # bytes in an ASCII path, and reject unsafe locations before launching any solver.
    for path in (data_dir,split_path,out_dir):
        if not str(path).isascii():
            raise ValueError(f"Original leader build requires ASCII input/output paths: {path}")
    if not (0<budget<=120):raise ValueError("--time must be in (0,120]")
    if digest(PROGRAMS["leader"]["path"]) != FROZEN_LEADER_BINARY_SHA256:
        raise ValueError("leader executable differs from the frozen hash-verified upstream build")
    split=json.loads(split_path.read_text(encoding="utf-8"))
    manifest=json.loads((split_path.parent/"manifest.json").read_text(encoding="utf-8"))
    records={r["file"]:r for r in manifest["records"]}
    for group in ("train","holdout"):
        if len(split[group])!=400 or len(set(split[group]))!=400:raise ValueError(f"{group} needs exactly400 distinct files")
    if set(split["train"])&set(split["holdout"]):raise ValueError("train/holdout overlap")
    if set(records)!=set(split["train"]+split["holdout"]):raise ValueError("manifest/split file mismatch")
    for name,rec in records.items():
        path=data_dir/name
        if digest(path)!=rec["sha256"]:raise ValueError(f"input hash changed: {name}")
        inp=json.loads(path.read_text(encoding="utf-8"))
        if [inp["L"],inp["W"]]!=list(SHEET):
            # Multi-size comparisons intentionally retain each JSON's own L/W.
            if [inp["L"],inp["W"]]!=[rec["L"],rec["W"]]:raise ValueError(f"fabric differs from its manifest: {name}")
    out_dir.mkdir(parents=True,exist_ok=True)
    protocol={"started_utc":datetime.now(timezone.utc).isoformat(),"table_manifest_sha256":digest(split_path.parent/"manifest.json"),
        "split_sha256":digest(split_path),"sheet_dimensions_per_input_preserved":True,"budget_s_per_solver":budget,
        "threads_per_solver":THREADS,"seed":SEED,"parallel_pairs":JOBS//2,"total_solver_processes":JOBS,
        "scheduling":"for each input, leader and contact processes start concurrently; pair results are committed together",
        "programs":{k:{"path":str(v["path"]),"sha256":digest(v["path"]),"args":v["args"]} for k,v in PROGRAMS.items()},
        "input_sha256":{name:rec["sha256"] for name,rec in records.items()}}
    protocol_path=out_dir/"protocol.json"
    if protocol_path.exists():
        previous=json.loads(protocol_path.read_text(encoding="utf-8"))
        for key in ("table_manifest_sha256","split_sha256","budget_s_per_solver","threads_per_solver","seed","programs","input_sha256"):
            if previous[key]!=protocol[key]:raise ValueError(f"resume protocol changed: {key}")
    else:atomic_json(protocol_path,protocol)
    for group in ("train","holdout"):
        for name,program in PROGRAMS.items():
            folder=out_dir/group/name
            folder.mkdir(parents=True,exist_ok=True)
            metadata={"group":group,"solver":str(program["path"]),"solver_sha256":digest(program["path"]),
                "solver_args":program["args"],"input_sha256":{n:records[n]["sha256"] for n in split[group]},
                "fabric_dimensions_mm":{n:[records[n]["L"],records[n]["W"]] for n in split[group]},
                "time_budget_s":budget,"threads":THREADS,"solver_seed":SEED,
                "pair_concurrency":JOBS//2,"description":"fixed paired baseline; original solver binary is verified against the frozen upstream build"}
            mp=folder/"meta.json"
            if mp.exists() and json.loads(mp.read_text(encoding="utf-8")) != metadata:
                raise ValueError(f"run metadata changed: {mp}")
            if not mp.exists():atomic_json(mp,metadata)
    all_rows={}
    for group in ("train","holdout"):
        all_rows[group]={}
        for algorithm,program in PROGRAMS.items():
            folder=out_dir/group/algorithm
            (folder/"out").mkdir(parents=True,exist_ok=True)
            journal=folder/"rows.json"
            rows=json.loads(journal.read_text(encoding="utf-8")) if journal.exists() else []
            all_rows[group][algorithm]={r["file"]:r for r in rows}
    # A worker owns a whole input pair. It starts leader and candidate together, then
    # commits both results before moving to another case. Eight pair-workers × two
    # single-thread solvers = at most 16 solver processes, with no sequential baseline pass.
    pair_jobs=[]
    for group in ("train","holdout"):
        for name in split[group]:
            if all(name in all_rows[group][algorithm] for algorithm in PROGRAMS):continue
            pair_jobs.append((group,name))
    def run_pair(pair):
        group,name=pair
        def command(algorithm):
            program=PROGRAMS[algorithm]
            folder=out_dir/group/algorithm
            return bench.run_one(str(data_dir/name),str(folder/"out"),str(program["path"]),program["args"],budget+30)
        with PairExecutor(max_workers=2) as pair_pool:
            futures={algorithm:pair_pool.submit(command,algorithm) for algorithm in PROGRAMS}
            return {algorithm:future.result() for algorithm,future in futures.items()}
    print(f"Paired campaign: {len(split['train'])} train + {len(split['holdout'])} holdout; "
          f"{len(pair_jobs)} paired inputs remaining, max {JOBS//2} pairs / {JOBS} single-thread solvers",flush=True)
    completed=0
    with ThreadPoolExecutor(max_workers=JOBS//2) as pool:
        pending={pool.submit(run_pair,pair):pair for pair in pair_jobs}
        for future in as_completed(pending):
            group,name=pending[future];pair_rows=future.result()
            for algorithm,row in pair_rows.items():all_rows[group][algorithm][name]=row
            completed+=1
            if completed%8==0 or any(not row["valid"] or row["timeout"] for row in pair_rows.values()):
                print(f"{completed}/{len(pair_jobs)} paired cases completed; last={group}/{name}; "
                      f"leader n={pair_rows['leader']['n']} valid={pair_rows['leader']['valid']}; "
                      f"contact n={pair_rows['contact']['n']} valid={pair_rows['contact']['valid']}",flush=True)
            for config in PROGRAMS:
                folder=out_dir/group/config;current=all_rows[group][config]
                ordered=[current[n] for n in split[group] if n in current]
                atomic_json(folder/"rows.json",ordered);bench.write_csv(str(folder/"results.csv"),ordered)
    summaries={}
    for group in ("train","holdout"):
        metrics={}
        for algorithm in PROGRAMS:
            rows=[all_rows[group][algorithm][n] for n in split[group]]
            summary=bench.summarize(rows)
            atomic_json(out_dir/group/algorithm/"summary.json",summary)
            metrics[algorithm]=summary
        base={r["file"]:r for r in (all_rows[group]["leader"][n] for n in split[group])}
        candidate={r["file"]:r for r in (all_rows[group]["contact"][n] for n in split[group])}
        deltas=[{"file":n,"delta_n":candidate[n]["n"]-base[n]["n"],
                 "WA_saved":float(base[n]["WA"])-float(candidate[n]["WA"])} for n in base]
        savings=sum(r["WA_saved"] for r in deltas);reference=metrics["leader"]["total_WA"]
        wins=sum(x["WA_saved"]>=0.01 for x in deltas);losses=sum(x["WA_saved"]<=-0.01 for x in deltas)
        metrics["comparison"]={"delta_total_n":sum(x["delta_n"] for x in deltas),"WA_saved":savings,
            "WA_saved_pct":100*savings/reference if reference else None,"wins":wins,"losses":losses,
            "same":len(deltas)-wins-losses,"top_gains":sorted(deltas,key=lambda x:-x["WA_saved"])[:10],
            "top_losses":sorted(deltas,key=lambda x:x["WA_saved"])[:10]}
        summaries[group]=metrics
    atomic_json(out_dir/"results_summary.json",{"protocol":protocol,"groups":summaries,
        "all_inputs_valid":all(s["valid_pct"]==100 and s["timeouts"]==0 for g in summaries.values() for k,s in g.items() if k!="comparison")})
    print(json.dumps(summaries,indent=2),flush=True)


if __name__=="__main__":main()
