"""Regenerate docs/presentation/orbit.html from the three retained CSVs (stdlib)."""
import csv
import json
import random
from pathlib import Path
from statistics import mean
from string import Template

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'research/shape_evidence'


def study(name):
    folder = DATA / name
    meta = json.loads((folder / 'meta.json').read_text())
    arm = name.split('_')[0]
    with (folder / 'results.csv').open() as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 80 and all(r['valid'] == 'True' and r['timeout'] == 'False' for r in rows)
    index = {(r['file'], r['arm']): r for r in rows}
    assert len(index) == 80 and len(meta['inputs']) == 40
    return [(index[f, 'base'], index[f, arm]) for f in meta['inputs']]


def total(pairs, key, side):
    return sum(float(pair[side][key]) for pair in pairs)


def interval(values):
    rng = random.Random(817)
    means = sorted(mean(rng.choices(values, k=len(values))) for _ in range(10000))
    return means[249], means[9749]


def build():
    pairs = study('orbit_build')
    short = study('shape_short')
    full = study('combined_confirm')
    assert {a['file'] for a,b in pairs} == {a['file'] for a,b in full}
    assert not {a['file'] for a,b in pairs}.intersection(a['file'] for a,b in short)
    assert all(a['n'] == b['n'] and a['WA'] == b['WA'] for a,b in pairs)
    assert all(r['ran']=='16' and r['cut']=='0' for pair in pairs for r in pair)
    times = [total(pairs,'phase1',i) for i in (0,1)]
    nfps = [total(pairs,'nfps',i) for i in (0,1)]
    savings = [float(a['phase1']) - float(b['phase1']) for a,b in pairs]
    lo, hi = interval(savings)
    print('Phase 1:',times,nfps,mean(savings),lo,hi)
    chart = []
    for (a,b), diff in sorted(zip(pairs,savings),key=lambda z:z[1],reverse=True):
        style = 'gain' if diff > 0 else 'loss'
        chart.append(f'''<tr><th>{int(a['file'][4:10]):03}</th><td>{a['phase1']}</td><td>{b['phase1']}</td>
          <td class="{style}">{diff:+.3f}</td><td class="plot"><i class="{style}" style="width:{abs(diff)/max(map(abs,savings))*100:.2f}%"></i></td><td>{a['n']}</td></tr>''')
    table = []
    for name, label, group in [('orbit_build','Chỉ xoay NFP · phase 1',pairs), ('shape_short','Thứ tự + chọn dải · 8 s',short), ('combined_confirm','Kết hợp · 12 s',full)]:
        wa, wb = [total(group,'WA',i) for i in (0,1)]
        n, m = [int(total(group,'n',i)) for i in (0,1)]
        delta = [int(b['n'])-int(a['n']) for a,b in group]
        wins = sum(d>0 for d in delta)
        losses = sum(d<0 for d in delta)
        prefix = '../../research/shape_evidence/' + name
        print(name,n,m,wa,wb,100*(wb/wa-1),wins,losses,'WA saving/file CI',interval([float(a['WA'])-float(b['WA']) for a,b in group]))
        table.append(f'''<tr><th>{label}</th><td>{n} → {m}</td><td>{100*(wb/wa-1):+.2f}%</td>
        <td>{wins} / {losses} / {delta.count(0)}</td><td><a href="{prefix}/results.csv">CSV</a> · <a href="{prefix}/meta.json">Cấu hình</a></td></tr>''')
    page = Template(Path(__file__).with_name('orbit.template.html').read_text(encoding='utf8'))
    output = page.substitute(percent=f'{100*(1-times[1]/times[0]):.2f}'.replace('.',','),
                             width=f'{100*times[1]/times[0]:.2f}', faster=sum(d>0 for d in savings), chart=''.join(chart), table=''.join(table),
                             low=f'{lo:.3f}', high=f'{hi:.3f}', t0=f'{times[0]:.3f}', t1=f'{times[1]:.3f}',
                             n0=int(nfps[0]), n1=int(nfps[1]), sets=int(total(pairs,'n',0)))
    (ROOT/'docs/presentation/orbit.html').write_bytes(output.encode())


if __name__ == '__main__':
    build()
