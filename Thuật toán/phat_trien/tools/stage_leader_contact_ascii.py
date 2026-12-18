"""Stage exact paired JSON inputs to an ASCII-only Windows path for the frozen leader executable."""
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
DEST=Path(r"D:\Hackathon\leader_contact_20261214")


def sha(b):return hashlib.sha256(b).hexdigest()


def main():
    split_src=ROOT/"research/leader_vs_contact_split_20261214.json"
    manifest_src=ROOT/"research/leader_vs_contact_manifest_20261214.json"
    split=json.loads(split_src.read_text(encoding="utf-8"));manifest=json.loads(manifest_src.read_text(encoding="utf-8"))
    if DEST.exists():raise FileExistsError(f"Refusing to overwrite existing staging directory: {DEST}")
    records={r["file"]:r for r in manifest["records"]}
    data_dir=DEST/"data";data_dir.mkdir(parents=True)
    for name in split["train"]+split["holdout"]:
        source=ROOT/"data/leader_vs_contact_20261214"/name
        raw=source.read_bytes()
        if sha(raw)!=records[name]["sha256"]:raise ValueError(f"canonical pairwise table hash mismatch: {name}")
        (data_dir/name).write_bytes(raw)
        if sha((data_dir/name).read_bytes())!=records[name]["sha256"]:raise ValueError(f"ASCII staged JSON mismatch: {name}")
    (DEST/"split.json").write_text(json.dumps(split,indent=2)+"\n",encoding="utf-8")
    (DEST/"manifest.json").write_text(json.dumps(manifest,indent=2,ensure_ascii=True)+"\n",encoding="utf-8")
    summary={"path":str(DEST),"inputs":len(records),"all_bytes_preserved":True,
             "train":len(split["train"]),"holdout":len(split["holdout"]),
             "dimensions":manifest["dimension_counts"]}
    (DEST/"staging_verification.json").write_text(json.dumps(summary,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(summary,indent=2,ensure_ascii=True))


if __name__=="__main__":main()
