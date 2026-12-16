"""Deterministic generator of statement-valid synthetic instances (held-out test set).

Usage:
    python tools/gen_instances.py --seed 2026 --count 60 --out data/synth/

The fixed held-out set is produced by exactly that command; data/ is not tracked, so the
generator + seed are the source of truth. Everything here comes from the statement
(docs/SPEC.md section 1), never from data/raw/train statistics:
  {"L": int, "W": int, "pieces": [...]}, gap 1 mm (not in the file); piece = "id" (string),
  "quantity" (int >= 1) and either "vertices" (simple CCW polygon, area > 0, no holes, no two
  consecutive equal vertices, collinear allowed, <= 6 decimals, 3..256 vertices, may be
  concave) or "radius" (int >= 1); <= 30 types, <= 40 pieces per set.

Instance k gets family FAMILIES[k % 9]; the family is tagged in the file name
(set_<k>_<letter>_<name>.json, so tools/bench.py --all picks it up) and in every piece id
(<letter><k>_<kind><j>):
  a circles      circles only
  b mixed        circles mixed with polygons
  c concave      L / T / U / star / random star-shaped polygons
  d hivert       high vertex counts (up to 256): near-circular, wavy, collinear runs
  e many         many types (up to 30) and many pieces (up to 40)
  f large        few large pieces (spanning up to ~90 % of the short sheet side), small n
  g strips       thin strips and near-rectangles in arbitrary input orientation
  h sheets       non-default sheets (3000x1000, 8000x2000, 2500x2500, 1500x4000, ...)
  i nofit        one piece type that fits in no orientation -> n must be 0

Every polygon is checked after rounding (shapely: simple, valid, area > 0; CCW; no repeated
consecutive vertex); a candidate that fails is redrawn deterministically. Every piece outside
family i is checked to fit the sheet in some orientation (sampled every 0.25 deg).
"""
from __future__ import annotations

import argparse
import json
import math
import os
import random
import sys

import numpy as np
from shapely.geometry import LinearRing, Polygon

FAMILIES = [("a", "circles"), ("b", "mixed"), ("c", "concave"), ("d", "hivert"),
            ("e", "many"), ("f", "large"), ("g", "strips"), ("h", "sheets"), ("i", "nofit")]
MAX_TYPES = 30
MAX_PIECES = 40
MAX_VERTS = 256
DEFAULT_SHEET = (6000, 1500)
OTHER_SHEETS = [(3000, 1000), (8000, 2000), (2500, 2500), (1500, 4000), (4000, 800),
                (1200, 1200), (10000, 1200)]
_ANGLES = np.radians(np.arange(0.0, 180.0, 0.25))


# ------------------------------------------------------------------------- local shapes
# All shapes are built CCW around the origin with nominal sizes ~10..400; they are scaled
# per instance afterwards.

def rect(w, h):
    return [(0, 0), (w, 0), (w, h), (0, h)]


def tri(rng, s):
    while True:
        p = [(rng.uniform(0, s), rng.uniform(0, s)) for _ in range(3)]
        a = 0.5 * ((p[1][0] - p[0][0]) * (p[2][1] - p[0][1]) - (p[2][0] - p[0][0]) * (p[1][1] - p[0][1]))
        if abs(a) > 0.08 * s * s:
            return p


def l_shape(w, h, tw, th):
    return [(0, 0), (w, 0), (w, th), (tw, th), (tw, h), (0, h)]


def t_shape(w, h, stem_w, bar_h):
    x0 = (w - stem_w) / 2
    return [(x0, 0), (x0 + stem_w, 0), (x0 + stem_w, h - bar_h), (w, h - bar_h), (w, h),
            (0, h), (0, h - bar_h), (x0, h - bar_h)]


def u_shape(w, h, wall, base):
    return [(0, 0), (w, 0), (w, h), (w - wall, h), (w - wall, base), (wall, base), (wall, h), (0, h)]


def star(k, ro, ri, phase=0.0):
    pts = []
    for i in range(2 * k):
        a = phase + math.pi * i / k
        r = ro if i % 2 == 0 else ri
        pts.append((r * math.cos(a), r * math.sin(a)))
    return pts


