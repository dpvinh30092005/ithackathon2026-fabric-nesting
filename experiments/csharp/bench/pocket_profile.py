"""Describe clear space in archived C1 layouts using vector geometry, offline."""
import argparse
import csv
import json
import zipfile
from pathlib import Path

import shapely
from shapely.geometry import Point, Polygon, box


def profile(inp, layout):
    pieces = {p["id"]: p for p in inp["pieces"]}
    radii = []
    for p in pieces.values():
        if "radius" in p:
            radii.append(p["radius"])
        else:
            polygon = Polygon(p["vertices"])
            center = shapely.maximum_inscribed_circle(polygon, tolerance=0.5).coords[0]
            radii.append(Point(center).distance(polygon.boundary))
    r = max(radii)
    sheet = box(0, 0, inp["L"], inp["W"])
    placements = layout["placements"]
    obstacles = [Polygon(p["vertices"]) if "vertices" in p else
                 Point(p["center"]).buffer(pieces[p["piece_id"]]["radius"], quad_segs=16) for p in placements]
    free = sheet.area - shapely.union_all(obstacles).area
    set_area = sum(p["quantity"] * (Polygon(p["vertices"]).area if "vertices" in p else
                   3.141592653589793*p["radius"]**2) for p in pieces.values())
    # A new part containing an r-disk needs room for its center. Keep rotation
    # unrestricted. Rounded offsets and lower-dimensional fits limit inference.
    room = sheet.buffer(-r).difference(shapely.union_all([g.buffer(r+1,quad_segs=12) for g in obstacles]))
    components = [g.area for g in shapely.get_parts(room) if g.area>0]
    return dict(free_set_equivalents=free/set_area,probe_radius_mm=r,
                center_components=len(components),center_area_mm2=sum(components),
                largest_center_component_mm2=max(components,default=0))


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("layouts",type=Path)
    parser.add_argument("archive",type=Path)
    parser.add_argument("output",type=Path)
    a=parser.parse_args()
    with zipfile.ZipFile(a.archive) as z, a.output.open("w",newline="",encoding="utf-8") as stream:
        writer=None
        for path in sorted(a.layouts.glob("*.json")):
            inp=json.loads(z.read("dataset/train/"+path.name))
            row={"file":path.name,**profile(inp,json.loads(path.read_bytes()))}
            if writer is None:
                writer=csv.DictWriter(stream,fieldnames=row.keys())
                writer.writeheader()
            writer.writerow(row)
