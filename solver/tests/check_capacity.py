"""S2 synthetic evidence. Invoke from the repository root with fresh output and local binaries."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import subprocess
import sys
from decimal import Decimal as D, getcontext

getcontext().prec = 65
PI = D("3.14159265358979323846264338327950288419716939937510582")
EPS = D("0.000001")


def rect(x, y, w, h):
    return [[x, y], [x+w, y], [x+w, y+h], [x, y+h]]


def poly(v, q=1):
    return dict(id="r", vertices=v, quantity=q)


def disk(r, q=1):
    return dict(id="c", radius=r, quantity=q)


def layout(polygons=(), centers=()):
    placements = [dict(set_id=i+1, piece_id="r", vertices=v) for i, v in enumerate(polygons)]
    placements += [dict(set_id=i+1, piece_id="c", center=c) for i, c in enumerate(centers)]
    return dict(placements=placements)


def fixtures():
    def case(name, pieces, out, expected):
        return name, dict(L=6000, W=1500, pieces=pieces), out, expected

    box = rect(0, 0, 6000, 1500)
    yield case("exact", [poly(box)], layout([box]), "111")
    translated = rect(1000000002, 1000000000, 6000, 1500)
    yield case("translated", [poly(translated)], layout([box]), "111")
    for name, width, dx, verdict in [
        ("six-decimal", 6000.000001, -0.0000005, "011"),
        ("outside", 6000.000003, -0.0000015, "000"),
    ]:
        yield case(name, [poly(rect(0, 0, width, 1500))],
                   layout([rect(dx, 0, width, 1500)]), verdict)
    # A notch narrower than twice the offset radius. The two fronts merge.
    notch = [[0, 0], [6000, 0], [6000, 1500], [3000.1, 1500], [3000.1, 1400],
             [3000, 1400], [3000, 1500], [0, 1500]]
    yield case("notch", [poly(notch)], layout([notch]), "111")
    yield case("two-rectangles", [poly(rect(0, 0, 2999.5, 1500))],
               layout([rect(x, 0, 2999.5, 1500) for x in [0, 3000.5]]), "011")
    yield case("three-disks", [disk(750)], layout(centers=[[x, 750] for x in (750, 2252, 3754)]), "111")
    ring = [[0, 0], [20, 0], [20, 4], [4, 4], [4, 15], [0, 15]]
    a = math.radians(17)
    rotated = [[100+x*math.cos(a)-y*math.sin(a), 100+x*math.sin(a)+y*math.cos(a)] for x, y in ring]
    yield case("mixed-17", [poly(ring), disk(2)], layout([rotated], [[150, 100]]), "111")
    yield case("pocket", [poly(ring), disk(2)], layout([ring], [[10, 10]]), "111")
    collinear = [[i, 0] for i in range(254)] + [[253, 1], [0, 1]]
    yield case("collinear-256", [poly(collinear)], layout([collinear]), "111")
    for gap, verdict in [(0, "000"), (0.999998, "000"), (0.999999, "0??"),
                         (0.9999995, "011"), (1, "011"), (1.0001, "?11"), (1.000101, "111")]:
        yield case("gap-"+str(gap), [disk(1)], layout(centers=[[1, 1], [3+gap, 1]]), verdict)
    # Same-set separation must be checked too.
    many = layout(centers=[[2+4*i, 2] for i in range(40)])
    for pl in many["placements"]:
        pl["set_id"] = 1
    yield case("quantity-40", [disk(1, 40)], many, "111")


def ideal_counts(sheet):
    # Independent high-precision reference using input decimal spellings.
    r = (1-EPS)/2
    total = expanded = D(0)
    for piece in sheet["pieces"]:
        if "radius" in piece:
            area = PI*D(str(piece["radius"]))**2
        else:
            v = [(D(str(x)), D(str(y))) for x, y in piece["vertices"]]
            area = abs(sum(x*v[i-1][1]-y*v[i-1][0] for i, (x, y) in enumerate(v)))/2
        total += piece["quantity"]*area
        expanded += piece["quantity"]*(area.sqrt()+r*PI.sqrt())**2
    l, w = sheet["L"]+2*EPS, sheet["W"]+2*EPS
    return int(l*w/total), int((l+2*r)*(w+2*r)/expanded)


def main():
    parser = argparse.ArgumentParser()
    for name in ("probe", "native", "csharp", "saved", "out"):
        parser.add_argument("--"+name, type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir()
    checks = [[args.native, "--validate"], [sys.executable, "-B", "tools/checker.py"],
              ["dotnet", args.csharp, "--validate"]]
    cases = list(fixtures())
    saved = [args.saved/"sheet.json", args.saved/"witness.json"]
    cases.append(("historical", *(json.loads(p.read_bytes()) for p in saved), "011"))
    paths = []
    for name, sheet, witness, expected in cases:
        folder = args.out/name
        folder.mkdir()
        pair = [folder/"sheet.json", folder/"witness.json"]
        for path, obj, original in zip(pair, [sheet, witness], saved):
            path.write_bytes(original.read_bytes() if name == "historical" else json.dumps(obj).encode())
        paths.append(pair)
    run = subprocess.run([args.probe, *(p[0] for p in paths)], capture_output=True, text=True, timeout=60)
    (args.out/"probe.log").write_text(run.stderr+run.stdout)
    run.check_returncode()
    rows = []
    errors = []
    for (name, sheet, witness, expected), pair, line in zip(cases, paths, run.stdout.splitlines(), strict=True):
        ub, cap, hint, area, raw, offset, perimeter = line.split()
        ub, cap = int(ub), int(cap)
        ideal, gap = ideal_counts(sheet)
        count = len({p["set_id"] for p in witness["placements"]})
        verdicts = []
        for exe in checks:
            proc = subprocess.run([*exe, *pair], text=True, capture_output=True, timeout=30)
            data = json.loads(proc.stdout)
            verdicts.append(dict(exit=proc.returncode, report=data, stderr=proc.stderr))
            if data["valid"] and (proc.returncode != 0 or data["n"] != count or count > cap):
                errors.append([name, "accepted count or capacity mismatch"])
        bits = "".join("1" if v["report"]["valid"] else "0" for v in verdicts)
        if any(x != "?" and x != y for x, y in zip(expected, bits)):
            errors.append([name, expected, bits])
        if ub < min(ideal, 2**63-1) or cap < min(ideal, gap):
            errors.append([name, "under-enclosure"])
        old = math.floor(sheet["L"]*sheet["W"]/float(raw))
        if name in ("six-decimal", "translated", "historical") and not (old == 0 and cap == 1):
            errors.append([name, "lost counterexample"])
        if name == "notch" and float(perimeter) != 0:
            errors.append([name, "lost perimeter counterexample"])
        row = dict(name=name, ub=ub, cap=cap, hint=int(hint), ideal=ideal, expanded=gap,
                   area=area, raw=raw, nominal=old, offset=offset, perimeter=perimeter,
                   count=count, bits=bits, verdicts=verdicts,
                   hashes=[hashlib.sha256(p.read_bytes()).hexdigest() for p in pair])
        rows.append(row)
        print(name, old, offset, perimeter, ub, cap, hint, count, bits, flush=True)
    (args.out/"results.json").write_text(json.dumps(dict(rows=rows, errors=errors), indent=2))
    if errors:
        raise AssertionError(errors)
    print("PASS", len(rows), "cases,", 3*len(rows), "verdicts")


if __name__ == "__main__":
    main()
