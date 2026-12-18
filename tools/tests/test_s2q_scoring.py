"""Local S2-Q scoring tests. No solver or benchmark launch."""
import csv
from decimal import Decimal
from fractions import Fraction
import math
from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import bench
import checker


def rectangle(x, y, width=6000, height=1500):
    return [[x, y], [x+width, y], [x+width, y+height], [x, y+height]]


def rational_area(vertices):
    # Independent cyclic determinant, without the translated fan used in production.
    points = [(Fraction(str(x)), Fraction(str(y))) for x, y in vertices]
    return float(abs(sum(x*points[i-1][1]-y*points[i-1][0] for i, (x, y) in enumerate(points)))/2)


@pytest.mark.parametrize("offset", [0, 10**6, 10**9, -10**9, 10**12])
def test_translated_area(offset):
    for ring in (rectangle(offset+2, offset), rectangle(offset, offset, 12.125, 8.25),
                 [[offset+x, offset+y] for x, y in [(0, 0), (5, 0), (6, 0), (6, 1), (1, 1), (1, 3), (0, 3)]]):
        for v in (ring, ring[::-1]):
            assert checker.polygon_area(v) == bench._poly_area_perimeter(v)[0] == rational_area(v)


def test_exact_translated_score_and_penalty():
    inp = dict(L=6000, W=1500, pieces=[dict(id="r", quantity=1, vertices=rectangle(1000000002, 10**9))])
    item = dict(piece_id="r", set_id=1, vertices=rectangle(0, 0))
    assert bench.bounds(inp)["A_set"] == 9000000
    assert checker.check(inp, dict(placements=[item])) == dict(valid=True, n=1, WA=0, utilization=1, errors=[])
    for items, valid in [([], True), ([item, item], False)]:
        result = checker.check(inp, dict(placements=items))
        assert result["valid"] is valid and result["n"] == 0 and result["WA"] == 9000000


def test_mixed_quantities_and_complete_sets():
    inp = dict(L=6000, W=1500, pieces=[
        dict(id="p", quantity=1, vertices=rectangle(10**9, 10**9, 8, 4)),
        dict(id="c", quantity=2, radius=3)])
    items = []
    for sid in (2, 7):
        items.append(dict(set_id=sid, piece_id="p", vertices=rectangle(sid*30, 0, 8, 4)))
        items.extend(dict(set_id=sid, piece_id="c", center=[sid*30+x, 16]) for x in (0, 9))
    assert bench.bounds(inp)["A_set"] == 32+18*math.pi
    result = checker.check(inp, dict(placements=items))
    assert result["valid"] and result["n"] == 2
    assert result["WA"] == 9000000-2*(32+18*math.pi)
    invalid = checker.check(inp, dict(placements=items[:-1]))
    assert not invalid["valid"] and invalid["WA"] == 9000000 and invalid["n"] == 0


@pytest.mark.parametrize("delta,tied", [("0.0099999999", True), ("0.01", False), ("0.0100000001", False),
                                        ("-0.0099999999", True), ("-0.01", False), ("-0.0100000001", False)])
def test_strict_decimal_comparison(tmp_path, delta, tied):
    prev = tmp_path / "prev.csv"
    with prev.open("w", newline="") as stream:
        csv.writer(stream).writerows([["file", "n", "WA"], ["case", 1, "8999999"]])
    current = Decimal("8999999") + Decimal(delta)
    result = bench.compare([dict(file="case", n=1, WA=str(current))], str(prev))
    assert result["WA_delta"] == float(delta)
    assert result["WA_matched_tie"] is tied and bool(result["WA_same"]) is tied
    assert tied or result["WA_better" if float(delta) < 0 else "WA_worse"]


def test_compensating_and_accumulating_deltas(tmp_path):
    prev = tmp_path / "prev.csv"
    prev.write_text("file,n,WA\na,1,1000\nb,1,1000\n", encoding="utf8")
    def compare(a, b):
        return bench.compare([dict(file="a", n=1, WA=a), dict(file="b", n=1, WA=b)], str(prev))
    assert compare("1000.006", "1000.006")["WA_matched_tie"] is False
    assert compare("1000.02", "999.98")["WA_matched_tie"] is True
    assert compare("1000.02", "")["WA_matched_tie"] is None
