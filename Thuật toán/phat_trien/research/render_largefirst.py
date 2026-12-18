"""Render a measured large-first gain as a two-panel review image.

This is a read-only renderer until it finds a positive, complete comparison in
``report_largefirst``.  It never starts the solver.  With no arguments it prefers
the selected candidate's holdout comparison and falls back to its tuning
comparison, with that fallback written into the title.  ``--group``, ``--config``
and ``--file`` make a particular measured case reproducible.
"""
from __future__ import annotations

import argparse
import html
import json
from pathlib import Path
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from checker import check  # noqa: E402
from report_largefirst import CANDIDATES, collect_report  # noqa: E402

OUT_DIR = ROOT / "research/visuals"
OUTPUT_SIZE = (1880, 1240)
BOARD_LEFT = 40
BOARD_WIDTH = 1800
BOARD_TOPS = (190, 700)
PALETTE = ["#8cbce0", "#efbb8d", "#99cbb8", "#c4addb", "#e5d382", "#e5a1ad",
           "#91cbd0", "#c9b698", "#a6b4e2", "#c7d79b", "#dfb1cd", "#61bd96"]
TEXT = "#192b3e"
MUTED = "#52677b"
SHEET = "#ffffff"
OUTLINE = "#415569"


def _font_path(bold=False):
    candidates = (["C:/Windows/Fonts/segoeuib.ttf", "C:/Windows/Fonts/arialbd.ttf"] if bold else
                  ["C:/Windows/Fonts/segoeui.ttf", "C:/Windows/Fonts/arial.ttf"])
    candidates += ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold
                   else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]
    return next((path for path in candidates if Path(path).exists()), None)


def _font(size, bold=False):
    path = _font_path(bold)
    return ImageFont.truetype(path, size * 2) if path else ImageFont.load_default()


def _normal_name(value):
    name = Path(value).name
    if not name.endswith(".json"):
        name += ".json"
    if not name.startswith("set_"):
        raise ValueError("file must be a dataset name such as set_000123.json")
    return name


def _color(set_id):
    try:
        index = max(0, int(set_id) - 1)
    except (TypeError, ValueError):
        index = 0
    return PALETTE[index % len(PALETTE)]


def _read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def _load_case(report, group, config, filename):
    key = f"{group}/{config}"
    comparison = report["comparisons"].get(key)
    if not comparison or not comparison.get("available"):
        return None, f"{key} is missing or incomplete"
    if filename is None:
        rows = comparison.get("top_savings", [])
    else:
        # An explicit case may be outside the report's top-five examples.
        reference = {r["file"]: r for r in report["runs"][f"{group}/contact"]["rows"]}
        rows = []
        for candidate in report["runs"][key]["rows"]:
            previous = reference.get(candidate["file"])
            if candidate["file"] == filename and previous:
                rows.append({"file": filename, "reference_n": previous["n"],
                             "candidate_n": candidate["n"],
                             "WA_saved": previous["WA"] - candidate["WA"]})
    if not rows:
        return None, f"{key} has no positive WA-saving case"
    row = max(rows, key=lambda item: (item["WA_saved"], item["file"]))
    if row["WA_saved"] <= 0:
        return None, f"{key} has no positive WA-saving case"
    return {"group": group, "config": config, "file": row["file"],
            "comparison": comparison, "row": row}, None


def choose_case(report, group=None, config=None, filename=None):
    """Return (case, label, message), preferring holdout then tuning."""
    winner = report.get("selection", {}).get("winner")
    if config is not None and config not in CANDIDATES:
        return None, None, f"unknown candidate config {config!r}"
    candidates = [config] if config else ([winner] if winner else list(CANDIDATES))
    candidates = [item for item in candidates if item]
    if group:
        for candidate in candidates:
            case, message = _load_case(report, group, candidate, filename)
            if case:
                return case, "Holdout" if group == "holdout" else "Tuning", None
        return None, None, message if candidates else "no selected candidate"
    # Default: a completed holdout is the evidence to show.  Tuning is explicitly
    # labelled only when no selected-candidate holdout gain is available.
    for candidate in candidates:
        case, _ = _load_case(report, "holdout", candidate, filename)
        if case:
            return case, "Holdout", None
    for candidate in candidates:
        case, _ = _load_case(report, "train", candidate, filename)
        if case:
            return case, "Tuning fallback", None
    return None, None, "no positive complete holdout or tuning gain is available"


def _board_points(inp, placement, top, scale, factor=1):
    def point(x, y):
        return ((BOARD_LEFT + x * scale) * factor,
                (top + (float(inp["W"]) - y) * scale) * factor)
    if "vertices" in placement:
        return [point(float(x), float(y)) for x, y in placement["vertices"]]
    return None


