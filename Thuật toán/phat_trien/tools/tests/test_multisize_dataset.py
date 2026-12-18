"""Generated multi-size cases preserve official geometry while varying only L/W."""
from collections import Counter
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def test_generated_cases_preserve_shapes_and_have_balanced_groups():
    manifest = json.loads((ROOT / "research/generated_multisize_manifest.json").read_text())
    split = json.loads((ROOT / "research/generated_multisize_split.json").read_text())
    records = manifest["records"]
    assert len(records) == 1000
    assert len(split["train"]) == len(split["holdout"]) == 500
    assert set(split["train"]).isdisjoint(split["holdout"])
    assert set(split["train"] + split["holdout"]) == {r["file"] for r in records}
    sizes = Counter(tuple(r["dimensions_mm"]) for r in records)
    assert sizes == Counter({
        (6000, 1500):80, (3000,1500):80, (4500,1500):80, (9000,1500):80,
        (12000,1500):80, (3000,3000):80, (6000,750):80, (12000,750):80,
        (1500,6000):80, (750,12000):80, (600,9000):80, (1500,3000):80,
        (450,1500):20, (6000,500):20})
    for record in records:
        out = ROOT / "data/generated_multisize" / record["file"]
        source = ROOT / "data/raw/train" / record["source_file"]
        generated = json.loads(out.read_text(encoding="utf-8"))
        original = json.loads(source.read_text(encoding="utf-8"))
        assert set(generated) == {"L", "W", "pieces"}
        assert [generated["L"], generated["W"]] == record["dimensions_mm"]
        assert generated["pieces"] == original["pieces"]
        assert hashlib.sha256(out.read_bytes()).hexdigest() == record["generated_sha256"]


def test_generated_split_covers_disjoint_1k_inputs():
    split = json.loads((ROOT / "research/generated_multisize_split.json").read_text())
    assert len(split["train"]) == 500
    assert len(split["holdout"]) == 500
    assert len(set(split["train"] + split["holdout"])) == 1000

