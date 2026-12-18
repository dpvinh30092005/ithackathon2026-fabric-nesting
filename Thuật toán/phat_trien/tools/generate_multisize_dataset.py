"""Create leader-schema JSONs with unchanged official pieces and explicit fabric-size strata.

This is synthetic dimension augmentation, not a new contest dataset: every piece ID,
quantity, polygon vertex/radius is copied semantically from one canonical train JSON.
Only the integer sheet L/W differ. Output refuses to overwrite an existing directory.
"""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parents[1]
CANONICAL = ROOT / "data/raw/train"
OUTPUT = ROOT / "data/generated_multisize"
MANIFEST = ROOT / "research/generated_multisize_manifest.json"
SPLIT = ROOT / "research/generated_multisize_split.json"
SEED = 20261213

# Twelve broad, single-piece-feasible cloth sizes; two smaller stress strata also test valid n=0 cases.
SIZES = [
    ((6000, 1500), 80, "official reference"),
    ((3000, 1500), 80, "short landscape"),
    ((4500, 1500), 80, "medium landscape"),
    ((9000, 1500), 80, "long landscape"),
    ((12000, 1500), 80, "extra long landscape"),
    ((3000, 3000), 80, "square-ish"),
    ((6000, 750), 80, "long narrow, all pattern diameters fit"),
    ((12000, 750), 80, "extra long narrow"),
    ((1500, 6000), 80, "portrait"),
    ((750, 12000), 80, "extra tall, width axis is long"),
    ((600, 9000), 80, "tall narrow"),
    ((1500, 3000), 80, "short portrait"),
    ((450, 1500), 20, "short-L no-fit stress"),
    ((6000, 500), 20, "narrow-W no-fit stress"),
]


def sha(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def build(output: Path = OUTPUT, manifest: Path = MANIFEST, split_path: Path = SPLIT):
    if output.exists():
        raise FileExistsError(f"Refusing to overwrite {output}; choose a new output directory")
    sources = sorted(CANONICAL.glob("set_*.json"))
    if len(sources) != 1000 or [p.name for p in sources] != [f"set_{i:06d}.json" for i in range(1000)]:
        raise ValueError(f"Canonical training data must contain set_000000..set_000999; found {len(sources)}")
    rng = random.Random(SEED)
    unused = list(sources)
    rng.shuffle(unused)
    by_group = {"train": [], "holdout": []}
    records = []
    cursor = 0
    for (L, W), count, label in SIZES:
        group_sources = unused[cursor:cursor + count]
        cursor += count
        if len(group_sources) != count or count % 2:
            raise ValueError(f"invalid stratum allocation for {(L,W)}")
        rng.shuffle(group_sources)
        half = count // 2
        assignments = [("train", p) for p in group_sources[:half]] + [("holdout", p) for p in group_sources[half:]]
        rng.shuffle(assignments)
        for group, source in assignments:
            src_raw = source.read_bytes()
            doc = json.loads(src_raw)
            if (doc.get("L"), doc.get("W")) != (6000, 1500):
                raise ValueError(f"{source.name}: canonical fabric is not 6000x1500")
            case_index = len(by_group["train"]) if group == "train" else 500 + len(by_group["holdout"])
            name = f"set_{case_index:06d}.json"
            # Match the leader's schema exactly: only L/W and the unchanged pieces array.
            generated = {"L": L, "W": W, "pieces": doc["pieces"]}
            encoded = (json.dumps(generated, ensure_ascii=False, separators=(",", ":")) + "\n").encode("utf-8")
            by_group[group].append(name)
            records.append({"file": name, "group": group, "dimensions_mm": [L, W],
                            "size_stratum": label, "source_file": source.name,
                            "source_sha256": sha(src_raw), "generated_sha256": sha(encoded),
                            "piece_types": len(doc["pieces"]),
                            "copies_per_set": sum(x["quantity"] for x in doc["pieces"])})
    if cursor != 1000 or [len(by_group[g]) for g in ("train", "holdout")] != [500, 500]:
        raise ValueError("multisize split must have exactly 500 tuning and 500 holdout cases")

    output.mkdir(parents=True)
    try:
        for record in records:
            group_name = record["group"]
            index = int(Path(record["file"]).stem.removeprefix("set_"))
            # Case IDs 000000–000499 are tuning; 000500–000999 are holdout.
            source_record = record
            source_path = CANONICAL / source_record["source_file"]
            source_doc = json.loads(source_path.read_bytes())
            case = {"L": record["dimensions_mm"][0], "W": record["dimensions_mm"][1],
                    "pieces": source_doc["pieces"]}
            dest = output / record["file"]
            encoded = (json.dumps(case, ensure_ascii=False, separators=(",", ":")) + "\n").encode("utf-8")
            dest.write_bytes(encoded)  # preserve the canonical LF bytes represented in the manifest
            if sha(dest.read_bytes()) != record["generated_sha256"]:
                raise IOError(f"generated hash mismatch for {dest}")
            if (case["L"], case["W"]) != tuple(record["dimensions_mm"]):
                raise AssertionError(f"fabric dimensions changed for {dest}")
        manifest.parent.mkdir(parents=True, exist_ok=True)
        split_path.parent.mkdir(parents=True, exist_ok=True)
        dims = Counter(tuple(r["dimensions_mm"]) for r in records)
        manifest.write_text(json.dumps({
            "kind": "synthetic dimension augmentation; not official contest test data",
            "schema": "leader input schema {L, W, pieces}", "seed": SEED,
            "canonical_source": str(CANONICAL), "fabric_sizes_unchanged_in_canonical_source": True,
            "piece_geometry_or_quantity_modified": False, "generated_case_count": len(records),
            "train_count": len(by_group["train"]), "holdout_count": len(by_group["holdout"]),
            "dimension_counts": {f"{L}x{W}": n for (L,W),n in sorted(dims.items())},
            "records": records,
        }, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        split_path.write_text(json.dumps({"seed": SEED, "train": by_group["train"],
                                          "holdout": by_group["holdout"]},
                                         indent=2) + "\n", encoding="utf-8")
    except Exception:
        # Keep a partially created directory for inspection rather than silently deleting results.
        raise
    summary = {"directory": str(output), "cases": len(records), "train": len(by_group["train"]),
               "holdout": len(by_group["holdout"]),
               "dimensions": {f"{L}x{W}": n for (L,W),n in sorted(dims.items())},
               "manifest": str(manifest), "split": str(split_path)}
    return summary


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--output", type=Path, default=OUTPUT)
    ap.add_argument("--manifest", type=Path, default=MANIFEST)
    ap.add_argument("--split", type=Path, default=SPLIT)
    args = ap.parse_args(argv)
    try:
        print(json.dumps(build(args.output, args.manifest, args.split), indent=2, ensure_ascii=True))
    except (OSError, ValueError, FileExistsError) as e:
        print(f"generate_multisize_dataset: {e}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
