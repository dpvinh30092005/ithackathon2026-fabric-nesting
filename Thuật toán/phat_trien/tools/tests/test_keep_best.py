"""The experiment archive must not lose or accept invalid layouts based on a CSV claim."""
import csv
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from keep_best import collect

FIX = Path(__file__).parent / "fixtures"


def make_run(tmp_path, name, layout, *, timeout=False):
    run = tmp_path / name
    (run / "out").mkdir(parents=True)
    (run / "out" / "set_000000.json").write_text(layout)
    with (run / "results.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["file", "valid", "timeout", "time_s", "n"])
        w.writeheader()
        # Deliberately untrustworthy n: the archive has to recompute it.
        w.writerow(dict(file="set_000000.json", valid=True, timeout=timeout, time_s=1, n=999))
    return run


def test_best_archive_validates_and_never_regresses(tmp_path):
    data = tmp_path / "data"
    data.mkdir()
    (data / "set_000000.json").write_bytes((FIX / "example_input.json").read_bytes())
    better = make_run(tmp_path, "better", (FIX / "example_output_n2.json").read_text())
    worse = make_run(tmp_path, "worse", (FIX / "example_output_n1.json").read_text())
    invalid = make_run(tmp_path, "invalid", '{"placements":[{"piece_id":"wrong"}]}')
    archive = tmp_path / "best"
    first = collect([better], data, archive)
    assert first["set_000000.json"]["n"] == 2
    before = (archive / "out" / "set_000000.json").read_bytes()
    after = collect([worse, invalid], data, archive)
    assert after["set_000000.json"]["n"] == 2
    assert (archive / "out" / "set_000000.json").read_bytes() == before
    # A modified archived layout is checked again, rather than trusting manifest n.
    (archive / "out" / "set_000000.json").write_text('{"placements": []}')
    repaired = collect([worse], data, archive)
    assert repaired["set_000000.json"]["n"] == 1


def test_timed_out_run_is_not_archived(tmp_path):
    data = tmp_path / "data"
    data.mkdir()
    (data / "set_000000.json").write_bytes((FIX / "example_input.json").read_bytes())
    run = make_run(tmp_path, "timed", (FIX / "example_output_n2.json").read_text(), timeout=True)
    assert collect([run], data, tmp_path / "best") == {}
