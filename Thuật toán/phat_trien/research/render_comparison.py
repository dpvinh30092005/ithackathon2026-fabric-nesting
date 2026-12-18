"""Render actual validated placements; drawing is only a preview, never solver geometry."""
import json
from pathlib import Path
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from checker import check

S = 2
im = Image.new("RGB", (1600*S, 1000*S), "#f5f6f8")
draw = ImageDraw.Draw(im)


def font(n):
    return ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", n*S)


def text(x, y, s, n=21, fill="#18212f"):
    draw.text((x*S, y*S), s, font=font(n), fill=fill)


text(42, 18, "Xếp rập: ví dụ cải thiện từ 8 lên 9 bộ hoàn chỉnh", 30)
text(42, 63, "set_000750 • cùng ngân sách 20 giây • cả hai lời giải qua checker", 19, "#536274")
inp = json.loads((ROOT / "data/raw/train/set_000750.json").read_text())
colors = ["#a9cce3", "#f5cba7", "#a3d5bf", "#d7bde2", "#f7dc6f", "#f1aeb5", "#a9dfdc", "#d2c6aa", "#adc2f0"]
for top, label, rel in [
    (122, "Baseline", "runs/20261212-173939_baseline20/out/set_000750.json"),
    (557, "Đa dạng hóa thứ tự xếp, jitter = 0.35", "runs/best_training_20261212/out/set_000750.json"),
]:
    out = json.loads((ROOT / rel).read_text())
    rep = check(inp, out)
    assert rep["valid"]
    text(42, top, f"{label}: {rep['n']} bộ | sử dụng vải {rep['utilization']*100:.2f}%", 23)
    x0, y0, scale = 43, top+42, 1512/6000
    draw.rectangle((x0*S, y0*S, (x0+6000*scale)*S, (y0+1500*scale)*S), fill="white", outline="#5c6774", width=2*S)
    for pl in out["placements"]:
        pts = [((x0+x*scale)*S, (y0+(1500-y)*scale)*S) for x,y in pl["vertices"]]
        draw.polygon(pts, fill=colors[(pl["set_id"]-1) % len(colors)], outline="#42546b", width=1*S)
im.resize((1600,1000), Image.Resampling.LANCZOS).save(ROOT / "research/comparison_set_000750.png")
