"""Create a fresh paired evaluation table from unused multi-size JSONs, byte-preserving."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import random

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/generated_multisize"
OLD_SPLIT = ROOT / "research/multisize_benchmark_split.json"
DEST = ROOT / "data/leader_vs_contact_20261214"
MANIFEST = ROOT / "research/leader_vs_contact_manifest_20261214.json"
SPLIT = ROOT / "research/leader_vs_contact_split_20261214.json"
SEED = 141414


def sha(b):
    return hashlib.sha256(b).hexdigest()


def main():
    if DEST.exists() or MANIFEST.exists() or SPLIT.exists():
        raise FileExistsError("Comparison table already exists; refusing to overwrite")
    previous = json.loads(OLD_SPLIT.read_text(encoding="utf-8"))
    used = set(previous["train"]) | set(previous["holdout"])
    source_manifest = json.loads((ROOT / "research/generated_multisize_manifest.json").read_text(encoding="utf-8"))
    metadata = {r["file"]:r for r in source_manifest["records"]}
    available = sorted(p.name for p in DATA.glob("set_*.json") if p.name not in used)
    if len(available) != 800:
        raise ValueError(f"Expected 800 previously unused multi-size inputs, got {len(available)}")
    buckets = {}
    for name in available:
        rec = metadata[name]
        buckets.setdefault((rec["group"], tuple(rec["dimensions_mm"])), []).append(name)
    expected_train, expected_holdout = [], []
    for dimensions in sorted({size for group, size in buckets}):
        for group, target in (("train", expected_train), ("holdout", expected_holdout)):
            candidates = list(buckets.get((group, dimensions), []))
            expected = 32 if min(dimensions) >= 600 else 8
            if len(candidates) != expected:
                raise ValueError(f"{group} {dimensions}: expected {expected} unused cases, got {len(candidates)}")
            target.extend(candidates)
    if len(expected_train) != 400 or len(expected_holdout) != 400:
        raise ValueError("Pairwise table must have 400 train and 400 holdout inputs")
    split = {"seed": SEED, "train": sorted(expected_train), "holdout": sorted(expected_holdout),
             "description": "All 800 previously unused synthetic-dimension cases; exact paired inputs for frozen leader binary and NFP contact"}
    DEST.mkdir(parents=True)
    records=[]
    for name in split["train"] + split["holdout"]:
        raw=(DATA/name).read_bytes()
        doc=json.loads(raw)
        rec=metadata[name]
        if (doc["L"],doc["W"]) != tuple(rec["dimensions_mm"]):
            raise ValueError(f"input dimensions differ from generation manifest: {name}")
        if sha(raw) != rec["generated_sha256"]:
            raise ValueError(f"input hash differs from generation manifest: {name}")
        (DEST/name).write_bytes(raw)
        records.append({"file":name,"L":doc["L"],"W":doc["W"],"sha256":sha(raw),
                        "previous_augmentation_source":rec["source_file"],
                        "official_source_sha256":rec["source_sha256"],"dimension_stratum":rec["size_stratum"],
                        "piece_geometry_unchanged":True})
    counts={f"{L}x{W}":n for (L,W),n in sorted(Counter((r["L"],r["W"]) for r in records).items())}
    SPLIT.write_text(json.dumps(split,indent=2)+"\n",encoding="utf-8")
    MANIFEST.write_text(json.dumps({"kind":"new paired comparison table from unused synthetic fabric-size augmentations; not official patterns",
        "seed":SEED,"train_count":400,"holdout_count":400,"dimension_counts":counts,"records":records},
        indent=2,ensure_ascii=True)+"\n",encoding="utf-8")
    print(json.dumps({"directory":str(DEST),"inputs":len(records),"train":400,"holdout":400,
                      "dimensions":counts,"manifest":str(MANIFEST),"split":str(SPLIT)},indent=2,ensure_ascii=True))


if __name__=="__main__":
    main()
