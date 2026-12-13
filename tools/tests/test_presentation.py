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