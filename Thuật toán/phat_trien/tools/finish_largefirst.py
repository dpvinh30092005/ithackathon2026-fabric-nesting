"""Finish the authorized large-first experiment after its tuning run, then archive/report."""
import json
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT / "runs/largefirst_20261213"


def main():
    started = time.monotonic()
    last_status = -1.0
    while True:
        ranking_path = RUN / "train/ranking.json"
        ranking = json.loads(ranking_path.read_text()) if ranking_path.exists() else []
        complete = {r["config"] for r in ranking if r["files"] == 500}
        if {"contact", "large25", "large50"} <= complete:
            break
        if time.monotonic() - started > 3*3600:
            raise TimeoutError("Tuning has not completed; leave measured results for a later resume")
        if time.monotonic() - last_status >= 45:
            progress = {}
            for name in ("contact", "large25", "large50"):
                path = RUN / f"train/{name}/rows.json"
                progress[name] = len(json.loads(path.read_text())) if path.exists() else 0
            print("Tuning progress " + json.dumps(progress), flush=True)
            last_status = time.monotonic()
        time.sleep(5)
    candidates = [r for r in ranking if r["config"] in ("large25", "large50")]
    winner = min(candidates, key=lambda r: (r["total_WA"], r["mean_time_s"], r["config"]))["config"]
    chosen = {"selected_from": "500 tuning files only", "winner": winner, "ranking": ranking}
    (RUN / "selection_locked.json").write_text(json.dumps(chosen, indent=2), encoding="utf-8")
    print("Selected " + winner + "; starting the other 500 cases and matched contact reference", flush=True)
    command = [sys.executable, str(ROOT / "tools/experiment.py"), "--solver", str(ROOT / "build/nest_largefirst.exe"),
               "--output", str(RUN / "holdout"), "--split", str(ROOT / "research/largefirst_split_20261213.json"),
               "--group", "holdout", "--configs", "contact", winner, "--time", "20", "--jobs", "8", "--threads", "2",
               "--sheet-size", "6000", "1500"]
    subprocess.run(command, cwd=ROOT, check=True)
    groups = [RUN / "train" / c for c in ("contact", "large25", "large50")]
    groups += [RUN / "holdout" / c for c in ("contact", winner)]
    subprocess.run([sys.executable, str(ROOT / "tools/keep_best.py"), *map(str, groups),
                    "--output", str(ROOT / "runs/best_all_20261212")], cwd=ROOT, check=True)
    subprocess.run([sys.executable, str(ROOT / "research/report_largefirst.py")], cwd=ROOT, check=True)
    print("Finished 1,000 distinct inputs; matched comparisons, archive and report saved", flush=True)


if __name__ == "__main__":
    main()
