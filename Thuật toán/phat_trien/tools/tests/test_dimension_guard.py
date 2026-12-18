"""Training must refuse a changed fabric size before executing any solver."""
import json
from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import experiment


def test_wrong_sheet_rejected_before_solver_without_editing_input(tmp_path, monkeypatch):
    data = tmp_path / "data"
    data.mkdir()
    source = data / "set_000000.json"
    source.write_text(json.dumps({"L": 12000, "W": 1500, "pieces": []}))
    before = source.read_bytes()
    output = tmp_path / "run"
    def unexpected_solver(*args, **kwargs):
        pytest.fail("solver must never start for a mismatching fabric size")
    monkeypatch.setattr(experiment, "run_config", unexpected_solver)
    monkeypatch.setattr(sys, "argv", ["experiment.py", "--data", str(data), "--group", "all",
                                    "--output", str(output), "--configs", "baseline", "--sheet-size", "6000", "1500"])
    with pytest.raises(SystemExit) as result:
        experiment.main()
    assert result.value.code == 2
    assert source.read_bytes() == before
    assert not output.exists()


def test_original_sheet_verified_without_modification(tmp_path):
    source = tmp_path / "set_000000.json"
    source.write_text('{"L":6000,"W":1500,"pieces":[]}')
    before = source.read_bytes()
    assert experiment.verify_sheet_dimensions([source], [6000, 1500]) == {
        source.name: {"L": 6000, "W": 1500}}
    assert source.read_bytes() == before
