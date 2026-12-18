"""Audit canonical fabric dimensions and recheck saved layouts using the untouched leader checker."""
from concurrent.futures import ProcessPoolExecutor, as_completed
import csv
import hashlib
import importlib.util
import json
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[1]
WORKSPACE = ROOT.parents[1]
SOURCE = WORKSPACE / "ithackathon2026-fabric-nesting-main.git"
LEADER = ROOT.parent / "leader_goc/ithackathon2026-fabric-nesting-main"
_check = None
_original_data = None


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def initialize(checker_path, original_data):
    global _check, _original_data
    spec = importlib.util.spec_from_file_location("untouched_leader_checker", checker_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    _check = module.check
    _original_data = Path(original_data)


def check_saved(task):
    group, name, layout_path, expected_n = task
    try:
        inp = json.loads((_original_data / name).read_text(encoding="utf-8"))
        out = json.loads(Path(layout_path).read_text(encoding="utf-8"))
        result = _check(inp, out, max_errors=5)
        return {"group": group, "file": name, "L": inp["L"], "W": inp["W"],
                "valid": result["valid"], "n": result["n"], "expected_n": expected_n,
                "same_n": result["n"] == expected_n, "WA": result["WA"], "errors": result["errors"]}
    except Exception as e:
        return {"group": group, "file": name, "valid": False, "same_n": False, "errors": [str(e)]}


def main():
    audit = {"expected_sheet_mm": {"L": 6000, "W": 1500, "area": 9000000}, "input_errors": [],
             "canonical_files": [], "recorded_input_hashes_checked": 0, "recorded_input_hash_errors": []}
    with zipfile.ZipFile(WORKSPACE / "setup/dataset.zip") as z:
        names = sorted(n for n in z.namelist() if "/train/set_" in n and n.endswith(".json"))
        canonical_hashes = {}
        for member in names:
            name = Path(member).name
            raw = z.read(member)
            doc = json.loads(raw)
            canonical_hashes[name] = sha(raw)
            if (doc["L"], doc["W"]) != (6000, 1500):
                audit["input_errors"].append({"file": name, "source": "canonical zip", "dimensions": [doc["L"], doc["W"]]})
            for base in (SOURCE / "data/raw/train", ROOT / "data/raw/train"):
                if sha((base / name).read_bytes()) != canonical_hashes[name]:
                    audit["input_errors"].append({"file": name, "source": str(base), "error": "hash differs from canonical input"})
            audit["canonical_files"].append({"file": name, "L": doc["L"], "W": doc["W"], "sha256": canonical_hashes[name]})
    if len(names) != 1000 or audit["input_errors"]:
        raise RuntimeError(f"Input audit failed: {audit['input_errors']}")
    for meta in (ROOT / "runs").rglob("meta.json"):
        doc = json.loads(meta.read_text(encoding="utf-8"))
        for name, value in doc.get("signature", {}).get("inputs", {}).items():
            audit["recorded_input_hashes_checked"] += 1
            if canonical_hashes.get(name) != value:
                audit["recorded_input_hash_errors"].append({"meta": str(meta), "file": name})
    with zipfile.ZipFile(ROOT.parent / "tai_lieu_goc/ma_nguon_leader.zip") as z:
        original_checker = z.read("ithackathon2026-fabric-nesting-main/tools/checker.py")
    checker_path = LEADER / "tools/checker.py"
    assert checker_path.read_bytes() == original_checker
    audit["leader_checker_sha256"] = sha(original_checker)
    tasks = []
    best_dir = ROOT / "runs/best_all_20261212"
    best = json.loads((best_dir / "manifest.json").read_text(encoding="utf-8"))
    tasks.extend(("best_1000", name, str(best_dir / "out" / name), record["n"]) for name, record in best.items())
    groups = {
        "leader_train60": ROOT / "runs/20261212-204006_round2_leader60",
        "contact_train60": ROOT / "runs/round2_contact60/contact",
        "leader_holdout60": sorted((ROOT / "runs").glob("*round2_holdout_leader60"))[-1],
        "contact_holdout60": ROOT / "runs/round2_holdout60/contact",
        "leader_120": sorted((ROOT / "runs").glob("*round2_production_leader120"))[-1],
        "contact_120": ROOT / "runs/round2_production120/contact",
    }
    for group, folder in groups.items():
        with (folder / "results.csv").open(encoding="utf-8", newline="") as f:
            tasks.extend((group, row["file"], str(folder / "out" / row["file"]), int(float(row["n"]))) for row in csv.DictReader(f))
    audit["layouts"] = []
    print(f"Inputs: 1000/1000 canonical, copied and original inputs match; rechecking {len(tasks)} layouts", flush=True)
    with ProcessPoolExecutor(max_workers=4, initializer=initialize, initargs=(str(checker_path), str(SOURCE / "data/raw/train"))) as pool:
        futures = [pool.submit(check_saved, t) for t in tasks]
        for future in as_completed(futures):
            audit["layouts"].append(future.result())
            if len(audit["layouts"]) % 100 == 0:
                print(f"Checked {len(audit['layouts'])}/{len(tasks)} layouts", flush=True)
    audit["layouts"].sort(key=lambda r: (r["group"], r["file"]))
    audit["invalid_layouts"] = [r for r in audit["layouts"] if not r["valid"] or not r["same_n"]]
    audit["passed"] = not (audit["input_errors"] or audit["recorded_input_hash_errors"] or audit["invalid_layouts"])
    out = ROOT / "runs/fabric_dimension_audit_20261213.json"
    out.write_text(json.dumps(audit, indent=2), encoding="utf-8")
    summary = {"passed": audit["passed"], "inputs": len(names), "sheet_mm": [6000,1500],
               "layout_checks":len(tasks), "invalid_layouts":len(audit["invalid_layouts"]),
               "recorded_input_hashes_checked":audit["recorded_input_hashes_checked"], "report":str(out)}
    print(json.dumps(summary,indent=2))
    return 0 if audit["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
