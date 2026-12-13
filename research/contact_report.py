"""Report pre-registered paired runs, resampling FILES (not file/seed pseudo-replicates).
Positive gain is baseline WA minus candidate WA. Descriptive percentile bootstrap;
not proof beyond this sample/budget. Refuses missing, duplicate, invalid or changed geometry rows.
"""
from __future__ import annotations
import argparse,csv,hashlib,json,math,random,statistics,re
from pathlib import Path

def summarize(path:Path):
    rows=list(csv.DictReader((path/'results.csv').open(encoding='utf-8')))
    meta=json.loads((path/'meta.json').read_text(encoding='utf-8'))
    pairs={}
    for r in rows:
        key=(r['file'],int(r['seed']));mode=int(r['contact'])
        if mode not in (0,1) or mode in pairs.setdefault(key,{}): raise ValueError('Duplicate/invalid arm')
        for col in ['WA','A_set','sheet_area','n','time_s']:
            if not math.isfinite(float(r[col])) or float(r[col])<0:raise ValueError('Invalid numeric data')
        pairs[key][mode]=r
    timing_by_file={}
    by_file={}; bw=cw=bn=cn=invalid=timeouts=0; better=worse=same=0
    for (f,seed),pair in sorted(pairs.items()):
        if set(pair)!={0,1}:raise ValueError('Incomplete pair')
        a,b=pair[0],pair[1]
        if a['A_set']!=b['A_set'] or a['sheet_area']!=b['sheet_area']:raise ValueError('Geometry mismatch')
        invalid+=sum(r['valid']!='True' for r in (a,b));timeouts+=sum(r['timeout']=='True' for r in (a,b))
        gain=float(a['WA'])-float(b['WA']);dn=int(b['n'])-int(a['n'])
        by_file.setdefault(f,[]).append((gain,dn,seed))
        # Secondary metric fixed independently of final n: area under incumbent set count
        # over [0,budget]. Rewards reaching legal complete-set solutions earlier, not shorter
        # infeasible strips. Explicitly secondary: cannot override a worse final WA.
        auc=[]
        for mode in [0,1]:
            log=path/f'seed{seed}_contact{mode}'/(Path(f).stem+'.log')
            if not log.exists() or 'time_budget' not in meta:break
            text=log.read_text(encoding='utf-8',errors='replace')
            m=re.search(r'nest: phase1 ([0-9.]+) s',text)
            if not m:break
            events=[(float(m[1]),int(pair[mode].get('solver_n0') or 0))]
            events += [(float(t),int(n)) for n,t in re.findall(r'nest: phase2 N=(\d+) by worker .*? at t=([0-9.]+) s',text)]
            prev=0.;count=0;area=0.;budget=float(meta['time_budget'])
            for t,n in sorted(events):
                t=min(budget,max(prev,t));area+=(t-prev)*count;prev=t;count=max(count,n)
            area+=(budget-prev)*count;auc.append(area)
        if len(auc)==2:timing_by_file.setdefault(f,[]).append(auc[1]-auc[0])
        bw+=float(a['WA']);cw+=float(b['WA']);bn+=int(a['n']);cn+=int(b['n'])
        if gain>.01:better+=1
        elif gain<-.01:worse+=1
        else:same+=1
    if 'expected_files' in meta and set(by_file)!=set(meta['expected_files']):raise ValueError('Incomplete file coverage')
    seeds=set(meta['seeds'])
    if not pairs or any(len(v)!=len(seeds) or {x[2] for x in v}!=seeds for v in by_file.values()):raise ValueError('Missing seed coverage')
    if invalid or timeouts: raise ValueError(f'Invalid={invalid}, timeout={timeouts}; do not promote')
    gains=[statistics.mean(x[0] for x in v) for v in by_file.values()]
    rng=random.Random(8675309);boot=sorted(sum(rng.choice(gains) for _ in gains) for _ in range(10000))
    ci=[boot[250],boot[9749]]
    per_seed={str(s):sum(float(p[0]['WA'])-float(p[1]['WA']) for (f,k),p in pairs.items() if k==s) for s in sorted(seeds)}
    return {'secondary_incumbent_set_seconds_gain':sum(statistics.mean(v) for v in timing_by_file.values()) if timing_by_file else None,'files':len(by_file),'pairs':len(pairs),'runs':len(rows),'baseline_WA':bw,'candidate_WA':cw,
            'WA_gain':bw-cw,'WA_reduction_percent':(100*(bw-cw)/bw if bw else 0.0),'baseline_sets':bn,'candidate_sets':cn,
            'sets_gain':cn-bn,'pair_better_worse_same':[better,worse,same],
            'gain_by_seed':per_seed,'mean_over_seeds_total_WA_gain':sum(gains),
            'file_cluster_bootstrap_95pct_total_gain':ci,
            'per_file':[{'file':f,'mean_WA_gain':statistics.mean(x[0] for x in v),'sets_gain_all_seeds':sum(x[1] for x in v)} for f,v in sorted(by_file.items())],
            'results_csv_sha256':hashlib.sha256((path/'results.csv').read_bytes()).hexdigest(),
            'meta':meta,'limitations':'Same-sample descriptive CI; two seeds; limited budget/compiler; no hidden-test or 100s generalization.'}

def main():
    p=argparse.ArgumentParser();p.add_argument('run',type=Path);a=p.parse_args();d=summarize(a.run)
    text=json.dumps(d,indent=2);(a.run/'summary.json').write_text(text,encoding='utf-8');print(text)
if __name__=='__main__':main()
