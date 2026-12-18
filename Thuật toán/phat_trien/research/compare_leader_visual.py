"""Compare saved measurements only. Never execute or regenerate the leader baseline."""
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "runs/largefirst_leader_visual_20261213"


def main():
    names = json.loads((DEST / "selected.json").read_text())
    names = sorted(set(names + ["set_000823.json", "set_000915.json"]))
    DEST.mkdir(parents=True, exist_ok=True)
    configs = ("leader", "contact", "large50")
    tables = {}
    import csv
    for c in configs:
        if not (DEST/c/"results.csv").exists():
            raise RuntimeError(f"Saved {c} measurement missing. Baselines will not be rerun.")
        tables[c] = {row["file"]:row for row in csv.DictReader((DEST/c/"results.csv").open())}
    eligible = []
    for name in names:
        r = {c:tables[c][name] for c in configs}
        assert all(x["valid"] == "True" for x in r.values()),r
        gain = float(r["leader"]["WA"])-float(r["large50"]["WA"])
        if gain > 0.01:
            eligible.append({"file":name,"WA_saved":gain,"leader_n":int(r["leader"]["n"]),
                             "contact_n":int(r["contact"]["n"]),"large50_n":int(r["large50"]["n"])})
    eligible.sort(key=lambda x:(x["large50_n"]>x["contact_n"],x["WA_saved"]),reverse=True)
    summary = {"candidates":eligible,"selected":eligible[0] if eligible else None,
               "leader_source":"Saved assistant rerun of leader code, not a placement supplied by the leader",
               "read_only_comparison":True,
               "warning":"Chosen illustrative case; full 500-case evaluation found large-first worse on average."}
    (DEST/"comparison.json").write_text(json.dumps(summary,indent=2),encoding="utf-8")
    print(json.dumps(summary,indent=2))


if __name__ == "__main__":
    main()
