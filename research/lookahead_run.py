"""D3-L0. Windows, offline. Only --self-test is part of L0-B."""
from __future__ import annotations

import argparse
import ctypes
import hashlib
import json
import math
import os
import platform
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/raw"
DATA_REV = "74dc598ba24ae50e4b483cc6d452a932927db66c"
AUDIT = "fd5ae2647698e876e6db535065989b3f5433c83e"
MANIFEST = "ad45082ed1e565dfb7f5cbcddefc87c8da218f933e10160a017a680df0b3b724"
# SHA-256, target, exact demand in input order, B1 next0 (selection only).
CASES = {
    "000388": ("7c93de98f18ebd80d6283d27d53e8b9e3275f0e67447c31921730e69e91d3adc",
               8, [8,24,24,16,16,16,8,24,16,16,8,8,32,8,8], 6608.5),
    "000679": ("ff8b69cc08b9b9ea7aa9d0496c52c6ce741b202b672fec71b08efb26715d82f2",
               9, [18,18,18,36,36,9,18,36,27,18,18,9,36], 6442.7),
    "000364": ("0b6def1db9b221d16e6c0774569935dc83a9e8341c4a68ac9bbf0c1f3e3597e8",
               12, [48,24,48,12,36,12,24,48,12,24,24,12,24,36,12], 6198.3),
    "000715": ("4847cf4cbeac128dacf35c45b1ace880b6c34a0273c6d0758f39f2d1f6d097ce",
               15, [15,30,30,30,30,15,30,30,45,30,45,60,45,15,30,30], 6144.3),
    "000678": ("d276363e7b441ca95e2411b895504163a389befd9be913f934c640fdbc9c7c2d",
               37, [37,74,111,74,74,37,148,74], 6158.0),
    "000352": ("5ee6c2f4c09bc459bfa61a1e62081b387979e6ee98723d8e76d42ccee4854811",
               38, [76,38,76,38,76,76,152,114,152,76,38], 6061.6),
}
VALIDATORS = {
    "native": [ROOT / "build/nest.exe", "--validate"],
    "csharp": ["dotnet", ROOT / "experiments/csharp/src/bin/Release/net8.0/Nesting.dll", "--validate"],
    "python": [sys.executable, "-B", ROOT / "tools/checker.py"],
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def save(path, obj):
    with path.open("x", encoding="utf-8") as f:
        json.dump(obj, f, default=str, indent=2, allow_nan=False)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def area(piece):
    if "radius" in piece:
        return math.pi * piece["radius"] ** 2
    v = piece["vertices"]
    x0, y0 = v[0]
    return abs(math.fsum((x-x0)*(b-y0) - (y-y0)*(a-x0)
                         for (x, y), (a, b) in zip(v, v[1:] + v[:1]))) / 2


def describe(path, spec):
    digest, target, demand, _ = spec
    require(sha(path) == digest, "input bytes changed")
    p = json.loads(path.read_bytes())
    require([target * t["quantity"] for t in p["pieces"]] == demand, "demand mismatch")
    return dict(path=path, sha256=digest, target=target, L=p["L"], W=p["W"],
                area=math.fsum(area(t)*t["quantity"] for t in p["pieces"]))


def peak_bytes(proc):
    # PROCESS_MEMORY_COUNTERS, read before releasing the process handle.
    class Counters(ctypes.Structure):
        _fields_ = [("cb", ctypes.c_uint32), ("faults", ctypes.c_uint32),
                    ("peak", ctypes.c_size_t), ("rest", ctypes.c_size_t * 7)]
    data = Counters()
    data.cb = ctypes.sizeof(data)
    ok = ctypes.windll.psapi.GetProcessMemoryInfo(ctypes.c_void_p(int(proc._handle)),
                                                 ctypes.byref(data), data.cb)
    require(ok and data.peak > 0, "missing peak working set")
    return data.peak


def supervise(argv, log, timeout=15):
    # The three single-process native arms create no children. No pipe to saturate.
    with log.open("xb") as f:
        start = time.perf_counter()
        with subprocess.Popen(argv, stdout=f, stderr=subprocess.STDOUT) as p:
            expired = False
            try:
                p.wait(timeout=max(0, timeout - (time.perf_counter()-start)))
            except subprocess.TimeoutExpired:
                expired = True
                p.kill()
                p.wait()
            finally:
                if p.poll() is None:
                    p.kill()
                    p.wait()
            wall = time.perf_counter() - start
            return dict(exit=p.returncode, timeout=expired, wall_s=wall, peak_bytes=peak_bytes(p))


def check_bytes(source, output, n, checks):
    for label, cmd in VALIDATORS.items():
        start = time.perf_counter()
        r = subprocess.run([*cmd, source, output], capture_output=True, timeout=30)
        verdict = json.loads(r.stdout)
        checks.append(dict(validator=label, file=output.name, sha256=sha(output),
                           seconds=time.perf_counter()-start, exit=r.returncode, verdict=verdict))
        require(r.returncode == 0 and verdict["valid"] and verdict["n"] == n, label + " rejected output")


def inspect_result(data, arm, case):
    require(data["arm"] == arm and data["target"] == case["target"] and
            data["workers"] == data["seed"] == 1 and not data["error"], "driver contract")
    require(0 <= data["search_stop_s"] <= data["internal_s"] <= 12, "late driver")
    variants = data["variants"]
    require(0 < len(variants) <= (1 if arm == "G" else 256), "variant count")
    if arm != "G" and data["search_stop_s"] < 10:
        require(data["ceiling"] and len(variants) == 256, "truncated portfolio")
    completed = []
    for index, v in enumerate(variants):
        require(v["variant"] == index and not v["errors"] and not v["error"], "variant error")
        require(0 <= v["transitions"] <= 16 and 0 <= v["probes"] <= 2*v["transitions"]
                and v["successful"] + v["failed"] + v["cancelled"] == v["probes"]
                and v["replayed"] == v["decisions"] and 0 <= v["accepted"] <= v["decisions"]
                and (arm == "L" or v["transitions"] == v["decisions"] == 0),
                "inconsistent probes")
        if v["status"] == "cancelled":
            require(index == len(variants)-1 and v["finish_s"] >= 10, "early cancellation")
            continue
        if v["status"] == "exhausted":
            continue
        require(v["status"] == "complete" and 0 < v["length"] <= 3*case["L"]
                and 0 <= v["sets"] <= case["target"] and 0 <= v["finish_s"] <= 10
                and v["finish_s"] <= v["certified_s"] <= 11.5, "incomplete or late variant")
        require((v["length"] <= case["L"]) == (v["sets"] == case["target"]), "crossing mismatch")
        require(v["probes"] == 2*v["decisions"] and v["strict"] + v["rescued"] == v["accepted"]
                and v["cancelled"] == 0 and v["certified_s"] <= data["search_stop_s"], "unfinished decision")
        completed.append(v)
    require(completed, "missing completed result")
    best = min(completed, key=lambda v: v["length"])
    most = max(completed, key=lambda v: v["sets"])
    require(best["variant"] == data["strip_variant"] and best["length"] == data["length"]
            and most["variant"] == data["sheet_variant"] and most["sets"] == data["sets"], "winner mismatch")
    return completed


def run_arm(root, binary, key, arm, case):
    dest = root / (key + "-" + arm)
    source = case["path"]
    args = [binary, arm, source, str(case["target"]), dest]
    full = case["L"] * case["W"]
    row = dict(case=key, arm=arm, command=args, checks=[], ok=False, sets=0, WA=full)
    try:
        require(sha(source) == case["sha256"], "input changed")
        row.update(supervise(args, dest.with_suffix(".log")))
        require(not row["timeout"] and row["exit"] == 0 and row["wall_s"] <= 12, "process failure or overrun")
        data = json.loads((dest/"result.json").read_bytes())
        row["report_sha256"] = sha(dest/"result.json")
        completed = inspect_result(data, arm, case)
        strip = json.loads(source.read_bytes())
        strip["L"] = math.ceil(data["length"])  # C# requires integer sheet dimensions.
        save(dest/"domain.json", strip)
        check_bytes(dest/"domain.json", dest/"strip.json", case["target"], row["checks"])
        check_bytes(source, dest/"sheet.json", data["sets"], row["checks"])
        coords = json.loads((dest/"strip.json").read_bytes())["placements"]
        radii = {t["id"]: t.get("radius") for t in strip["pieces"]}
        right = max(p["center"][0]+radii[p["piece_id"]] if "center" in p else
                    max(x for x, _ in p["vertices"]) for p in coords)
        require(abs(right-data["length"]) <= 1e-8, "serialized extent mismatch")
        require(sha(source) == case["sha256"], "input changed during run")
        row.update(ok=True, length=data["length"], sets=data["sets"], initial=completed[0]["length"],
                   WA=full-case["area"]*data["sets"], internal_s=data["internal_s"],
                   completed=len(completed), ceiling=data["ceiling"], winner=data["strip_variant"],
                   changes=sum(v["accepted"] for v in completed),
                   by_variant={str(v["variant"]): [v["length"], v["accepted"]] for v in completed})
    except Exception as exc:
        row["error"] = str(exc)
    save(dest.with_suffix(".json"), row)
    return row


def compare(cases, rows):
    lookup = {(r["case"], r["arm"]): r for r in rows}
    result = {"pass": False, "comparisons": [], "WA": {}}
    missing, bad, ceilings = [], [], []
    for arm in "GPL":
        total = 0
        for k, c in cases.items():
            r = lookup.get((k, arm))
            if not r or not r["ok"]:
                (missing if r is None else bad).append([k, arm])
                total += c["L"]*c["W"]
            else:
                total += r["WA"]
                if r["ceiling"]:
                    ceilings.append([k, arm])
        result["WA"][arm] = total
    result.update(missing=missing, failed=bad, ceilings=ceilings)
    if missing or bad or len(rows) != 3*len(cases):
        result["reason"] = "incomplete or invalid matched cohort"
        return result
    sums = {"P": 0.0, "L": 0.0}
    weighted = dict(sums)
    wins, losses, lost, changed = [], [], [], []
    decisions = 0
    for k, c in cases.items():
        p, l = lookup[k, "P"], lookup[k, "L"]
        pe, le = [max(0, r["length"] - c["L"]) for r in (p, l)]
        for arm, e in (("P", pe), ("L", le)):
            sums[arm] += e
            weighted[arm] += c["area"]*e
        threshold = max(20, 0.10*pe)
        crossing, loss = pe > 0 == le, le > 0 == pe
        win = pe-le >= threshold or crossing
        regression = le-pe >= threshold or loss
        # The winning L variant must have a changed decision and a completed P counterpart.
        winner = str(l["winner"])
        attributable = win and l["by_variant"][winner][1] > 0 and winner in p["by_variant"]
        if attributable:
            wins.append(k)
        if regression:
            losses.append(k)
        if loss:
            lost.append(k)
        if l["changes"]:
            changed.append(k)
        decisions += l["changes"]
        result["comparisons"].append(dict(case=k, P=pe, L=le, delta=pe-le, threshold=threshold,
                                          crossing=crossing, lost=loss, material=win,
                                          attributable=attributable, regression=regression))
    weight = sum(c["area"] for c in cases.values())
    result.update(excess=sums, weighted_mean={a: e/weight for a, e in weighted.items()},
                  attributable_wins=wins, losses=losses, lost_crossings=lost, changed_cases=changed,
                  non_greedy=decisions, diagnostic_20=decisions >= 20)
    result["gates"] = dict(comparable=not ceilings, differentiated=len(changed) >= 3,
                           wins=len(wins) >= 2, valuable=bool(set(wins) & {"000388","000679","000364","000715"}),
                           aggregate=sums["P"] > 0 and sums["L"] <= 0.95*sums["P"],
                           weighted=weighted["L"] < weighted["P"], losses=len(losses) <= 1,
                           control="000352" not in losses, crossings=not lost,
                           waste=result["WA"]["L"] <= result["WA"]["P"])
    result["pass"] = all(result["gates"].values())
    return result


def self_test(root, binaries):
    # No training input or cohort loader. Six fictitious 1000 x 100 accounting ledgers.
    build_info = build_metadata(binaries["G"].parent)
    save(root/"synthetic-build.json", build_info)
    cases = {k: dict(L=1000, W=100, area=100) for k in CASES}
    rows = [dict(case=k, arm=a, ok=True, length=1100, sets=0, WA=100000, winner=0, ceiling=False,
                 changes=int(a == "L"), by_variant={"0": [1100, int(a == "L")]})
            for k in cases for a in "GPL"]
    tests = 0

    def expect(condition, msg):
        nonlocal tests
        require(condition, msg)
        tests += 1

    def change(i, length):
        rows[i]["length"] = rows[i]["by_variant"]["0"][0] = length
        rows[i]["sets"] = int(length <= 1000)
        rows[i]["WA"] = 100000 - 100*rows[i]["sets"]

    for index in (2, 5):
        change(index, 1080)
    positive = compare(cases, rows)
    expect(positive["pass"] and not positive["diagnostic_20"], "20 is diagnostic")
    expect(not compare(cases, rows[:-1])["pass"], "missing arm")
    rows[2]["ok"] = False
    expect(compare(cases, rows)["failed"] == [["000388","L"]], "invalid arm")
    rows[2]["ok"] = True
    rows[2]["by_variant"]["0"][1] = 0
    expect(not compare(cases, rows)["pass"], "unattributed win")
    rows[2]["by_variant"]["0"][1] = 1
    change(2, 1000)
    change(7, 1000)
    change(8, 1001)
    lost = compare(cases, rows)
    expect(not lost["pass"] and lost["lost_crossings"] == ["000364"], "lost crossing")
    expect(lost["comparisons"][0]["crossing"], "new crossing")
    change(7, 1100)
    change(8, 1120)
    expect(compare(cases, rows)["losses"] == ["000364"], "symmetric loss")
    change(17, 1120)
    expect(not compare(cases, rows)["gates"]["control"], "regression control")
    for i in range(len(rows)):
        change(i, 1000)
    expect(not compare(cases, rows)["gates"]["aggregate"], "zero denominator")
    timeout = supervise([sys.executable, "-B", "-c", "import time;time.sleep(3)"], root/"timeout.log", 0.1)
    expect(timeout["timeout"] and timeout["exit"] != 0, "watchdog")
    source = root/"rectangle.json"
    save(source, {"L":80,"W":95,"pieces":[
        {"id": "a","quantity":1,"vertices":[[0,0],[60,0],[60,40],[0,40]]},
        {"id": "b","quantity":1,"vertices":[[0,0],[50,0],[50,40],[0,40]]}]})
    case = describe(source, (sha(source), 1, [1,1], 0))
    results = {}
    for arm in "GPL":
        r = run_arm(root, binaries[arm], "synthetic", arm, case)
        expect(r["ok"], f"{arm} failed: {r.get('error')}")
        expect(r["ceiling"] == (arm != "G"), "small-fixture variant ceiling")
        results[arm] = r
    expect(results["G"]["sets"] == 0 and results["L"]["sets"] == 1, "synthetic sheet counts")
    data = json.loads((root/"synthetic-L/result.json").read_bytes())
    for key, value in (("internal_s",12.001), ("variants",[]), ("sets",0), ("ceiling",False)):
        try:
            inspect_result(dict(data, **{key:value}), "L", case)
        except ValueError:
            tests += 1
        else:
            raise AssertionError("accepted bad " + key)
    tail = dict(data["variants"][1], status="cancelled", finish_s=10.01)
    interrupted = dict(data, variants=[data["variants"][0], tail], ceiling=False,
                       search_stop_s=10.02, internal_s=10.04)
    expect(len(inspect_result(interrupted, "L", case)) == 1, "keep earlier certified result only")
    tail["finish_s"] = 5
    try:
        inspect_result(interrupted, "L", case)
    except ValueError:
        tests += 1
    else:
        raise AssertionError("unexpected early cancellation")
    invalid = run_arm(root, binaries["G"], "wrong-mode", "L", case)
    expect(not invalid["ok"] and invalid["WA"] == 7600 and invalid["sets"] == 0, "full-area failure")
    print(f"{tests} runner checks passed. Synthetic only.")


def build_metadata(cmake):
    cache = (cmake/"CMakeCache.txt").read_text(encoding="utf-8")
    compiler = Path(next(line.split("=",1)[1] for line in cache.splitlines()
                         if line.startswith("CMAKE_CXX_COMPILER:")))
    ninja = next(line.split("=",1)[1] for line in cache.splitlines()
                 if line.startswith("CMAKE_MAKE_PROGRAM:"))
    commands = subprocess.check_output([ninja, "-C", cmake, "-t", "commands", "lookahead_control",
                                        "lookahead_treatment"], text=True).splitlines()
    for target in ("lookahead_control", "lookahead_treatment", "lookahead_blf"):
        compile_line = next(line for line in commands if target + ".dir" in line and " -c " in line)
        require(" -O2 " in compile_line and " -std=c++17 " in compile_line, "unexpected compiler flags")
    require("CMAKE_BUILD_TYPE:STRING=Release" in cache or "CMAKE_BUILD_TYPE:UNINITIALIZED=Release" in cache,
            "Release build required")
    return dict(compiler=compiler.name, compiler_sha=sha(compiler), ninja_sha=sha(cmake/"build.ninja"),
                build_commands=commands, compiler_version=subprocess.check_output([compiler,"--version"], text=True))


def execute(root, binaries):
    def rev(directory):
        return subprocess.check_output(["git","rev-parse","HEAD"], cwd=directory, text=True).strip()

    require(rev(DATA) == DATA_REV, "dataset revision")
    cases = {k: describe(DATA/"train"/f"set_{k}.json", spec) for k, spec in CASES.items()}
    sources = [ROOT/f for f in ("CMakeLists.txt","solver/src/place/blf.cpp","research/lookahead.hpp",
                               "research/lookahead.cpp","research/lookahead_run.py","research/lookahead.md")]
    paths = [*sources, *binaries.values(), VALIDATORS["native"][0], VALIDATORS["csharp"][1],
             VALIDATORS["python"][-1]]
    pinned = {str(p): sha(p) for p in paths}
    orders = {k: ("GPL","PLG","LGP")[i%3] for i,k in enumerate(sorted(cases))}
    save(root/"freeze.json", dict(head=rev(ROOT), dataset=DATA_REV, audit=AUDIT, manifest=MANIFEST,
                                 cases=cases, selection=CASES, orders=orders, hashes=pinned,
                                 system=platform.platform(), cpu=platform.processor(), cores=os.cpu_count(),
                                 python=sys.version, build=build_metadata(binaries["G"].parent), validators=VALIDATORS,
                                 seed=1, workers=1, jobs=1, caps_s=[10,11.5,12,15], variant_cap=256))
    rows = []
    for k, order in orders.items():
        for arm in order:
            rows.append(run_arm(root, binaries[arm], k, arm, cases[k]))
    result = compare(cases, rows)
    result["stable_hashes"] = all(sha(Path(p)) == h for p,h in pinned.items())
    result["pass"] &= result["stable_hashes"]
    save(root/"accounting.json", result)
    print(json.dumps(result, indent=2))
    return 0 if result["pass"] else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--self-test", action="store_true")
    mode.add_argument("--execute-l0-c", action="store_true", help="requires separate Technical Lead approval")
    parser.add_argument("build", type=Path)
    parser.add_argument("new_directory", type=Path)
    args = parser.parse_args()
    require(os.name == "nt", "Windows process telemetry required")
    root = args.new_directory.resolve()
    control = args.build.resolve()/"lookahead_control.exe"
    binaries = {"G":control, "P":control, "L":args.build.resolve()/"lookahead_treatment.exe"}
    root.mkdir()
    if args.self_test:
        self_test(root, binaries)
        return 0
    return execute(root, binaries)


if __name__ == "__main__":
    sys.exit(main())
