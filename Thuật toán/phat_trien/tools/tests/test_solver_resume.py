"""Regression checks for preserving validated incumbents and input files."""
import json
from pathlib import Path
import subprocess

import pytest

NEST = Path(__file__).resolve().parents[2] / "build" / "nest.exe"
pytestmark = pytest.mark.skipif(not NEST.exists(), reason="solver not built")


def problem(tmp_path):
    inp = tmp_path / "input.json"
    inp.write_text(json.dumps({"L": 22, "W": 11, "pieces": [
        {"id": "R", "quantity": 1, "vertices": [[0, 0], [10, 0], [10, 10], [0, 10]]}]}))
    return inp


def test_resume_keeps_valid_incumbent_at_expired_search_deadline(tmp_path):
    inp = problem(tmp_path)
    out = tmp_path / "out.json"
    out.write_text(json.dumps({"placements": [
        {"set_id": 1, "piece_id": "R", "vertices": [[0, 0], [10, 0], [10, 10], [0, 10]]},
        {"set_id": 2, "piece_id": "R", "vertices": [[11.001, 0], [21.001, 0], [21.001, 10], [11.001, 10]]}]}))
    before = out.read_bytes()
    run = subprocess.run([str(NEST), str(inp), str(out), "--resume", "--time", "0.000001", "--threads", "1"],
                         capture_output=True, text=True, timeout=5)
    assert run.returncode == 0, run.stderr
    assert out.read_bytes() == before
    assert "retained validated incumbent n=2" in run.stderr


def test_resume_rejects_invalid_incumbent(tmp_path):
    inp = problem(tmp_path)
    out = tmp_path / "out.json"
    out.write_text('{"placements":[{"piece_id":"wrong","set_id":1,"center":[0,0]}]}')
    run = subprocess.run([str(NEST), str(inp), str(out), "--resume", "--time", "0.000001", "--threads", "1"],
                         capture_output=True, text=True, timeout=5)
    assert run.returncode == 0, run.stderr
    assert "previous output is invalid" in run.stderr
    assert all(p["piece_id"] == "R" for p in json.loads(out.read_text())["placements"])
    validated = subprocess.run([str(NEST), "--validate", str(inp), str(out)], capture_output=True, text=True, timeout=5)
    assert validated.returncode == 0, validated.stdout


def test_input_output_same_path_is_rejected_without_mutation(tmp_path):
    inp = problem(tmp_path)
    before = inp.read_bytes()
    run = subprocess.run([str(NEST), str(inp), str(inp)], capture_output=True, text=True, timeout=5)
    assert run.returncode == 2
    assert inp.read_bytes() == before


def test_unicode_paths_can_be_read_and_atomically_replaced(tmp_path):
    directory = tmp_path / "Thuật toán"
    directory.mkdir()
    inp = problem(directory)
    named = directory / "mảnh rập.json"
    inp.rename(named)
    out = directory / "bố trí.json"
    run = subprocess.run([str(NEST), str(named), str(out), "--time", "0.3", "--threads", "1"],
                         capture_output=True, timeout=5)
    assert run.returncode == 0, run.stderr
    assert out.exists()
    before = out.read_bytes()
    resumed = subprocess.run([str(NEST), str(named), str(out), "--resume", "--time", "0.1", "--threads", "1"],
                             capture_output=True, timeout=5)
    assert resumed.returncode == 0, resumed.stderr
    assert json.loads(out.read_text())["placements"]
    assert out.read_bytes() == before
