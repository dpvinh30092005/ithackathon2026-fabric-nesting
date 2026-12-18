"""Create a fresh byte-preserving 800-case paired table from unused multisize JSONs."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import random

ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/"data/generated_multisize"
PREVIOUS=ROOT/"research/multisize_benchmark_split.json"
DEST=ROOT/"data/leader_vs_contact_20261214"
MANIFEST=ROOT/"research/leader_vs_contact_manifest_20261214.json"
SPLIT=ROOT/"research/leader_vs_contact_split_20261214.json"
SEED=141414


def sha(raw): return hashlib.sha256(raw).hexdigest()


def main():
    for path in (DEST,MANIFEST,SPLIT):
        if path.exists(): raise FileExistsError(f"Refusing to overwrite {path}")
    prev=json.loads(PREVIOUS.read_text(encoding="utf-8"));used=set(prev["train"])|set(prev["holdout"])
    manifest=json.loads((ROOT/"research/generated_multisize_manifest.json").read_text(encoding="utf-8"))
    info={r["file"]:r for r in manifest["records"]}; buckets={}
    for path in sorted(SOURCE.glob("set_*.json")):
        if path.name in used: continue
        rec=info[path.name];buckets.setdefault((rec["group"],tuple(rec["dimensions_mm"])),[]).append(path.name)
    sizes=sorted({size for _,size in buckets});groups={"train":[],"holdout":[]};records=[]
    for group in ("train","holdout"):
        for size in sizes:
            names=sorted(buckets.get((group,size),[]))
            expected=32 if min(size)>=600 else 8
            if len(names)!=expected:raise ValueError(f"{group} {size} remaining cases={len(names)}, expected{expected}")
            groups[group].extend(names)
    if [len(groups[g]) for g in ("train","holdout")] != [400,400]:
        raise ValueError("New comparison table must contain400train+400holdout cases")
    DEST.mkdir(parents=True)
    for name in sorted(groups["train"]+groups["holdout"]):
        raw=(SOURCE/name).read_bytes();d=json.loads(raw);rec=info[name]
        if [d["L"],d["W"]]!=rec["dimensions_mm"] or sha(raw)!=rec["generated_sha256"]:
            raise ValueError(f"canonical augmented input changed: {name}")
        (DEST/name).write_bytes(raw)
        records.append({"file":name,"group":"train" if name in set(groups["train"]) else "holdout",
            "L":d["L"],"W":d["W"],"sha256":sha(raw),"source_augmented_file":name,
            "official_piece_source":rec["source_file"],"official_piece_source_sha256":rec["source_sha256"],
            "piece_geometry_and_quantity_unchanged":True,"size_stratum":rec["size_stratum"]})
    SPLIT.write_text(json.dumps({"seed":SEED,"train":sorted(groups["train"]),"holdout":sorted(groups["holdout"]),
        "description":"800 previously unbenchmarked size-augmented files; both solvers receive identical JSON bytes"},indent=2)+"\n",encoding="utf-8")
    counts=Counter((r["L"],r["W"]) for r in records)
    MANIFEST.write_text(json.dumps({"kind":"new paired comparison table; synthetic fabric dimensions, official pieces unchanged",
        "seed":SEED,"train_count":400,"holdout_count":400,"dimension_counts":{f"{L}x{W}":n for (L,W),n in sorted(counts.items())},
        "records":records},indent=2,ensure_ascii=True)+"\n",encoding="utf-8")
    print(json.dumps({"directory":str(DEST),"inputs":len(records),"train":len(groups["train"]),
        "holdout":len(groups["holdout"]),"dimension_counts":{f"{L}x{W}":n for (L,W),n in sorted(counts.items())}},indent=2))


if __name__=="__main__": main()