def random_star(rng, n, rmin, rmax):
    """Star-shaped w.r.t. the origin: strictly increasing angles -> simple by construction."""
    step = 2 * math.pi / n  # one angle per sector -> gaps < 2 * step < pi for n >= 5
    ang = [(i + rng.uniform(0.1, 0.9)) * step for i in range(n)]
    return [(r * math.cos(a), r * math.sin(a)) for a, r in
            ((a, rng.uniform(rmin, rmax)) for a in ang)]


def convex_random(rng, n, s):
    from shapely.geometry import MultiPoint
    pts = [(rng.uniform(0, s), rng.uniform(0, s * rng.uniform(0.3, 1.0))) for _ in range(n)]
    hull = MultiPoint(pts).convex_hull
    c = list(hull.exterior.coords)[:-1]
    return c if len(c) >= 3 else rect(s, s / 2)


def near_circle(n, R, rng, jitter=0.0):
    ph = rng.uniform(0, 2 * math.pi)
    return [(R * (1 + rng.uniform(-jitter, jitter)) * math.cos(ph + 2 * math.pi * i / n),
             R * (1 + rng.uniform(-jitter, jitter)) * math.sin(ph + 2 * math.pi * i / n))
            for i in range(n)]


def wavy(n, R, amp, freq, phase=0.0):
    return [(R * (1 + amp * math.sin(freq * 2 * math.pi * i / n + phase)) * math.cos(2 * math.pi * i / n),
             R * (1 + amp * math.sin(freq * 2 * math.pi * i / n + phase)) * math.sin(2 * math.pi * i / n))
            for i in range(n)]


def subdivide(pts, total):
    """Insert collinear points on the edges until about `total` vertices (<= MAX_VERTS)."""
    m = len(pts)
    total = max(m, min(total, MAX_VERTS))
    lens = [math.dist(pts[i], pts[(i + 1) % m]) for i in range(m)]
    per = sum(lens)
    extra = total - m
    ks = [int(extra * lens[i] / per) if per > 0 else 0 for i in range(m)]  # floor: sum <= extra
    out = []
    for i in range(m):
        a, b = pts[i], pts[(i + 1) % m]
        for j in range(ks[i] + 1):
            t = j / (ks[i] + 1)
            out.append((a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])))
    return out


def strip(rng, length, width):
    kind = rng.randrange(4)
    if kind == 0:
        return rect(length, width)
    if kind == 1:  # trapezoid
        d = rng.uniform(0.0, 0.4) * width
        return [(0, 0), (length, 0), (length - d, width), (d, width)]
    if kind == 2:  # near-rectangle: one corner nudged by < 3 % of the width
        e = rng.uniform(0.005, 0.03) * width
        return [(0, 0), (length, 0), (length + e, width), (0, width - e)]
    # parallelogram
    d = rng.uniform(0.0, 0.5) * width
    return [(0, 0), (length, 0), (length + d, width), (d, width)]


# ------------------------------------------------------------------------- generic pieces
def poly_piece(kind, pts):
    return {"kind": kind, "pts": [(float(x), float(y)) for x, y in pts]}


def circle_piece(r):
    return {"kind": "circle", "r": float(r)}


def any_simple(rng):
    c = rng.randrange(6)
    s = rng.uniform(40, 300)
    if c == 0:
        return poly_piece("rect", rect(s, s * rng.uniform(0.2, 1.0)))
    if c == 1:
        return poly_piece("tri", tri(rng, s))
    if c == 2:
        return poly_piece("cvx", convex_random(rng, rng.randint(5, 14), s))
    if c == 3:
        return poly_piece("rstar", random_star(rng, rng.randint(5, 20), s * 0.3, s * 0.6))
    if c == 4:
        return poly_piece("L", l_shape(s, s * rng.uniform(0.5, 1.5), s * rng.uniform(0.2, 0.6),
                                       s * rng.uniform(0.2, 0.6)))
    return circle_piece(s * rng.uniform(0.2, 0.6))


def concave_piece(rng):
    c = rng.randrange(5)
    s = rng.uniform(60, 300)
    if c == 0:
        w, h = s, s * rng.uniform(0.6, 2.0)
        return poly_piece("L", l_shape(w, h, w * rng.uniform(0.15, 0.6), h * rng.uniform(0.15, 0.6)))
    if c == 1:
        w, h = s, s * rng.uniform(0.6, 1.6)
        return poly_piece("T", t_shape(w, h, w * rng.uniform(0.15, 0.5), h * rng.uniform(0.15, 0.5)))
    if c == 2:
        w, h = s, s * rng.uniform(0.5, 1.5)
        return poly_piece("U", u_shape(w, h, w * rng.uniform(0.08, 0.3), h * rng.uniform(0.1, 0.5)))
    if c == 3:
        return poly_piece("star", star(rng.randint(3, 12), s / 2, s / 2 * rng.uniform(0.2, 0.7),
                                       rng.uniform(0, math.pi)))
    return poly_piece("rstar", random_star(rng, rng.randint(6, 60), s * 0.15, s * 0.5))