def draw_board(draw, inp, out, top, scale, factor=1):
    width = BOARD_WIDTH * factor
    height = float(inp["W"]) * scale * factor
    left = BOARD_LEFT * factor
    y = top * factor
    draw.rectangle((left, y, left + width, y + height), fill=SHEET)
    specs = {piece["id"]: piece for piece in inp["pieces"]}
    for placement in out.get("placements", []):
        fill = _color(placement.get("set_id"))
        points = _board_points(inp, placement, top, scale, factor)
        if points:
            draw.polygon(points, fill=fill, outline=OUTLINE, width=max(1, factor))
            continue
        if "center" in placement:
            spec = specs.get(placement.get("piece_id"), {})
            if "radius" not in spec:
                continue
            cx, cy = map(float, placement["center"])
            radius = float(spec["radius"])
            x0, y0 = ((BOARD_LEFT + (cx - radius) * scale) * factor,
                      (top + (float(inp["W"]) - cy - radius) * scale) * factor)
            x1, y1 = ((BOARD_LEFT + (cx + radius) * scale) * factor,
                      (top + (float(inp["W"]) - cy + radius) * scale) * factor)
            draw.ellipse((x0, y0, x1, y1), fill=fill, outline=OUTLINE, width=max(1, factor))
    draw.rectangle((left, y, left + width, y + height), outline="#556a7d", width=2 * factor)


def _metric(report, group, config, filename):
    run = report["runs"].get(f"{group}/{config}", {})
    row = next((row for row in run.get("rows", []) if row["file"] == filename), None)
    return f"{row['time_s']:.2f} s thực tế" if row else "chưa có thời gian thực tế"


def _heading(case, evidence_label):
    return (
        f"Xếp rập: contact {case['row']['reference_n']} bộ → {case['config']} {case['row']['candidate_n']} bộ",
        f"{case['file']} • {evidence_label} • WA tiết kiệm {case['row']['WA_saved']:,.2f} mm² • cả hai hợp lệ",
    )


def _panel_labels(case, reference, candidate):
    return [("Contact", reference, case["row"]["reference_n"], "contact"),
            (f"Large-first {case['config']}", candidate, case["row"]["candidate_n"], case["config"])]


def render_png(inp, reference, candidate, case, evidence_label, out_path):
    factor = 2
    image = Image.new("RGB", (OUTPUT_SIZE[0] * factor, OUTPUT_SIZE[1] * factor), "#f4f6f9")
    draw = ImageDraw.Draw(image)
    def text(x, y, value, size=24, color=TEXT, bold=False):
        draw.text((x * factor, y * factor), value, fill=color, font=_font(size, bold))
    title, subtitle = _heading(case, evidence_label)
    text(40, 24, title, 34, bold=True)
    text(40, 78, subtitle, 22, MUTED)
    for top, (label, out, count, config) in zip(BOARD_TOPS, _panel_labels(case, reference, candidate)):
        timing = _metric(case["report"], case["group"], config, case["file"])
        text(40, top - 42, f"{label}: {count} bộ hoàn chỉnh  •  ngân sách 20 s  •  {timing}", 24, bold=True)
        draw_board(draw, inp, out, top, BOARD_WIDTH / float(inp["L"]), factor)
    text(40, 1181, "Tấm vải gốc: 6000 × 1500 mm • 8 tiến trình × 2 luồng • mỗi màu là một bộ; vùng trắng là vải thừa.", 19, MUTED)
    text(40, 1210, "Nhỏ sau cùng là thứ tự đặt; các mảnh nhỏ vẫn có thể lấp khe trên toàn tấm vải.", 18, MUTED)
    image.resize(OUTPUT_SIZE, Image.Resampling.LANCZOS).save(out_path)


def svg_board(parts, inp, out, top, scale):
    W = float(inp["W"])
    parts.append(f'<rect x="{BOARD_LEFT}" y="{top}" width="{BOARD_WIDTH}" height="{W * scale:.3f}" fill="{SHEET}" stroke="#556a7d" stroke-width="1"/>')
    specs = {piece["id"]: piece for piece in inp["pieces"]}
    for placement in out.get("placements", []):
        fill = _color(placement.get("set_id"))
        stroke = OUTLINE
        if "vertices" in placement:
            points = " ".join(f"{BOARD_LEFT + float(x) * scale:.3f},{top + (W - float(y)) * scale:.3f}" for x, y in placement["vertices"])
            parts.append(f'<polygon points="{points}" fill="{fill}" stroke="{stroke}" stroke-width="0.7"/>')
        elif "center" in placement:
            spec = specs.get(placement.get("piece_id"), {})
            if "radius" in spec:
                cx, cy = map(float, placement["center"])
                parts.append(f'<circle cx="{BOARD_LEFT + cx * scale:.3f}" cy="{top + (W - cy) * scale:.3f}" r="{float(spec["radius"]) * scale:.3f}" fill="{fill}" stroke="{stroke}" stroke-width="0.7"/>')


