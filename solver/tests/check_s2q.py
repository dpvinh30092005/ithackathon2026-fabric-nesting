"""Check local readers on synthetic inputs only. See docs/S2-Q.md for invocation."""
from decimal import Decimal as D, localcontext
from pathlib import Path
import argparse
import hashlib
import importlib.util
import json
import math
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import bench
import checker


def save(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False), encoding="utf8")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def sheet(w, h=None, quantity=1):
    piece = dict(id="shape", quantity=quantity)
    if h is None:
        piece["radius"] = w
    else:
        piece["vertices"] = [[0, 0], [w, 0], [w, h], [0, h]]
    return dict(L=6000, W=1500, pieces=[piece])


def area(path):
    # Independent cyclic sum from original JSON tokens, without local translation.
    with localcontext() as ctx:
        ctx.prec = 70
        pi = D("3.141592653589793238462643383279502884197169399375105820974944592307816")
        value = D(0)
        for p in json.loads(path.read_bytes(), parse_float=D, parse_int=D)["pieces"]:
            if "vertices" in p:
                v = p["vertices"]
                a = abs(sum(x*v[i-1][1]-y*v[i-1][0] for i, (x, y) in enumerate(v))) / 2
            else:
                a = pi*p["radius"]**2
            value += p["quantity"]*a
        return value


