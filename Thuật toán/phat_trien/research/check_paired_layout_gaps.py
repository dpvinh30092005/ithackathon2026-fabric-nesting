"""Measure every shape pair in the two saved layouts shown to the user, in millimetres."""
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
import shapely

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from checker import check, fit_rigid

TABLE = Path(r"D:\Hackathon\leader_contact_20261214")
NAME = "set_000651.json"


def measure(inp, output):
    report = check(inp, output, max_errors=None)
    if not report["valid"]:
        raise ValueError(report["errors"])
    types = {p["id"]: p for p in inp["pieces"]}
    shapes, radii = [], []
    deviations = []
    for pl in output["placements"]:
        spec = types[pl["piece_id"]]
        if "vertices" in spec:
            fitted, _, dev = fit_rigid(np.asarray(spec["vertices"], dtype=float),
                                      np.asarray(pl["vertices"], dtype=float))
            shapes.append(shapely.Polygon(fitted))
            radii.append(0.0)
            deviations.append(dev)
        else:
            shapes.append(shapely.Point(pl["center"]))
            radii.append(float(spec["radius"]))
    n = len(shapes)
    a, b = np.triu_indices(n, k=1)
    geometries = np.asarray(shapes, dtype=object)
    radii = np.asarray(radii)
    # Polygons use GEOS distance on their exact rigid fitted rings; circles use
    # analytic centre/radius distances, never inscribed polygon approximations.
    distance = np.maximum(0.0, shapely.distance(geometries[a], geometries[b]) - radii[a] - radii[b])
    k = int(np.argmin(distance))
    nearest = np.full(n, np.inf)
    np.minimum.at(nearest, a, distance)
    np.minimum.at(nearest, b, distance)
    labels = []
    for idx in (int(a[k]), int(b[k])):
        pl = output["placements"][idx]
        labels.append({"placement_index_zero_based": idx, "set_id": pl["set_id"], "piece_id": pl["piece_id"]})
    return {"checker_valid": report["valid"], "complete_sets": report["n"], "pieces": n,
            "all_pairs_measured": len(distance), "minimum_gap_mm": float(distance[k]),
            "minimum_gap_pair": labels, "violations_below_1_minus_1e6_mm": int(np.sum(distance < 1-1e-6)),
            "violations_below_1mm": int(np.sum(distance < 1)),
            "pieces_with_nearest_neighbour_beyond_2mm": int(np.sum(nearest > 2)),
            "largest_nearest_neighbour_gap_mm": float(nearest.max()),
            "maximum_vertex_rigid_fit_deviation_mm": max(deviations, default=0.0),
            "method": "all pairs, original rigid fitted shapes as checker; analytic circles; double-precision millimetres"}


def main():
    inp = json.loads((TABLE / "data" / NAME).read_text(encoding="utf-8"))
    result = {"file": NAME, "fabric_mm": [inp["L"], inp["W"]],
              "required_minimum_gap_mm": 1.0, "maximum_gap_is_not_constrained": True, "layouts": {}}
    for alg in ("leader", "contact"):
        path = TABLE / "runs_paired/holdout" / alg / "out" / NAME
        raw = path.read_bytes()
        result["layouts"][alg] = dict(measure(inp, json.loads(raw)), source=str(path),
                                      source_sha256=hashlib.sha256(raw).hexdigest())
    dest = ROOT / "research/visuals/paired_leader_contact_set_000651_gap_audit.json"
    dest.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
