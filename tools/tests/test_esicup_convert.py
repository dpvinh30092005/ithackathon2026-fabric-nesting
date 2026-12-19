"""Tests for tools/esicup_convert.py: output parses with the checker's loader, empty layout is valid."""
from __future__ import annotations

import json
import os
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "tools"))

import esicup_convert as ec  # noqa: E402
from checker import _parse_input, check  # noqa: E402

RAW_DIR = os.path.join(ROOT, "data", "external", "esicup")

# Tiny instance in the sparrow format: clockwise L-shape with a closing vertex + a square.
TINY = {
    "name": "tiny",
    "strip_height": 30.0,
    "items": [
        {"id": 0, "demand": 2, "orientation": {"rotation": {"mode": "discrete", "angles": [0, 180]}},
         "shape": {"type": "simple_polygon",
                   "data": [[0, 0], [0, 20], [10, 20], [10, 10], [20, 10], [20, 0], [0, 0]]}},
        {"id": 1, "demand": 3, "orientation": {"rotation": {"mode": "continuous"}},
         "shape": {"type": "simple_polygon", "data": [[5, 5], [15, 5], [15, 15], [5, 15], [5, 5]]}},
    ],
}


def _check_converted(path: str) -> dict:
    with open(path, encoding="utf-8") as f:
        inp = json.load(f)
    assert set(inp) == {"L", "W", "pieces"}
    assert inp["W"] == 1500 and inp["L"] % 6000 == 0
    L, W, specs = _parse_input(inp)  # same loader as tools/checker.py
    assert (L, W) == (inp["L"], 1500.0)
    for p in inp["pieces"]:
        assert set(p) == {"id", "quantity", "vertices"}
        assert ec.shoelace(p["vertices"]) > 0  # CCW
    res = check(inp, {"placements": []})
    assert res["valid"] and res["n"] == 0, res
    return inp


def test_tiny_instance(tmp_path):
    src = tmp_path / "raw"
    src.mkdir()
    (src / "tiny.json").write_text(json.dumps(TINY), encoding="utf-8")
    rows, skipped = ec.run(str(src), str(tmp_path / "out"), verbose=False)
    assert not skipped and [r["name"] for r in rows] == ["tiny"]
    inp = _check_converted(rows[0]["path"])
    p0, p1 = inp["pieces"]
    assert (p0["id"], p0["quantity"], p1["id"], p1["quantity"]) == ("piece0", 2, "piece1", 3)
    # scale 1500 / 30 = 50: the L-shape spans 1000 x 1000, the square 500 x 500 at the origin
    xs = [v[0] for v in p0["vertices"]]
    assert min(xs) == 0.0 and max(xs) == 1000.0
    assert rows[0]["a_set"] == pytest.approx(2 * 3 * 500 * 500 + 3 * 500 * 500)


def test_long_variant_and_duplicate_and_nofit(tmp_path):
    src = tmp_path / "raw"
    src.mkdir()
    big = {"name": "big", "strip_height": 10.0, "items": [
        {"id": 0, "demand": 5, "orientation": {"rotation": {"mode": "continuous"}},
         "shape": {"type": "simple_polygon", "data": [[0, 0], [10, 0], [10, 10], [0, 10]]}}]}
    (src / "big.json").write_text(json.dumps(big), encoding="utf-8")
    twin = dict(big, name="big_c")
    (src / "big_c.json").write_text(json.dumps(twin), encoding="utf-8")
    nofit = {"name": "nofit", "strip_height": 1.0, "items": [
        {"id": 0, "demand": 1, "orientation": {"rotation": {"mode": "continuous"}},
         "shape": {"type": "simple_polygon", "data": [[0, 0], [5, 0], [5, 1], [0, 1]]}}]}
    (src / "nofit.json").write_text(json.dumps(nofit), encoding="utf-8")
    rows, skipped = ec.run(str(src), str(tmp_path / "out"), verbose=False)
    # 5 squares of 1500^2 = 11.25e6 > 0.8 * 9e6 -> base n80 = 0, L x 2 gives 1
    assert [(r["name"], r["L"], r["n80"]) for r in rows] == [("big", 6000, 0), ("big_L2", 12000, 1)]
    reasons = dict(skipped)
    assert "duplicate of big" in reasons["big_c"]
    assert "no angle" in reasons["nofit"]  # 7500 mm long > L = 6000
    for r in rows:
        _check_converted(r["path"])


def test_deterministic(tmp_path):
    src = tmp_path / "raw"
    src.mkdir()
    (src / "tiny.json").write_text(json.dumps(TINY), encoding="utf-8")
    a, _ = ec.run(str(src), str(tmp_path / "a"), verbose=False)
    b, _ = ec.run(str(src), str(tmp_path / "b"), verbose=False)
    assert open(a[0]["path"], "rb").read() == open(b[0]["path"], "rb").read()


@pytest.mark.skipif(not os.path.isfile(os.path.join(RAW_DIR, "fu.json")),
                    reason="raw ESICUP files not downloaded (data/external/esicup)")
def test_real_fu(tmp_path):
    src = tmp_path / "raw"
    src.mkdir()
    with open(os.path.join(RAW_DIR, "fu.json"), encoding="utf-8") as f:
        (src / "fu.json").write_text(f.read(), encoding="utf-8")
    rows, skipped = ec.run(str(src), str(tmp_path / "out"), verbose=False)
    assert not skipped and len(rows) == 1
    inp = _check_converted(rows[0]["path"])
    assert sum(p["quantity"] for p in inp["pieces"]) == 12
