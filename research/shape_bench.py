"""Fixed split, paired benchmark. Run from repository root, with tools dependencies."""
import concurrent.futures as cf
import csv
import hashlib
import json
import re
from pathlib import Path
import sys

sys.path.insert(0, 'tools')
import bench


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    exe = Path(sys.argv[1]).resolve()
    study = sys.argv[2]
    budget, count, phase = {'short': (8, 40, False), 'build': (20, 40, True),
                            'confirm': (12, 40, False)}[study]
    data = Path('data/raw/train')
    old = json.loads(Path('research/contact_plan.json').read_text())['dataset_sha256']
    pool = sorted((p for p in data.glob('set_*.json') if p.name not in old),
                  key=lambda p: hashlib.sha256(('shape-v1:' + p.name).encode()).digest())
    assert len(pool) == 948
    start = 0 if study == 'short' else 40
    sample = pool[start:start+count]
    arm_b = 'shape' if study == 'short' else 'orbit'
    flag = '--shape-order' if study == 'short' else '--orbit-nfp'
    if study == 'confirm':
        arm_b, flag = 'combined', '--shape-order --orbit-nfp'
    root = Path('runs/' + arm_b + '_' + study)
    root.mkdir()
    args = ['--threads', '2', '--seed', '17', '--time', str(budget)]
    if phase:
        args.append('--phase1-only')
    meta = dict(args=args, jobs=3, solver=digest(exe), candidate=flag,
                inputs={p.name: digest(p) for p in sample}, checker=digest(Path('tools/checker.py')))
    (root/'meta.json').write_text(json.dumps(meta, indent=2))
    for arm in ['base', arm_b]:
        (root/arm).mkdir()

    def pair(index):
        p = sample[index]
        rows = {}
        for arm in (['base',arm_b] if index % 2 == 0 else [arm_b,'base']):
            out = root/arm
            opts = args + (flag.split() if arm == arm_b else [])
            r = bench.run_one(str(p), str(out), str(exe), opts, budget+10)
            assert r['valid'] and not r['timeout'] and not r['returncode'], r
            log = (out/p.with_suffix('.log').name).read_text()
            t, ran, cut, nfps = re.search(r'phase1 ([0-9.]+) s, variants ran=(\d+) cut=(\d+).*? nfp=(\d+)', log).groups()
            reused = re.search(r'orbit_reused=(\d+)', log)
            rows[arm] = dict(index=index, phase1=t, ran=ran, cut=cut, nfps=nfps,
                             reused=reused[1] if reused else 0, file=p.name, arm=arm, n=r['n'], n0=r['solver_n0'],
                             WA=r['WA'], seconds=r['time_s'], valid=r['valid'], timeout=r['timeout'],
                             output=digest(out/p.name))
        return rows

    with cf.ThreadPoolExecutor(3) as pool_exec, (root/'results.csv').open('w', newline='') as fp:
        for i, rows in enumerate(pool_exec.map(pair, range(count))):
            if not i:
                writer = csv.DictWriter(fp, fieldnames=rows['base'].keys())
                writer.writeheader()
            writer.writerows(rows.values())
            fp.flush()
            print(i, sample[i].name, [(r['n0'], r['n']) for r in rows.values()], flush=True)
    assert digest(exe) == meta['solver']


if __name__ == '__main__':
    main()
