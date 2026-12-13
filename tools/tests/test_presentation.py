"""Integrity checks for the offline presentation deliverable, not visual rendering tests."""
import hashlib
import json
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[2]
PAGE = ROOT / 'docs/presentation/index.html'

class Links(HTMLParser):
    def __init__(self):
        super().__init__(); self.links=[]; self.ids=set()
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if a.get('id'):self.ids.add(a['id'])
        for key in ('href','src'):
            if a.get(key):self.links.append(a[key])

def test_presentation_links_resolve():
    p=Links();p.feed(PAGE.read_text(encoding='utf-8'))
    assert len(p.links)>30
    for link in p.links:
        if link.startswith(('http:','https:')):continue
        if link.startswith('#'):assert link[1:] in p.ids
        else:assert (PAGE.parent/unquote(link.split('#')[0])).is_file(),link

def test_presentation_manifest_identifies_evidence():
    data=json.loads((PAGE.parent/'manifest.json').read_text(encoding='utf-8'))
    assert data['checked_runs_in_saved_csvs']==352
    assert len(data['examples'])==4 and all(x['valid'] for x in data['examples'])
    assert {x['contact'] for x in data['examples']}=={0,1}
    for relative,digest in data['files'].items():
        assert hashlib.sha256((ROOT/relative).read_bytes()).hexdigest()==digest,relative

def test_presentation_saved_svgs_and_checks():
    svgs=list((PAGE.parent/'assets').glob('*.svg'))
    assert len(svgs)==4
    for path in svgs:assert ET.parse(path).getroot().tag.endswith('svg')
    reports=list((PAGE.parent/'assets').glob('*-check.json'))
    assert len(reports)==4
    assert all(json.loads(p.read_text(encoding='utf-8'))['valid'] for p in reports)

def test_orbit_report_and_layouts():
    import csv
    import sys
    sys.path.insert(0, str(ROOT / "tools"))
    from checker import check
    page = PAGE.with_name('orbit.html')
    parser = Links()
    parser.feed(page.read_text(encoding='utf8'))
    for link in parser.links:
        if link.startswith('#'):
            assert link[1:] in parser.ids
        else:
            assert (page.parent / link).is_file(), link
    folder = ROOT / 'research/shape_evidence/orbit_build'
    with (folder / 'results.csv').open() as fp:
        rows = list(csv.DictReader(fp))
    assert len(rows) == 80
    assert len({r['file'] for r in rows}) == 40
    faster = 0
    for file in {r['file'] for r in rows}:
        a,b = sorted((r for r in rows if r['file']==file), key=lambda r:r['arm'])
        assert (a['arm'], b['arm']) == ('base','orbit')
        assert a['n'] == b['n'] and a['WA'] == b['WA']
        faster += float(a['phase1']) > float(b['phase1'])
    assert faster == 37
    for row in rows[:2]:
        layout = folder / (row['arm']+'.json')
        assert hashlib.sha256(layout.read_bytes()).hexdigest() == row['output']
        result = check(json.loads((folder/row['file']).read_bytes()), json.loads(layout.read_bytes()))
        assert result['valid'] and result['n'] == int(row['n'])
