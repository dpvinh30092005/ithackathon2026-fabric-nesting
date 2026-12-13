"""Paired contact-neighborhood ablation; independent checker via bench.run_one.

Prepare commits deterministic disjoint development/holdout samples before running.
Run alternates AB/BA per file/seed; each task runs both arms sequentially.
No parameter tuning on holdout. Default budget 20 seconds, two threads/process.
"""
from __future__ import annotations
import argparse, concurrent.futures as cf, csv, hashlib, json, math, random, subprocess, sys, time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
import bench
import numpy, shapely

def digest(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def prepare(path):
    files=sorted((ROOT/'data/raw/train').glob('set_*.json'))
    if len(files)!=1000: raise ValueError('Expected all 1000 training files')
    # Stratified by set area, not by observed solver outcome.
    files.sort(key=lambda p: (bench.bounds(json.loads(p.read_text()))['A_set'],p.name))
    rng=random.Random(271828); dev=[]; hold=[]
    for k in range(4):
        pool=files[k*250:(k+1)*250]; rng.shuffle(pool)
        dev.extend(p.name for p in pool[:3]); hold.extend(p.name for p in pool[3:13])
    doc={'selection':'4 quartiles of set area, Random(271828), 3 dev + 10 holdout per quartile',
         'dev':sorted(dev),'holdout':sorted(hold),'seeds':[17,29],
         'dataset_sha256':{p.name:digest(p) for p in files if p.name in dev+hold}}
    path.parent.mkdir(parents=True,exist_ok=True)
    if path.exists(): raise ValueError('Plan exists; do not overwrite pre-registration')
    path.write_text(json.dumps(doc,indent=2),encoding='utf-8')

def run(a):
    plan=json.loads(a.plan.read_text()); files=plan[a.split]; seeds=plan['seeds']
    solver=a.solver.resolve()
    if a.output.exists(): raise ValueError('Output already exists; preserve prior evidence')
    a.output.mkdir(parents=True)
    rows=[]; tasks=[(f,seed) for f in files for seed in seeds]
    metadata={'plan_sha256':digest(a.plan),'split':a.split,'solver_sha256':digest(solver),
              'expected_files':files,'candidate_mode':a.mode,'time_budget':a.time,'threads':a.threads,'jobs':a.jobs,'seeds':seeds,
              'checker':'tools/checker.py (numpy/Shapely)',
              'numpy':numpy.__version__,'shapely':shapely.__version__,
              'checker_sha256':digest(ROOT/'tools/checker.py'),'bench_sha256':digest(ROOT/'tools/bench.py'),
              'run_order':'AB/BA alternating by seed pair; two arms of a pair sequential',
              'revision':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
              'diff_sha256':hashlib.sha256(subprocess.check_output(['git','diff'],cwd=ROOT)).hexdigest(),
              'started':time.strftime('%Y-%m-%dT%H:%M:%S')}
    sources = sorted((ROOT/'solver/src').rglob('*.cpp')) + sorted((ROOT/'solver/src').rglob('*.hpp'))
    metadata['source_sha256'] = {str(p.relative_to(ROOT)):digest(p) for p in sources}
    metadata['runner_sha256'] = digest(__file__)
    subprocess.run(['git','diff','--output='+str((a.output/'source.patch').resolve())],cwd=ROOT,check=True)
    (a.output/'meta.json').write_text(json.dumps(metadata,indent=2),encoding='utf-8')
    def pair(task):
        f,seed=task; inp=ROOT/'data/raw/train'/f
        if digest(inp)!=plan['dataset_sha256'][f]: raise ValueError('Input changed')
        idx=tasks.index(task); arms=[0,1] if idx%2==0 else [1,0]; res=[]
        for mode in arms:
            out=a.output/f'seed{seed}_contact{mode}'; out.mkdir(exist_ok=True)
            args=['--threads',str(a.threads),'--time',str(a.time),'--seed',str(seed),
                  '--param','compress=0','--param',f'contactMoves={a.mode if mode else 0}']
            row=bench.run_one(str(inp),str(out),str(solver),args,a.time+15)
            row.update(seed=seed,contact=mode); res.append(row)
        return res
    with cf.ThreadPoolExecutor(max_workers=a.jobs) as ex:
        futs=[ex.submit(pair,t) for t in tasks]
        for fut in cf.as_completed(futs):
            pairrows=fut.result(); rows.extend(pairrows)
            print(f'{len(rows)//2}/{len(tasks)} pairs: '+str([(r['file'],r['seed'],r['contact'],r['n'],r['valid']) for r in pairrows]),flush=True)
            keys=sorted(set().union(*(r.keys() for r in rows)))
            with (a.output/'results.csv').open('w',newline='',encoding='utf-8') as f:
                w=csv.DictWriter(f,keys);w.writeheader();w.writerows(sorted(rows,key=lambda r:(r['file'],r['seed'],r['contact'])))
    if digest(solver) != metadata['solver_sha256']: raise ValueError('Solver changed during benchmark')
    print('Completed',len(rows),'checked runs',flush=True)

def main():
    p=argparse.ArgumentParser();p.add_argument('action',choices=['prepare','run']);p.add_argument('--plan',type=Path,default=ROOT/'research/contact_plan.json');p.add_argument('--split',choices=['dev','holdout','confirmation100'],default='dev');p.add_argument('--solver',type=Path,default=ROOT/'build/nest.exe');p.add_argument('--output',type=Path,default=ROOT/'runs/contact_dev');p.add_argument('--mode',type=int,choices=[1,2],default=1);p.add_argument('--time',type=float,default=20);p.add_argument('--threads',type=int,default=2);p.add_argument('--jobs',type=int,default=2);a=p.parse_args()
    if not math.isfinite(a.time) or a.time<=0 or a.threads<=0 or a.jobs<=0: p.error('Positive time/threads/jobs required')
    if a.action=='prepare':prepare(a.plan)
    else:run(a)
if __name__=='__main__':main()