def hivert_piece(rng):
    c = rng.randrange(5)
    s = rng.uniform(60, 350)
    n = rng.choice([64, 96, 128, 200, 256, rng.randint(100, 256)])
    if c == 0:
        return poly_piece("ncirc", near_circle(n, s / 2, rng, jitter=rng.choice([0.0, 0.002, 0.02])))
    if c == 1:
        return poly_piece("wavy", wavy(n, s / 2, rng.uniform(0.03, 0.25), rng.randint(3, 16),
                                       rng.uniform(0, 6.28)))
    if c == 2:
        base = rect(s, s * rng.uniform(0.2, 1.0)) if rng.random() < 0.5 else \
            l_shape(s, s, s * rng.uniform(0.2, 0.6), s * rng.uniform(0.2, 0.6))
        return poly_piece("colin", subdivide(base, n))
    if c == 3:
        return poly_piece("star", star(min(n // 2, 128), s / 2, s / 2 * rng.uniform(0.6, 0.9)))
    return poly_piece("rstar", random_star(rng, n, s * 0.3, s * 0.5))


def strip_piece(rng):
    w = rng.uniform(5, 40)
    return poly_piece("strip", strip(rng, w * rng.uniform(10, 80), w))


# ------------------------------------------------------------------------- geometry helpers
def shoelace(pts):
    a = 0.0
    for i in range(len(pts)):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % len(pts)]
        a += x1 * y2 - x2 * y1
    return 0.5 * a


def max_fit_scale(piece, L, W):
    """Largest uniform scale at which the piece fits [0,L]x[0,W] in some sampled rotation."""
    if piece["kind"] == "circle":
        return min(L, W) / (2 * piece["r"])
    P = np.asarray(piece["pts"], dtype=float)
    c, s = np.cos(_ANGLES)[:, None], np.sin(_ANGLES)[:, None]
    X = c * P[:, 0] - s * P[:, 1]
    Y = s * P[:, 0] + c * P[:, 1]
    w = X.max(axis=1) - X.min(axis=1)
    h = Y.max(axis=1) - Y.min(axis=1)
    return float(np.max(np.minimum(L / w, W / h)))


def fits(piece_out, L, W) -> bool:
    if "radius" in piece_out:
        return 2 * piece_out["radius"] <= min(L, W)
    return max_fit_scale({"kind": "poly", "pts": piece_out["vertices"]}, L, W) >= 1.0


def area(piece):
    return math.pi * piece["r"] ** 2 if piece["kind"] == "circle" else abs(shoelace(piece["pts"]))


def round_pts(pts, dec):
    return [(round(x, dec) + 0.0, round(y, dec) + 0.0) for x, y in pts]


def valid_polygon(pts) -> bool:
    m = len(pts)
    if m < 3 or m > MAX_VERTS:
        return False
    if any(pts[i] == pts[(i + 1) % m] for i in range(m)):
        return False
    if shoelace(pts) <= 0:
        return False
    ring = LinearRing(pts)
    poly = Polygon(pts)
    return ring.is_simple and poly.is_valid and poly.area > 0


def place_input(rng, pts, dec):
    """Random input orientation + offset, rounded to `dec` decimals, CCW, validated."""
    for attempt in range(30):
        a = rng.uniform(0, 2 * math.pi) if attempt < 29 else 0.0
        ox, oy = rng.uniform(-500, 3000), rng.uniform(-500, 3000)
        c, s = math.cos(a), math.sin(a)
        q = [(ox + c * x - s * y, oy + s * x + c * y) for x, y in pts]
        if shoelace(q) < 0:
            q.reverse()
        d = dec if attempt < 20 else 6
        r = round_pts(q, d)
        if valid_polygon(r):
            return r
    raise RuntimeError("could not produce a valid rounded polygon")


# ------------------------------------------------------------------------- families
def fam_pieces(fam, rng):
    """Return (list of (piece, qty), target set-area fraction, fit cap)."""
    items = []
    if fam == "a":
        nt = rng.randint(1, 8)
        rmax = rng.uniform(30, 300)
        for _ in range(nt):
            items.append(circle_piece(rmax * math.exp(rng.uniform(math.log(0.05), 0))))
        target, cap = rng.uniform(0.04, 0.4), 0.95
    elif fam == "b":
        for _ in range(rng.randint(2, 12)):
            items.append(circle_piece(rng.uniform(10, 200)) if rng.random() < 0.4
                         else (concave_piece(rng) if rng.random() < 0.5 else any_simple(rng)))
        target, cap = rng.uniform(0.05, 0.4), 0.95
    elif fam == "c":
        for _ in range(rng.randint(3, 12)):
            items.append(concave_piece(rng))
        target, cap = rng.uniform(0.05, 0.4), 0.95
    elif fam == "d":
        for _ in range(rng.randint(2, 10)):
            items.append(hivert_piece(rng) if rng.random() < 0.75 else any_simple(rng))
        target, cap = rng.uniform(0.05, 0.4), 0.95
    elif fam == "e":
        nt = rng.choice([30, rng.randint(20, 30)])
        gens = [any_simple, concave_piece, hivert_piece, strip_piece]
        for _ in range(nt):
            items.append(rng.choice(gens)(rng))
        target, cap = rng.uniform(0.1, 0.5), 0.95
    elif fam == "f":
        for _ in range(rng.randint(1, 4)):
            items.append(rng.choice([any_simple, concave_piece, hivert_piece])(rng))
        target, cap = rng.uniform(0.4, 0.9), rng.uniform(0.75, 0.92)
    elif fam == "g":
        for _ in range(rng.randint(2, 10)):
            items.append(strip_piece(rng) if rng.random() < 0.8 else any_simple(rng))
        target, cap = rng.uniform(0.05, 0.4), 0.95
    elif fam == "h":
        for _ in range(rng.randint(2, 14)):
            items.append(rng.choice([any_simple, concave_piece, hivert_piece, strip_piece])(rng))
        target, cap = rng.uniform(0.05, 0.4), 0.95
    else:  # i: a normal set; the impossible piece is added later
        for _ in range(rng.randint(1, 8)):
            items.append(rng.choice([any_simple, concave_piece])(rng))
        target, cap = rng.uniform(0.02, 0.2), 0.95
    # quantities: sum <= MAX_PIECES (family e aims at the limit)
    nt = len(items)
    if fam == "e":
        total = rng.choice([MAX_PIECES, rng.randint(nt, MAX_PIECES)])
    elif fam == "f":
        total = rng.randint(nt, min(MAX_PIECES, 2 * nt + 1))
    else:
        total = rng.randint(nt, min(MAX_PIECES, nt * rng.randint(1, 6)))
    if fam == "i":
        total = min(total, MAX_PIECES - 1)
    qty = [1] * nt
    for _ in range(total - nt):
        qty[rng.randrange(nt)] += 1
    return list(zip(items, qty)), target, cap


def impossible_piece(rng, L, W, tag):
    m = min(L, W)
    c = rng.randrange(4)
    if c == 0:
        return {"id": f"{tag}_nofitcirc", "quantity": 1,
                "radius": int(math.ceil(m / 2)) + rng.randint(1, 60)}
    if c == 1:
        a = m * rng.uniform(1.02, 1.2)
        pts = rect(a, a * rng.uniform(1.0, 1.4))
        kind = "nofitrect"
    elif c == 2:  # regular hexagon: min width sqrt(3) R > m
        R = m / math.sqrt(3) * rng.uniform(1.03, 1.2)
        pts = [(R * math.cos(math.pi / 3 * i), R * math.sin(math.pi / 3 * i)) for i in range(6)]
        kind = "nofithex"
    else:  # strip longer than the sheet diagonal
        length = math.hypot(L, W) * rng.uniform(1.02, 1.1)
        pts = rect(length, rng.uniform(3, 20))
        kind = "nofitstrip"
    return {"id": f"{tag}_{kind}", "quantity": 1, "vertices": place_input(rng, pts, 6)}


def make_instance(seed: int, k: int, fam: str | None = None) -> tuple[str, dict]:
    rng = random.Random(seed * 1_000_003 + k)
    if fam is None:
        fam, name = FAMILIES[k % len(FAMILIES)]
    else:
        name = dict(FAMILIES)[fam]
    if fam == "h":
        L, W = OTHER_SHEETS[(k // len(FAMILIES)) % len(OTHER_SHEETS)]
    elif fam == "i" and rng.random() < 0.3:
        L, W = rng.choice(OTHER_SHEETS)
    else:
        L, W = DEFAULT_SHEET
    items, target, cap = fam_pieces(fam, rng)
    a_set = sum(q * area(p) for p, q in items)
    s = math.sqrt(target * L * W / a_set)
    s = min(s, cap * min(max_fit_scale(p, L, W) for p, _ in items))
    # coordinate precision for this instance: integers, 1-3 or 6 decimals
    dec = rng.choice([0, 1, 3, 6, 6, 6]) if fam not in ("d", "g") else rng.choice([3, 6])
    tag = f"{fam}{k}"
    pieces = []
    for j, (p, q) in enumerate(items):
        pid = f"{tag}_{p['kind']}{j}"
        if p["kind"] == "circle":
            r = max(1, int(round(p["r"] * s)))
            while 2 * r > min(L, W) * cap and r > 1:
                r -= 1
            pieces.append({"id": pid, "quantity": q, "radius": r})
        else:
            pts = [(x * s, y * s) for x, y in p["pts"]]
            pieces.append({"id": pid, "quantity": q, "vertices": place_input(rng, pts, dec)})
    if fam == "i":
        pieces.insert(rng.randrange(len(pieces) + 1), impossible_piece(rng, L, W, tag))
    inst = {"L": L, "W": W, "pieces": pieces}
    check_instance(inst, expect_nofit=(fam == "i"))
    return f"set_{k:03d}_{fam}_{name}.json", inst


def check_instance(inst: dict, expect_nofit: bool = False) -> None:
    L, W = inst["L"], inst["W"]
    ps = inst["pieces"]
    assert isinstance(L, int) and isinstance(W, int) and L > 0 and W > 0
    assert 1 <= len(ps) <= MAX_TYPES, len(ps)
    assert sum(p["quantity"] for p in ps) <= MAX_PIECES
    assert len({p["id"] for p in ps}) == len(ps)
    nofit = 0
    for p in ps:
        if "radius" in p:
            assert isinstance(p["radius"], int) and p["radius"] >= 1
        else:
            assert valid_polygon([tuple(v) for v in p["vertices"]]), p["id"]
        if not fits(p, L, W):
            nofit += 1
    assert (nofit >= 1) if expect_nofit else (nofit == 0), (expect_nofit, nofit)


# ------------------------------------------------------------------------- output
def _num(x) -> str:
    if isinstance(x, int):
        return str(x)
    s = f"{x:.6f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def dumps(inst: dict) -> str:
    lines = [f'{{"L": {inst["L"]}, "W": {inst["W"]}, "pieces": [']
    for i, p in enumerate(inst["pieces"]):
        head = f'  {{"id": {json.dumps(p["id"])}, "quantity": {p["quantity"]}, '
        if "radius" in p:
            body = f'"radius": {p["radius"]}}}'
        else:
            body = '"vertices": [' + ", ".join(f"[{_num(x)}, {_num(y)}]" for x, y in p["vertices"]) + "]}"
        lines.append(head + body + ("," if i + 1 < len(inst["pieces"]) else ""))
    lines.append("]}")
    return "\n".join(lines) + "\n"


def generate(seed: int, count: int, out: str) -> list[str]:
    os.makedirs(out, exist_ok=True)
    names = []
    for k in range(count):
        name, inst = make_instance(seed, k)
        with open(os.path.join(out, name), "w", encoding="utf-8", newline="\n") as f:
            f.write(dumps(inst))
        names.append(name)
    return names


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Generate statement-valid synthetic instances.")
    ap.add_argument("--seed", type=int, default=2026)
    ap.add_argument("--count", type=int, default=60)
    ap.add_argument("--out", default="data/synth")
    a = ap.parse_args(argv)
    names = generate(a.seed, a.count, a.out)
    fams: dict[str, int] = {}
    for n in names:
        key = n.split("_", 2)[2][:-5]
        fams[key] = fams.get(key, 0) + 1
    print(f"wrote {len(names)} instances to {a.out}: "
          + ", ".join(f"{k}={v}" for k, v in sorted(fams.items())), file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
