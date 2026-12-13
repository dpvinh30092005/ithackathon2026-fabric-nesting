"""Tests for paired-contact result aggregation; deliberately no performance assertions."""
import importlib.util
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location('contact_report', ROOT/'research/contact_report.py')
report = importlib.util.module_from_spec(spec)
spec.loader.exec_module(report)

def write_run(tmp_path, lines):
    (tmp_path/'meta.json').write_text(json.dumps({'seeds':[17,29]}))
    (tmp_path/'results.csv').write_text('file,seed,contact,WA,A_set,sheet_area,n,time_s,valid,timeout\n'+'\n'.join(lines))

def test_paired_contact_report_clusters_seeds(tmp_path):
    write_run(tmp_path,[f'a,{seed},{mode},{100-10*mode},10,200,{10+mode},1,True,False' for seed in [17,29] for mode in [0,1]])
    d=report.summarize(tmp_path)
    assert d['files']==1 and d['pairs']==2 and d['runs']==4
    assert d['WA_gain']==20 and d['sets_gain']==2
    assert d['mean_over_seeds_total_WA_gain']==10
    assert d['file_cluster_bootstrap_95pct_total_gain']==[10,10]

@pytest.mark.parametrize('lines',[
    ['a,17,0,100,10,200,10,1,True,False'],
    ['a,17,0,100,10,200,10,1,True,False']*2,
    [f'a,{s},{m},100,10,200,10,1,False,False' for s in [17,29] for m in [0,1]],
    [f'a,{s},{m},nan,10,200,10,1,True,False' for s in [17,29] for m in [0,1]],
])
def test_paired_contact_report_rejects_bad_evidence(tmp_path,lines):
    write_run(tmp_path,lines)
    with pytest.raises(ValueError): report.summarize(tmp_path)


def test_contact_report_refuses_incomplete_expected_files(tmp_path):
    write_run(tmp_path,[f'a,{s},{m},100,10,200,10,1,True,False' for s in [17,29] for m in [0,1]])
    (tmp_path/'meta.json').write_text(json.dumps({'seeds':[17,29],'expected_files':['a','b']}))
    with pytest.raises(ValueError,match='Incomplete file coverage'):report.summarize(tmp_path)


def test_contact_report_perfect_zero_waste(tmp_path):
    write_run(tmp_path,[f'a,{s},{m},0,10,200,20,1,True,False' for s in [17,29] for m in [0,1]])
    assert report.summarize(tmp_path)['WA_reduction_percent']==0


def test_contact_report_does_not_treat_seeds_as_independent_files(tmp_path):
    rows=[]
    for name,gain in [('a',10),('b',-10)]:
        for seed in [17,29]:
            for mode in [0,1]:
                rows.append(f'{name},{seed},{mode},{100-gain*mode},10,200,10,1,True,False')
    write_run(tmp_path,rows)
    d=report.summarize(tmp_path)
    assert d['files']==2 and d['pairs']==4 and d['WA_gain']==0
    assert d['file_cluster_bootstrap_95pct_total_gain']==[-20,20]