def main():
    ap = argparse.ArgumentParser()
    for option in ("out", "probe", "native", "csharp", "before", "capacity"):
        ap.add_argument("--"+option, type=Path, required=True)
    args = ap.parse_args()
    out = args.out.resolve()
    out.mkdir()
    spec = importlib.util.spec_from_file_location("old_checker", args.before/"checker.py")
    prior = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(prior)

    # Each anchor is a lower-left contact of the original bounding box.
    # Third field is the prescribed quarter turn, fourth field is additional x anchors.
    trials = [
        ("exact", sheet(6000, 1500), 0, [], True),
        ("quarter", sheet(1500, 6000), 1, [], True),
        ("disk", sheet(750), 0, [], True),
        ("just-inside", sheet(6000, 1499.9998), 0, [], True),
        ("off-grid", sheet(6000, 1499.9999), 0, [], True),
        ("snap-out", sheet(6000, 1499.99986), 0, [], False),
        ("too-tall", sheet(6000, 1500.0002), 0, [], False),
        ("pair", sheet(2999, 1500, 2), 0, [3001], True),
        ("tight-pair", sheet(2999, 1500, 2), 0, [3000.0002], False),
        ("unit-gap", sheet(2999, 1500, 2), 0, [3000], False),
        ("short-gap", sheet(2999, 1500, 2), 0, [2999.9999], False),
        # At 0 degrees the circumscribed proxy reaches (750+.501)/cos(pi/32).
        ("disks", sheet(750, quantity=2), 0, [1502], False),
        ("disks-wide", sheet(750, quantity=2), 0, [1510], True),
    ]
    definitions = []
    for name, inp, turn, extras, eligible in trials:
        (out/name).mkdir()
        save(out/name/"sheet.json", inp)
        definitions.append(dict(name=name, turn=turn, anchors=[[x, 0] for x in [0]+extras], eligible=eligible))
    save(out/"boundary.json", definitions)
    proc = subprocess.run([args.probe.resolve()], cwd=out, timeout=30, capture_output=True, text=True)
    (out/"probe.log").write_text(proc.stdout+proc.stderr, encoding="utf8")
    if proc.returncode:
        raise RuntimeError(proc.stderr)
    observations = json.loads((out/"observations.json").read_bytes())
    rows = []
    errors = []

    def read(name, group, folder, tag, **extra):
        inp, pose = folder/"sheet.json", folder/tag
        doc, layout = json.loads(inp.read_bytes()), json.loads(pose.read_bytes())
        old = prior.check(doc, layout)
        py = checker.check(doc, layout)
        verdicts = {"old": old, "python": py}
        for exe, label in (([args.native, "--validate"], "native"),
                           (["dotnet", args.csharp, "--validate"], "csharp")):
            p = subprocess.run([*exe, inp, pose], timeout=25, capture_output=True, text=True)
            verdicts[label] = json.loads(p.stdout)
            if p.returncode != int(not verdicts[label]["valid"]):
                errors.append((name, label, p.returncode))
        if any(py[k] != old[k] for k in ("valid", "n", "errors")):
            errors.append((name, "acceptance drift"))
        bits = "".join(str(int(verdicts[k]["valid"])) for k in ("native", "python", "csharp"))
        original = area(inp)
        score = D(doc["L"])*doc["W"] - py["n"]*original
        if abs(D(str(py["WA"]))-score) > D("0.0000001"):
            errors.append((name, "WA"))
        if bench.bounds(doc)["A_set"] != original_float(doc):
            errors.append((name, "inconsistent set area"))
        row = dict(name=name, group=group, bits=bits, input_sha=digest(inp), layout_sha=digest(pose),
                   decimal_area=str(original), decimal_wa_at_python_n=str(score), verdicts=verdicts, **extra)
        rows.append(row)
        print(group, name, bits, flush=True)
        return row

    def original_float(doc):
        return math.fsum(v["area"]*v["qty"] for v in checker._parse_input(doc)[2].values())

    for obs in observations:
        name = obs["name"]
        r = read(name, "contact", out/name, "proposal.json", **{"probe": obs})
        expected = {"snap-out": "000", "too-tall": "000", "short-gap": "000",
                    "unit-gap": "011"}.get(name, "111")
        if r["bits"] != expected:
            errors.append((name, "contact verdict", expected))
        if obs["eligible"] and (r["bits"] != "111" or any(v["n"] != 1 for v in r["verdicts"].values())):
            errors.append((name, "uncertified proposal"))
        if bool(int(r["bits"][0])) != obs["nativeRoundtrip"]:
            errors.append((name, "native drift"))
    # Preserve the exact serialized neighbours. Include the separately rounded
    # twelve-place geometry that the native reader reconstructs.
    for label, x in [
        ("below12", 3.999998999999), ("belowULP", math.nextafter(3.999999, -math.inf)),
        ("threshold", 3.999999), ("aboveULP", math.nextafter(3.999999, math.inf)),
        ("above12", 3.999999000001), ("physical", 4.0),
        ("nativeLow", 4.000099999999), ("nativeLimit", 4.0001), ("nativeHigh", 4.000100000001)
    ]:
        d = out/label
        d.mkdir()
        save(d/"sheet.json", sheet(1, quantity=2))
        save(d/"proposal.json", dict(placements=[dict(set_id=1, piece_id="shape", center=[p, 1]) for p in (1, x)]))
        center_distance = x-1
        decimal_gap = D(str(x))-3
        r = read(label, "clearance", d, "proposal.json", x_hex=x.hex(), x12=format(x, ".12f"),
                 decimal_gap=str(decimal_gap), meets_written=decimal_gap >= D("0.999999"),
                 subtract=center_distance-1-1, summed=2+(1-1e-6))
        if r["verdicts"]["python"]["valid"] != (center_distance-1-1 >= 1-1e-6):
            errors.append((label, "subtractive prediction"))
        if r["verdicts"]["csharp"]["valid"] != (center_distance >= 2+(1-1e-6)):
            errors.append((label, "summed prediction"))
        if r["verdicts"]["native"]["valid"] != (label == "nativeHigh"):
            errors.append((label, "native clearance"))
    for label in ("translated", "notch", "mixed-17", "quantity-40"):
        r = read(label, "scoring", args.capacity/label, "witness.json")
        if label == "translated" and (r["verdicts"]["old"]["WA"], r["verdicts"]["python"]["WA"]) != (64, 0):
            errors.append((label, "score reproduction"))
    save(out/"results.json", dict(rows=rows, errors=errors))
    if errors:
        raise AssertionError(errors)
    print("PASS", len(rows), "local comparisons")


if __name__ == "__main__":
    main()
