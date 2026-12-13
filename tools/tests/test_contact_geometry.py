"""Additional checker-facing tests for a diagonal, contact-guided rigid displacement."""
import json
import math
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools'))
from checker import check

def test_diagonal_contact_translation_is_rigid_and_valid():
    # Two 45-degree squares; one translated along its edge normal (not x/y).
    c=math.sqrt(0.5)
    ring=[[-5,-5],[5,-5],[5,5],[-5,5]]
    def put(tx,ty):return [[tx+c*x-c*y,ty+c*x+c*y] for x,y in ring]
    inp={'L':100,'W':100,'pieces':[{'id':'R','quantity':2,'vertices':ring}]}
    q=11.001*c
    out={'placements':[{'piece_id':'R','set_id':1,'vertices':put(30,30)},
                       {'piece_id':'R','set_id':1,'vertices':put(30+q,30+q)}]}
    result=check(inp,out)
    assert result['valid'] and result['n']==1
    # Below legal clearance must still be rejected; the new neighborhood cannot bypass checker.
    q=10.999*c
    out['placements'][1]['vertices']=put(30+q,30+q)
    assert not check(inp,out)['valid']
