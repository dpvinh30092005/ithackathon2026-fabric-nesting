"""D3-M1-B0. Freeze and synthetic checks are offline. B1 needs a separate approval."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import os
import platform
import subprocess
import sys
import winreg
import zipfile
from decimal import Decimal
from pathlib import Path

import lookahead_run as l0
from lookahead_run import ROOT, DATA, require, save, sha

BASE = ROOT / "runs/d3-m1-b0-20261217"
CMAKE = BASE / "cmake"
DRIVER = CMAKE / "motif_driver.exe"
FREEZE = BASE / "protocol.json"
B1 = ROOT / "runs/d3-m1-b1"
HEAD = "a53b9ef1acd19418a3c68e83a105fc8a6bf0fd70"
ARMS = "GPUOM"
# N, physical total, historical B1 next0, archived B0 box-overlap proxy H.
CASES = {"000048": (8,152,6224.3,4), "000250": (35,945,6063.2,15),
         "000401": (15,600,6424.4,7), "000787": (17,408,6277.4,0),
         "000914": (10,290,6501.3,2), "000972": (9,342,6016.5,6)}
l0.VALIDATORS["native"][0] = BASE / "nest.exe"
CONFIG = dict(arms=ARMS, workers=1, jobs=1, seed=1, cap=256, greedy_cap=1, launches=30,
              search_s=10, export_s=11.5, wall_s=12, watchdog_s=15, strip_factor=3,
              stream="variantConfig(i,1)", U="SplitMix64(1+i) mod bounded pool size",
              gap=1.0001, gls=False, roles=dict(G="diagnostic", P="primary", U="jump",
                                               O="order", M="contact"),
              candidate_caps=[1,4,4,16,8,128,2048,4,64,1], throughput_diagnostic=[.85,.5],
              material_mm=20, material_fraction=.10, aggregate_ratio=.95, same_index_mm=1e-6,
              valuable=["000048","000914","000972"], protected=["000250","000972"],
              changed_cases=3, reproduced_cases=2, primary_wins=2, unique_wins=1,
              losses_per_control=1, crossing="earliest certified full sheet",
              winner_ties="earliest", gate_source="research/motif_run.py:evaluate")


def digest(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, separators=(",", ":"),
                                     allow_nan=False).encode()).hexdigest()


def rev(directory):
    return subprocess.check_output(["git","rev-parse","HEAD"], cwd=directory, text=True).strip()


def cohort():
    require(rev(DATA) == l0.DATA_REV, "dataset revision")
    cases = {}
    with zipfile.ZipFile(ROOT/"runs/audit-fd5ae264.zip") as z:
        def rows(name):
            data = z.read(name)
            if name == "manifest.csv":
                require(hashlib.sha256(data).hexdigest() == l0.MANIFEST, "archive manifest")
            return {r["file"]: r for r in csv.DictReader(data.decode("utf-8-sig").splitlines())}
        manifest = rows("manifest.csv")
        b1 = rows("runs/20261210-212648_B1/results.csv")
        for key, (n,total,next0,h) in CASES.items():
            file = f"set_{key}.json"
            path = DATA/"train"/file
            expected = manifest[file]["sha256"]
            require(sha(path)==expected and int(b1[file]["solver_n0"])+1==n
                    and float(b1[file]["solver_next0"])==next0, "historical selection")
            src = json.loads(path.read_bytes(), parse_float=Decimal)
            q = [p["quantity"] for p in src["pieces"]]
            require(n*sum(q)==total and all(isinstance(p["id"],str) for p in src["pieces"]), "demand or ID")
            # These six original inputs are polygon-only. Preserve decimal shoelace values.
            area = Decimal(0)
            for piece in src["pieces"]:
                v = piece["vertices"]
                area += abs(sum(Decimal(x)*b-Decimal(y)*a for (x,y),(a,b) in zip(v,v[1:]+v[:1]))) * piece["quantity"]/2
            demand = [n*x for x in q]
            desc = l0.describe(path,(expected,n,demand,next0))
            require(abs(float(area)-desc["area"])<1e-6, "area")
            cases[key] = dict(desc, path=str(path), q=q, demand=demand, pieces=total, area=float(area),
                              decimal_area=str(area), n0=n-1, next0=next0, H=h,
                              historical_sets=int(b1[file]["n"]),
                              b0_sha256=hashlib.sha256(z.read("runs/20261210-212519_B0/out/"+file)).hexdigest())
    return cases


def protocol():
    require(rev(ROOT)==HEAD, "base revision")
    build = l0.build_metadata(CMAKE)
    cache = (CMAKE/"CMakeCache.txt").read_text()
    ninja = next(x.split("=",1)[1] for x in cache.splitlines() if x.startswith("CMAKE_MAKE_PROGRAM:"))
    commands = subprocess.check_output([ninja,"-C",CMAKE,"-t","commands","motif_driver"],text=True)
    require("-DD3_MOTIF_BENCH" in commands and "-std=c++17" in commands and "-O2 " in commands,
            "driver commands")
    build.update(driver=commands.splitlines(), ninja_binary=sha(Path(ninja)))
    files = [ROOT/f for f in ("CMakeLists.txt","research/motif_driver.cpp","research/motif.cpp",
             "research/motif.hpp","research/motif_run.py","research/lookahead_run.py",
             "solver/tests/test_motif.cpp","tools/checker.py")]
    for directory in ("solver/src","solver/third_party"):
        files.extend(sorted(p for p in (ROOT/directory).rglob("*") if p.suffix in (".cpp",".hpp",".h",".inl")))
    files += [DRIVER, BASE/"nest.exe", CMAKE/"libnestcore.a", CMAKE/"libclipper2.a",
              l0.VALIDATORS["csharp"][1], Path(sys.executable)]
    with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,r"HARDWARE\DESCRIPTION\System\CentralProcessor\0") as key:
        processor = winreg.QueryValueEx(key,"ProcessorNameString")[0].strip()
    import shapely
    import numpy
    return dict(head=HEAD, dataset=l0.DATA_REV, audit=l0.AUDIT, manifest=l0.MANIFEST,
                cases=cohort(), config=CONFIG, orders={k: ARMS[i%5:]+ARMS[:i%5] for i,k in enumerate(CASES)},
                hashes={str(f): sha(f) for f in files}, build=build, cpu=processor, cores=os.cpu_count(),
                platform=platform.platform(), python=sys.version, numpy=numpy.__version__,
                shapely=shapely.__version__, dotnet=subprocess.check_output(["dotnet","--list-runtimes"],text=True),
                validators={k:list(map(str,v)) for k,v in l0.VALIDATORS.items()})


def verify(path, expected):
    require(sha(path)==expected, "unapproved protocol hash")
    frozen = json.loads(path.read_bytes())
    require(protocol()==frozen, "manifest, source, binary or configuration drift")
    return frozen


def jump(i, size):
    mask = (1<<64)-1
    x = (1+i+0x9e3779b97f4a7c15) & mask
    x = ((x^(x>>30))*0xbf58476d1ce4e5b9) & mask
    x = ((x^(x>>27))*0x94d049bb133111eb) & mask
    return (x^(x>>31)) % size


def trace(v, arm, ids):
    order, i, pool = v["initial"], v["index"], v["short"]
    require(sorted(order)==ids and len(set(pool))==len(pool)<=4, "demand or shortlist")
    eligible = v["eligible"]
    expected = eligible if len(eligible)<=4 else [eligible[j*(len(eligible)-1)//3] for j in range(4)]
    require(pool==expected and len(v["kinds"])==len(pool), "bounded types")
    for pos in eligible:
        require(3<=pos<len(order) and order[pos]<32 and order[pos] not in
                (order[0]%32,order[1]%32), "ineligible token")
    require((i==0 or i in pool) and v["shift"]==max(i-1,0) and
            v["token"]==(order[i] if i else None), "selection")
    require(v["order"]==(order[:1]+[order[i]]+order[1:i]+order[i+1:] if i else order), "sequence")
    if arm=="U":
        require(i==(pool[jump(v["variant"],len(pool))] if pool else 0), "wrong draw")
    if arm in "GP":
        require(not i and not eligible, "ordinary jump")
    if arm in "GPU":
        require(not v["requests"] and not v["checked"] and v["proposed"] is None, "unwanted discovery")
    else:
        require(v["discovery"]==("selected" if i else "none") and v["anchor"] and v["witness"],
                "discovery incomplete")
        require(v["anchor"][:2]==[order[0]%32,order[0]//32] and
                v["witness"][:2]==[order[1]%32,order[1]//32], "prefix")
        require(all(1<=len(k)<=4 for k in v["kinds"]) and
                [x[:2] for x in v["requests"]]==[[v["anchor"][2],k] for group in v["kinds"] for k in group]
                and v["misses"]==sum(x[2] for x in v["requests"])
                and v["omitted_loops"]==sum(max(0,x[3]-8) for x in v["requests"]), "kind pairs")
        require(v["max_loops"]<=8 and v["max_visits"]<=128 and v["max_shortlist"]<=4 and
                v["visits"]==sum(v[k] for k in ("duplicates","filtered","trimmed","verified"))<=2048
                and v["verified"]==len(v["checked"])<=64 and
                v["rejected"]==sum(not all(c) for _,c in v["checked"]), "discovery counters")
        if i:
            require(v["feasible"]==[True]*5 and [v["proposed"],v["feasible"]] in v["checked"]
                    and v["proposed"][:2]==[order[i],0] and isinstance(v["reproduced"],bool), "contact")
            if arm=="M":
                require(v["actual"]==v["proposed"], "contact drift")
        else:
            require(v["proposed"] is None and v["order"]==order, "fallback")
    if i:
        require(v["actual"][:2]==[order[i],0], "actual partner")
    require(v["commits"]==int(arm=="M" and bool(i)), "commit count")
    # Cache hit history may differ after earlier residual constructions.
    v["selection_sha"] = digest([v[k] for k in ("cfg","initial","order","eligible","short","kinds",
        "index","token","anchor","witness","proposed","feasible","checked","discovery","visits",
        "omitted_loops","omitted_vertices","duplicates","trimmed","filtered")]
        + [[x[0],x[1],x[3]] for x in v["requests"]])


def inspect(data, case, arm, op):
    real = op=="--approved-b1"
    cap = 1 if arm=="G" else 256 if real else 10
    vs = data["variants"]
    require(data["arm"]==arm and data["operation"]==op and data["cap"]==cap and
            data["workers"]==data["seed"]==1 and data["target"]==case["target"] and
            not data["failure"] and 0<len(vs)<=cap, "driver contract")
    require(0<=data["search_stop_s"]<=data["internal_s"]<=11.5, "late export")
    early = data["search_stop_s"]<10 and arm!="G" and op!="--cancel"
    if early:
        require(len(vs)==cap and data["ceiling"], "truncated stream")
    ids = sorted(k*32+t for t,q in enumerate(case["demand"]) for k in range(q))
    complete = {}
    for i,v in enumerate(vs):
        require(v["variant"]==i and 0<=v["end_s"]<=data["search_stop_s"], "index/time")
        if v["status"]=="cancelled":
            require(i==len(vs)-1 and (op=="--cancel" or v["end_s"]>=10), "early cancellation")
            continue
        if v["status"]=="exhausted":
            continue
        require(v["status"]=="complete" and 0<v["length"]<=3*case["L"] and
                0<=v["sets"]<=case["target"] and 0<=v["finish_s"]<=10 and
                v["finish_s"]<=v["certified_s"]<=v["end_s"]<=11.5, "invalid completion")
        require((v["length"]<=case["L"])==(v["sets"]==case["target"]), "crossing contradiction")
        trace(v,arm,ids)
        v["WA"] = case["L"]*case["W"]-case["area"]*v["sets"]
        complete[i] = v
    require(complete, "no completed variant")
    best = min(complete.values(),key=lambda v:v["length"])
    sheet = max(complete.values(),key=lambda v:v["sets"])
    require((best["variant"],best["length"],sheet["variant"],sheet["sets"])==
            (data["strip_variant"],data["length"],data["sheet_variant"],data["sets"]), "wrong winner")
    return complete


def blank(key, arm, case, state="unlaunched"):
    return dict(case=key,arm=arm,state=state,ok=False,sets=0,WA=case["L"]*case["W"],checks=[])


def process_state(row):
    if row["timeout"]:
        return "watchdog"
    if row["wall_s"]>12:
        return "late"
    return "failed" if row["exit"] else "pending"


def check_files(dest, source, case, data, checks):
    problem = json.loads(source.read_bytes())
    radii = {t["id"]:t.get("radius") for t in problem["pieces"]}
    placements = json.loads((dest/"strip.json").read_bytes())["placements"]
    right = max(x["center"][0]+radii[x["piece_id"]] if "center" in x else
                max(a for a,b in x["vertices"]) for x in placements)
    require(abs(right-data["length"])<=1e-8, "extent")
    problem["L"] = math.ceil(data["length"])
    save(dest/"domain.json",problem)
    l0.check_bytes(dest/"domain.json",dest/"strip.json",case["target"],checks)
    l0.check_bytes(source,dest/"sheet.json",data["sets"],checks)
    if data["sets"]==case["target"]:
        l0.check_bytes(source,dest/"strip.json",case["target"],checks)
    return right


def run_arm(root, key, arm, case, op):
    dest = root/(key+"-"+arm)
    source = Path(case["path"])
    row = blank(key,arm,case)
    try:
        require(sha(source)==case["sha256"], "input drift")
        cmd = [DRIVER,op,arm,source,str(case["target"]),dest]
        row["command"] = list(map(str,cmd))
        log = dest.with_suffix(".log")
        row["state"] = "failed"
        row.update(l0.supervise(cmd,log,timeout=15))
        row["state"] = process_state(row)
        if row["state"]!="pending":
            if (dest/"result.json").is_file():
                report = json.loads((dest/"result.json").read_bytes())
                row["variants"] = report.get("variants",[])
                row["driver_failure"] = report.get("failure")
                if row["driver_failure"] in ("late export","late certification"):
                    row["state"] = "late"
            raise ValueError("process failure")
        row["state"] = "missing"
        require((dest/"result.json").is_file(),"result.json")
        row["state"] = "invalid"
        data = json.loads((dest/"result.json").read_bytes())
        row["variants"] = data["variants"]
        if not any(v["status"]=="complete" for v in data["variants"]):
            row["state"] = "cancelled" if any(v["status"]=="cancelled" for v in data["variants"]) else "exhausted"
            raise ValueError("no completed variant")
        row["state"] = "missing"
        for file in ("strip.json","sheet.json"):
            require((dest/file).is_file(),file)
        row["state"] = "invalid"
        end = json.loads(log.read_bytes())
        row.update(report_sha=sha(dest/"result.json"),cpu_s=end["cpu_s"],internal_s=end["reported_s"],
                   variants=data["variants"],ceiling=data["ceiling"])
        if not data["internal_s"]<=end["reported_s"]<=11.5:
            row["state"] = "late"
            raise ValueError("late report")
        completed = inspect(data,case,arm,op)
        extent = check_files(dest,source,case,data,row["checks"])
        require(sha(source)==case["sha256"], "changed during validation")
        row.update(ok=True,state="valid",sets=data["sets"],length=data["length"],extent=extent,
                   excess=max(0,data["length"]-case["L"]),WA=case["L"]*case["W"]-case["area"]*data["sets"],
                   strip=data["strip_variant"],sheet=data["sheet_variant"],first_s=data["first_s"],
                   strip_s=data["strip_s"],sheet_s=data["sheet_s"],completed=len(completed),
                   abandoned=len(data["variants"])-len(completed))
    except Exception as e:
        row["reason"] = repr(e)
    return row


def material(control, treatment, n):
    delta = control["excess"]-treatment["excess"]
    threshold = max(20.,.10*control["excess"])
    gained = treatment["sets"]==n and control["sets"]!=n
    lost = control["sets"]==n and treatment["sets"]!=n
    return dict(delta=delta, threshold=threshold, gain=gained, lost=lost,
                win=gained or delta>=threshold, loss=lost or delta<=-threshold)


def common(variants, i):
    same = [arm[i] for arm in variants.values() if i in arm]
    require(all(v["cfg"]==same[0]["cfg"] and v["initial"]==same[0]["initial"] for v in same), "stream drift")
    pool = [variants[a][i] for a in "UOM" if i in variants[a]]
    require(all((v["eligible"],v["short"],v["kinds"])==(pool[0]["eligible"],pool[0]["short"],pool[0]["kinds"])
                for v in pool), "pool drift")
    if i in variants["M"] and i in variants["O"]:
        require(variants["M"][i]["selection_sha"]==variants["O"][i]["selection_sha"], "O/M drift")


def distinct(v, i, treatment):
    if treatment=="O":
        return i in v["O"] and v["O"][i]["shift"]>=2
    if i not in v["M"] or i not in v["O"] or v["M"][i]["shift"]<2:
        return False
    a, b = v["M"][i], v["O"][i]
    return a["selection_sha"]==b["selection_sha"] and any(abs(x-y)>1 for x,y in
                                                           zip(a["actual"][-2:],b["actual"][-2:]))


def credit(v, i, treatment, n):
    arms = "PO" if treatment=="M" else "PU"
    if not all(i in v[a] for a in arms) or not distinct(v,i,treatment):
        return False
    x = v[treatment][i]
    controls = [v[a][i] for a in arms]
    if treatment=="O" and any(x["order"]==y["order"] for y in controls):
        return False
    return (all(y["length"]-x["length"]>1e-6 for y in controls)
            or (x["sets"]==n and all(y["sets"]!=n for y in controls)))


def evaluate(cases, rows, treatment):
    # Submitted portfolios are assessed separately. G never supplies win credit.
    against = "POU" if treatment=="M" else "PU"
    unique = against[1]
    changes, reproduced = [], []
    items, losses, wins = {}, {a:[] for a in against}, {a:[] for a in against}
    totals = {a:dict(S=0.,weighted=0.,WA=0.,completed=0) for a in ARMS}
    by = {(r["case"],r["arm"]):r for r in rows}
    require(len(by)==len(rows)==len(cases)*5 and all(r["ok"] for r in rows), "incomplete wave")
    for key,c in cases.items():
        n = c["target"]
        r = {a:by[key,a] for a in ARMS}
        v = {a:{x["variant"]:x for x in r[a]["variants"] if x["status"]=="complete"} for a in ARMS}
        for i in set().union(*v.values()):
            common(v,i)
        changed = [i for i in v[treatment] if distinct(v,i,treatment)]
        if changed:
            changes.append(key)
        if treatment=="M" and any(v["M"][i]["reproduced"] for i in changed):
            reproduced.append(key)
        for a in ARMS:
            totals[a]["S"] += r[a]["excess"]
            totals[a]["weighted"] += c["area"]*r[a]["excess"]
            totals[a]["WA"] += r[a]["WA"]
            totals[a]["completed"] += len(v[a])
        ratio = len(v[treatment])/len(v["P"])
        item = items[key] = dict(changed=changed, throughput=ratio, below_half=ratio<.50)
        for a in against:
            score = material(r[a],r[treatment],n)
            # Crossing evidence belongs to the original-sheet winner only.
            i = r[treatment]["sheet" if score["gain"] else "strip"]
            score.update(index=i, attributed=score["win"] and credit(v,i,treatment,n),
                         common=sorted(v[treatment].keys() & v[a].keys()),
                         extra=sorted(v[treatment].keys()-v[a].keys()),
                         foregone=sorted(v[a].keys()-v[treatment].keys()))
            if score["attributed"]:
                wins[a].append(key)
            if score["loss"]:
                losses[a].append(key)
            item[a] = score
    for t in totals.values():
        t["weighted"] /= sum(c["area"] for c in cases.values())
    p, x = totals["P"], totals[treatment]
    ratio = x["completed"]/p["completed"]
    gates = dict(full_cohort=set(cases)==set(CASES), unsaturated=not any(r["ceiling"] for r in rows),
                 positive_base=p["S"]>0, differentiation=len(changes)>=3,
                 witness=treatment=="O" or len(reproduced)>=2,
                 primary=len(wins["P"])>=2 and bool(set(wins["P"]) & set(CONFIG["valuable"])),
                 incremental=bool(wins[unique]), aggregate=x["S"]<=.95*p["S"],
                 secondary=all(x["S"]<totals[a]["S"] for a in against[1:]),
                 weighted=all(x["weighted"]<totals[a]["weighted"] for a in against),
                 WA=all(x["WA"]<=totals[a]["WA"] for a in against),
                 regression=all(len(l)<=1 for l in losses.values()) and
                            not set(losses["P"]).intersection(CONFIG["protected"]),
                 crossings=not any(it[a]["lost"] for it in items.values() for a in against))
    return dict(gates=gates, passed=all(gates.values()), items=items, totals=totals, wins=wins, losses=losses,
                changed=changes, reproduced=reproduced, throughput=ratio, below_85=ratio<.85)


def wave(frozen, approved):
    B1.mkdir()  # single, non-resumable launch ledger
    cases = frozen["cases"]
    rows = [blank(k,a,cases[k]) for k,order in frozen["orders"].items() for a in order]
    require(len(rows)==30 and list(cases)==sorted(CASES), "launch plan")
    save(B1/"schedule.json",rows)
    report = dict(approved=approved, rows=rows, accounting_complete=False)
    try:
        for j,row in enumerate(rows):
            require(sha(DRIVER)==frozen["hashes"][str(DRIVER)], "driver changed")
            current = run_arm(B1,row["case"],row["arm"],cases[row["case"]],"--approved-b1")
            rows[j] = current
            save(B1/f"arm-{j:02}.json",current)
            require(current["ok"], "arm failure")
            if j%5==4:
                group = rows[j-4:j+1]
                v = {r["arm"]:{x["variant"]:x for x in r["variants"] if x["status"]=="complete"}
                     for r in group}
                for i in set().union(*v.values()):
                    common(v,i)
        verify(FREEZE,approved)
        for a in "MO":
            report[a] = evaluate(cases,rows,a)
        report["accounting_complete"] = True
    except Exception as e:
        report["error"] = repr(e)
    finally:
        save(B1/"accounting.json",report)
    return 0 if report["accounting_complete"] else 1


def must_reject(f):
    try:
        f()
    except (ValueError,KeyError,FileNotFoundError):
        return
    raise AssertionError("incorrect acceptance")


def accounts():
    from copy import deepcopy
    # Fabricated measurements only. No source inputs and no process launches.
    cases = {k:dict(L=100,W=100,area=10,target=2) for k in CASES}
    def mock(key, a, length, count):
        row = blank(key,a,cases[key])
        row.update(ok=True,ceiling=False,sets=1,length=length,excess=length-100,WA=9990,strip=0,sheet=0,
                   variants=[dict(status="complete",variant=i,cfg=[i],initial=[1,2,3,4],eligible=[3],
                                  short=[3],kinds=[[0]],selection_sha="same",shift=2,sets=1,
                                  order=[1,4,2,3] if a in "OM" else [1,2,3,4],
                                  actual=[0,15 if a=="M" else 0],reproduced=True,length=length)
                             for i in range(count)])
        return row
    rows = [mock(k,a,dict(G=500,P=220,U=210,O=180,M=135)[a],4 if a=="P" else 1)
            for k in cases for a in ARMS]
    def score(data, a="M"):
        return evaluate(cases,data,a)
    m = score(rows)
    require(m["passed"] and score(rows,"O")["passed"] and m["below_85"]
            and all(x["below_half"] for x in m["items"].values()),"throughput veto")
    order_only = deepcopy(rows)
    for r in order_only:
        if r["arm"]=="M":
            r.update(length=180,excess=80)
            r["variants"][0].update(length=180,actual=[0,0])
    require(score(order_only,"O")["passed"] and not score(order_only)["passed"],"O disposition")
    require(material(dict(sets=1,excess=300),dict(sets=1,excess=270),2)["win"]
            and not material(dict(sets=1,excess=300),dict(sets=1,excess=271),2)["win"]
            and material(dict(sets=1,excess=10),dict(sets=2,excess=0),2)["gain"]
            and material(dict(sets=2,excess=0),dict(sets=1,excess=1),2)["lost"],"materiality")
    for change in ("missing","ceiling","zero","lost","greedy","late","invalid","drift","adjacent","unmatched"):
        copy = deepcopy(rows)
        for r in copy:
            if r["arm"]=="P":
                if change=="zero":
                    r["excess"] = 0
                if change=="lost":
                    r["sets"] = 2
                if change=="greedy":
                    r["excess"] = 30
                if change=="ceiling":
                    r["ceiling"] = True
                if change=="unmatched":
                    r["variants"][0]["status"] = "exhausted"
                if change in ("invalid","late"):
                    r.update(ok=False,state=change)
            if r["arm"]=="O" and change=="drift":
                r["variants"][0]["selection_sha"] = "different"
            if r["arm"]=="M" and change=="adjacent":
                r["variants"][0]["actual"] = [0,1]
        if change=="missing":
            copy.pop()
        if change in ("missing","late","invalid","drift"):
            must_reject(lambda:score(copy))
        else:
            require(not score(copy)["passed"],change)
    cross = deepcopy(rows)
    for r in cross:
        if r["arm"] in "MO":
            v = dict(r["variants"][0],variant=1,cfg=[1])
            r["variants"].append(v)
            if r["arm"]=="M":
                r["variants"][0].update(length=99,sets=2)
                v.update(length=95,sets=2)
                r.update(sets=2,sheet=0,strip=1,excess=0,length=95,WA=9980)
        if r["arm"]=="P":
            r["variants"][0]["status"] = "exhausted"
    result = score(cross)
    require(not result["passed"] and not result["wins"]["P"]
            and all(i["P"]["index"]==0 for i in result["items"].values()),"crossing provenance")
    for r in cross:
        if r["arm"]=="P":
            r["variants"][0]["status"] = "complete"
    require(score(cross)["passed"],"crossing restoration")


def self_test(root):
    root.mkdir()
    accounts()
    print("Synthetic gate, attribution, loss, saturation and throughput checks passed")
    source = root/"fixture.json"
    # The accepted pocket plus two smaller alternatives exercises the bounded U choice.
    pocket = ROOT/"runs/d3-m1-a-20261217/final/square-M.input.json"
    require(sha(pocket)=="57a36616735140d1f57a7a150037e83e9891f910bcbe6e44ea5d584dc33a96e7","fixture drift")
    p = json.loads(pocket.read_bytes())
    p["pieces"] += [dict(id="E",quantity=1,radius=7),dict(id="F",quantity=1,radius=4)]
    p["L"] = 90
    save(source,p)
    case = dict(l0.describe(source,(sha(source),1,[2,1,1,1,1],0)),demand=[2,1,1,1,1])
    rows = [run_arm(root,"synthetic",a,case,"--fixture") for a in ARMS]
    save(root/"rows.json",rows)
    for r in rows:
        require(r["ok"],str(r.get("reason")))
    v = {r["arm"]:{x["variant"]:x for x in r["variants"] if x["status"]=="complete"} for r in rows}
    for i in range(10):
        common(v,i)
    require(len(v["U"][0]["short"])==3 and len({x["index"] for x in v["U"].values()})>1,
            "U shortlist")
    require(distinct(v,2,"M") and v["M"][2]["reproduced"], "positive pair")
    require(all(r["extent"]>case["L"] for r in rows), "overlength")
    print("Five arms, 41 completed variants, nonlocal U and O/M agreement, overlength and sheet checks passed")
    cancelled = run_arm(root,"cancel","M",case,"--cancel")
    save(root/"cancel.json",cancelled)
    require(cancelled["ok"] and cancelled["completed"]==1 and cancelled["abandoned"]==1
            and cancelled["strip"]==cancelled["sheet"]==0 and
            cancelled["length"]==v["M"][0]["length"],"cancellation")
    require(sha(root/"cancel-M/strip.json")==sha(root/"synthetic-M/strip.json") and
            sha(root/"cancel-M/sheet.json")==sha(root/"synthetic-M/sheet.json") and
            cancelled["variants"][0]["selection_sha"]==v["M"][0]["selection_sha"],"retained variant")
    rectangles = root/"rectangles.json"
    save(rectangles,dict(L=100,W=95,pieces=[
        dict(id=str(w),quantity=1,vertices=[[0,0],[w,0],[w,40],[0,40]]) for w in (60,50)]))
    rect = dict(l0.describe(rectangles,(sha(rectangles),1,[1,1],0)),demand=[1,1])
    split = run_arm(root,"split","P",rect,"--fixture")
    save(root/"split.json",split)
    require(split["ok"] and split["strip"]==2 and split["sheet"]==0 and split["sets"]==1 and
            sha(root/"split-P/strip.json")!=sha(root/"split-P/sheet.json"),"separate winners")
    print("Different retained strip and full-sheet winners verified independently")
    data = json.loads((root/"synthetic-M/result.json").read_bytes())
    for key,bad in (("internal_s",12),("strip_variant",-1),("sheet_variant",-1)):
        must_reject(lambda:inspect(dict(data,**{key:bad}),case,"M","--fixture"))
    data["variants"][0]["order"].pop()
    must_reject(lambda:inspect(data,case,"M","--fixture"))
    must_reject(lambda:check_files(root/"missing",source,case,data,[]))
    bad = root/"bad"
    bad.mkdir()
    save(bad/"strip.json",dict(placements=[dict(piece_id="B",vertices=[[data["length"],0]])]))
    must_reject(lambda:check_files(bad,source,case,data,[]))
    require(process_state(dict(timeout=False,wall_s=12.01,exit=0))=="late","late")
    killed = l0.supervise([sys.executable,"-B","-c","import time; time.sleep(15)"],root/"watchdog.log",.25)
    require(process_state(killed)=="watchdog" and killed["exit"]!=0 and killed["wall_s"]<10,"watchdog")
    print("Terminal cancellation, bad bytes, demand, winner, missing, late and watchdog checks passed")
    frozen = protocol()
    path = root/"mock-protocol.json"
    save(path,frozen)
    verify(path,sha(path))
    must_reject(lambda:verify(path,"0"*64))
    frozen["hashes"][str(DRIVER)] = "0"*64
    corrupt = root/"corrupt.json"
    save(corrupt,frozen)
    must_reject(lambda:verify(corrupt,sha(corrupt)))
    altered = json.loads(path.read_bytes())
    altered["hashes"][str(ROOT/"research/motif.cpp")] = "0"*64
    source_drift = root/"source-drift.json"
    save(source_drift,altered)
    must_reject(lambda:verify(source_drift,sha(source_drift)))
    altered = json.loads(path.read_bytes())
    altered["cases"]["000048"]["target"] += 1
    wrong = root/"target-drift.json"
    save(wrong,altered)
    must_reject(lambda:verify(wrong,sha(wrong)))
    print("Manifest lock and independent source/binary drift checks passed")


def main():
    parser = argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--self-test",type=Path,metavar="NEW_OUTPUT")
    action.add_argument("--freeze",action="store_true")
    action.add_argument("--execute-b1",action="store_true")
    parser.add_argument("--approved-sha256")
    args = parser.parse_args()
    if args.self_test:
        self_test(args.self_test)
    elif args.freeze:
        save(FREEZE,protocol())
        print(FREEZE,sha(FREEZE))
    else:
        require(args.approved_sha256 and len(args.approved_sha256)==64, "Lead-approved protocol digest required")
        return wave(verify(FREEZE,args.approved_sha256),args.approved_sha256)
    return 0


if __name__=="__main__":
    raise SystemExit(main())