def render_svg(inp, reference, candidate, case, evidence_label, out_path):
    scale = BOARD_WIDTH / float(inp["L"])
    title, subtitle = _heading(case, evidence_label)
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{OUTPUT_SIZE[0]}" height="{OUTPUT_SIZE[1]}" viewBox="0 0 {OUTPUT_SIZE[0]} {OUTPUT_SIZE[1]}">',
             '<rect width="100%" height="100%" fill="#f4f6f9"/>',
             f'<text x="40" y="58" font-family="Segoe UI, sans-serif" font-size="34" font-weight="700" fill="{TEXT}">{html.escape(title)}</text>',
             f'<text x="40" y="101" font-family="Segoe UI, sans-serif" font-size="22" fill="{MUTED}">{html.escape(subtitle)}</text>']
    for top, (label, out, count, config) in zip(BOARD_TOPS, _panel_labels(case, reference, candidate)):
        timing = _metric(case["report"], case["group"], config, case["file"])
        caption = f"{label}: {count} bộ hoàn chỉnh • ngân sách 20 s • {timing}"
        parts.append(f'<text x="40" y="{top - 15}" font-family="Segoe UI, sans-serif" font-size="24" font-weight="700" fill="{TEXT}">{html.escape(caption)}</text>')
        svg_board(parts, inp, out, top, scale)
    parts += [f'<text x="40" y="1202" font-family="Segoe UI, sans-serif" font-size="19" fill="{MUTED}">Tấm vải gốc: 6000 × 1500 mm · 8 tiến trình × 2 luồng · mỗi màu là một bộ; vùng trắng là vải thừa.</text>',
              f'<text x="40" y="1230" font-family="Segoe UI, sans-serif" font-size="18" fill="{MUTED}">Nhỏ sau cùng là thứ tự đặt; các mảnh nhỏ vẫn có thể lấp khe trên toàn tấm vải.</text>', '</svg>']
    out_path.write_text("\n".join(parts), encoding="utf-8")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--group", choices=("holdout", "train"), help="comparison group; default prefers holdout")
    parser.add_argument("--config", choices=CANDIDATES, help="large-first candidate")
    parser.add_argument("--file", dest="filename", help="dataset filename, e.g. set_000123.json")
    args = parser.parse_args(argv)
    try:
        filename = _normal_name(args.filename) if args.filename else None
        report = collect_report(ROOT)
        case, label, message = choose_case(report, args.group, args.config, filename)
        if case is None:
            print(f"No image created: {message}.")
            return 0
        case["report"] = report
        inp_path = ROOT / "data/raw/train" / case["file"]
        ref_path = ROOT / "runs/largefirst_20261213" / case["group"] / "contact" / "out" / case["file"]
        cand_path = ROOT / "runs/largefirst_20261213" / case["group"] / case["config"] / "out" / case["file"]
        if not inp_path.exists() or not ref_path.exists() or not cand_path.exists():
            print("No image created: the selected input or layout JSON is missing.")
            return 0
        inp, reference, candidate = _read_json(inp_path), _read_json(ref_path), _read_json(cand_path)
        if (inp.get("L"), inp.get("W")) != (6000, 1500):
            print("No image created: the original sheet is not 6000 × 1500 mm.")
            return 0
        reference_result, candidate_result = check(inp, reference), check(inp, candidate)
        if not reference_result["valid"] or not candidate_result["valid"]:
            print("No image created: checker rejected one of the selected layouts.")
            return 0
        actual_gain = reference_result["WA"] - candidate_result["WA"]
        if actual_gain <= 0:
            print("No image created: checker-confirmed WA gain is not positive.")
            return 0
        if ([reference_result["n"], candidate_result["n"]] !=
                [case["row"]["reference_n"], case["row"]["candidate_n"]] or
                abs(actual_gain - case["row"]["WA_saved"]) >= 0.01):
            print("No image created: validated layouts differ from their CSV measurements.")
            return 0
        case["row"]["WA_saved"] = actual_gain
        stem = Path(case["file"]).stem
        prefix = f"largefirst_{case['group']}_{case['config']}_{stem}_comparison"
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        png_path, svg_path = OUT_DIR / f"{prefix}.png", OUT_DIR / f"{prefix}.svg"
        render_png(inp, reference, candidate, case, label, png_path)
        render_svg(inp, reference, candidate, case, label, svg_path)
        validation = {"group": case["group"], "config": case["config"], "file": case["file"],
                      "evidence": label, "reference_path": str(ref_path), "candidate_path": str(cand_path),
                      "reference": reference_result, "candidate": candidate_result,
                      "WA_saved": actual_gain}
        (OUT_DIR / f"{prefix}_validation.json").write_text(
            json.dumps(validation, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(json.dumps({"group": case["group"], "config": case["config"], "file": case["file"],
                          "evidence": label, "reference_n": reference_result["n"],
                          "candidate_n": candidate_result["n"], "WA_saved": actual_gain,
                          "png": str(png_path), "svg": str(svg_path)}, indent=2))
        return 0
    except (OSError, ValueError, KeyError, TypeError, json.JSONDecodeError) as error:
        print(f"No image created: {error}.")
        return 0


if __name__ == "__main__":
    raise SystemExit(main())
