"""Tests for tools/gen_instances.py: statement validity, determinism, solver + checker smoke."""
from __future__ import annotations

import json
import os
import subprocess
import sys

import pytest
from shapely.geometry import LinearRing, Polygon

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "tools"))

import gen_instances as gi  # noqa: E402
from checker import check  # noqa: E402

NEST = os.path.join(ROOT, "build", "nest.exe" if os.name == "nt" else "nest")


def _decimals_ok(text: str) -> bool:
    """Every number in the raw JSON has <= 6 decimals and no exponent."""
    bad = []

    def pf(s):
        if "e" in s.lower() or ("." in s and len(s.split(".")[1]) > 6):
            bad.append(s)
        return float(s)

    json.loads(text, parse_float=pf)
    return not bad


def _assert_statement_valid(text: str, fam: str) -> None:
    assert _decimals_ok(text)
    d = json.loads(text)
    assert set(d) == {"L", "W", "pieces"}
    L, W = d["L"], d["W"]
    assert type(L) is int and type(W) is int and L > 0 and W > 0
    ps = d["pieces"]
    assert 1 <= len(ps) <= 30
    assert sum(p["quantity"] for p in ps) <= 40
    assert len({p["id"] for p in ps}) == len(ps)
    nofit = 0
    for p in ps:
        assert isinstance(p["id"], str) and p["id"].startswith(fam)
        assert type(p["quantity"]) is int and p["quantity"] >= 1
        assert ("radius" in p) != ("vertices" in p)
        if "radius" in p:
            assert type(p["radius"]) is int and p["radius"] >= 1
        else:
            V = [tuple(v) for v in p["vertices"]]
            assert 3 <= len(V) <= 256
            assert all(V[i] != V[(i + 1) % len(V)] for i in range(len(V)))
            assert gi.shoelace(V) > 0, "not CCW"
            assert LinearRing(V).is_simple and Polygon(V).is_valid and Polygon(V).area > 0
        nofit += not gi.fits(p, L, W)
    if fam == "i":
        assert nofit >= 1
    else:
        assert nofit == 0


def test_generator_statement_valid(tmp_path):
    names = gi.generate(11, 27, str(tmp_path))  # three instances of every family
    fams = sorted({n.split("_")[2] for n in names})
    assert fams == [f for f, _ in gi.FAMILIES]
    for n in names:
        fam = n.split("_")[2]
        with open(tmp_path / n, encoding="utf-8") as f:
            _assert_statement_valid(f.read(), fam)


def test_generator_deterministic(tmp_path):
    a, b, c = tmp_path / "a", tmp_path / "b", tmp_path / "c"
    na = gi.generate(5, 9, str(a))
    nb = gi.generate(5, 9, str(b))
    gi.generate(6, 9, str(c))
    assert na == nb
    same_seed = all((a / n).read_bytes() == (b / n).read_bytes() for n in na)
    other_seed = all((a / n).read_bytes() == (c / n).read_bytes() for n in na)
    assert same_seed and not other_seed


@pytest.mark.skipif(not os.path.exists(NEST), reason="build/nest.exe missing")
def test_solver_on_circle_concave_instance(tmp_path):
    # small instance: circles plus concave L / T / U / star pieces
    inst = {"L": 3000, "W": 1000, "pieces": [
        {"id": "t_circle0", "quantity": 2, "radius": 80},
        {"id": "t_circle1", "quantity": 1, "radius": 25},
        {"id": "t_L2", "quantity": 2,
         "vertices": [list(p) for p in gi.l_shape(200, 300, 60, 70)]},
        {"id": "t_U3", "quantity": 1,
         "vertices": [list(p) for p in gi.u_shape(250, 180, 40, 50)]},
        {"id": "t_star4", "quantity": 1,
         "vertices": [[round(x, 6), round(y, 6)] for x, y in gi.star(5, 120, 50)]},
    ]}
    gi.check_instance(inst)
    inp, out = tmp_path / "in.json", tmp_path / "out.json"
    inp.write_text(gi.dumps(inst), encoding="utf-8")
    _assert_statement_valid(inp.read_text(encoding="utf-8"), "t")
    subprocess.run([NEST, str(inp), str(out), "--time", "3", "--threads", "2"],
                   check=True, timeout=60, capture_output=True)
    res = check(json.loads(inp.read_text()), json.loads(out.read_text()))
    assert res["valid"], res["errors"][:5]
    assert res["n"] >= 1
