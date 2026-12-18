"""Create balanced train/holdout samples for each augmented sheet-size stratum."""
import argparse
import json
from collections import defaultdict
from pathlib import Path
import random

ROOT = Path(__file__).resolve().parents[1]


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--sample-per-group", type=int, default=100)
    ap.add_argument("--seed", type=int, default=31313)
    ap.add_argument("--output", type=Path, default=ROOT / "research/multisize_benchmark_split.json")
    args = ap.parse_args()
    manifest = json.loads((ROOT / "research/generated_multisize_manifest.json").read_text(encoding="utf-8"))
    buckets = defaultdict(list)
    for record in manifest["records"]:
        buckets[(record["group"], tuple(record["dimensions_mm"]))].append(record["file"])
    feasible = sorted(size for group, size in buckets if group == "train" and min(size) >= 600)
    stress = sorted(size for group, size in buckets if group == "train" and min(size) < 600)
    if len(feasible) != 12 or len(stress) != 2:
        raise ValueError("unexpected multisize dataset dimension strata")
    per_feasible, per_stress = 8, 2
    requested = per_feasible * len(feasible) + per_stress * len(stress)
    if args.sample_per_group != requested:
        raise ValueError(f"balanced split requires --sample-per-group {requested}")
    rng = random.Random(args.seed)
    split = {"seed": args.seed,
             "sampling": "8 from each broadly feasible size and 2 from each stress size per group",
             "train": [], "holdout": []}
    for group in ("train", "holdout"):
        for size in feasible:
            options = list(buckets[(group, size)])
            rng.shuffle(options)
            split[group].extend(options[:per_feasible])
        for size in stress:
            options = list(buckets[(group, size)])
            rng.shuffle(options)
            split[group].extend(options[:per_stress])
        split[group].sort()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(split, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"train": len(split["train"]), "holdout": len(split["holdout"]),
                      "feasible_sizes": len(feasible), "stress_sizes": len(stress),
                      "output": str(args.output)}, indent=2, ensure_ascii=True))


if __name__ == "__main__":
    main()
