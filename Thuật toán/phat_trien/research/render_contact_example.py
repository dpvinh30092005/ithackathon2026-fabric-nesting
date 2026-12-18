"""Draw the actual 60-second holdout layouts from leader and NFP contact."""
import json
from pathlib import Path
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from checker import check
from viz import render_svg

NAME = "set_000835"
DEST = ROOT / "research/visuals"
DEST.mkdir(parents=True, exist_ok=True)
inp = json.loads((ROOT / f"data/raw/train/{NAME}.json").read_text(encoding="utf-8"))
leader_dir = sorted((ROOT / "runs").glob("*round2_holdout_leader60"))[-1]
leader = json.loads((leader_dir / f"out/{NAME}.json").read_text(encoding="utf-8"))
candidate = json.loads((ROOT / f"runs/round2_holdout60/contact/out/{NAME}.json").read_text(encoding="utf-8"))
reports = [check(inp, out) for out in (leader, candidate)]
assert all(r["valid"] for r in reports), reports
assert [r["n"] for r in reports] == [11, 12], reports

S = 2
WIDTH, LEFT, BOARD_WIDTH = 2000, 60, 1880
SCALE = BOARD_WIDTH / inp["L"]
BOARD_HEIGHT = inp["W"] * SCALE
COLORS = ["#8cbce0", "#efbb8d", "#99cbb8", "#c4addb", "#e5d382", "#e5a1ad",
          "#91cbd0", "#c9b698", "#a6b4e2", "#c7d79b", "#dfb1cd", "#61bd96"]


def f(size, bold=False):
    path = "C:/Windows/Fonts/segoeuib.ttf" if bold else "C:/Windows/Fonts/segoeui.ttf"
    return ImageFont.truetype(path, size*S)


def text(draw, x, y, value, size=24, color="#192b3e", bold=False):
    draw.text((x*S, y*S), value, fill=color, font=f(size, bold))


def board(draw, y, out):
    draw.rectangle((LEFT*S, y*S, (LEFT+BOARD_WIDTH)*S, (y+BOARD_HEIGHT)*S), fill="white")
    specs = {p["id"]: p for p in inp["pieces"]}
    for piece in out["placements"]:
        color = COLORS[(piece["set_id"]-1) % len(COLORS)]
        if "vertices" in piece:
            points = [((LEFT+x*SCALE)*S, (y+(inp["W"]-yy)*SCALE)*S) for x,yy in piece["vertices"]]
            draw.polygon(points, fill=color, outline="#415569", width=S)
        else:
            x, yy = piece["center"]
            r = specs[piece["piece_id"]]["radius"]
            draw.ellipse(((LEFT+(x-r)*SCALE)*S, (y+(inp["W"]-yy-r)*SCALE)*S,
                          (LEFT+(x+r)*SCALE)*S, (y+(inp["W"]-yy+r)*SCALE)*S),
                         fill=color, outline="#415569", width=S)
    draw.rectangle((LEFT*S, y*S, (LEFT+BOARD_WIDTH)*S, (y+BOARD_HEIGHT)*S), outline="#556a7d", width=2*S)


image = Image.new("RGB", (WIDTH*S, 1320*S), "#f4f6f9")
draw = ImageDraw.Draw(image)
text(draw, 60, 24, "Đối chứng đã lưu 11 bộ → NFP contact 12 bộ", 38, bold=True)
text(draw, 60, 83, f"{NAME} • cùng ngân sách 60 giây/file, 4 luồng • cả hai lời giải hợp lệ", 24, "#52677b")
for title_y, board_y, label, out, rep in [
    (140, 190, "Code leader (Codex đã chạy lại trước đây)", leader, reports[0]),
    (710, 760, "NFP contact", candidate, reports[1]),
]:
    text(draw, 60, title_y, f"{label}: {rep['n']} bộ hoàn chỉnh  |  Sử dụng vải {100*rep['utilization']:.2f}%", 29, bold=True)
    board(draw, board_y, out)
text(draw, 60, 1265, "Mỗi màu biểu thị một bộ hoàn chỉnh. Vùng trắng là phần vải thừa. Tấm vải: 6000 × 1500 mm.", 23, "#52677b")
image.resize((WIDTH,1320), Image.Resampling.LANCZOS).save(DEST / f"nfp_contact_{NAME}_comparison.png")

image = Image.new("RGB", (WIDTH*S, 710*S), "#f4f6f9")
draw = ImageDraw.Draw(image)
text(draw, 60, 24, f"NFP contact: {reports[1]['n']} bộ hoàn chỉnh", 38, bold=True)
text(draw, 60, 85, f"{NAME} • sử dụng vải {100*reports[1]['utilization']:.2f}% • kết quả đã qua checker", 25, "#52677b")
board(draw, 145, candidate)
text(draw, 60, 650, "Mỗi màu là một bộ hoàn chỉnh; vùng trắng là vải thừa. Không lật mảnh, khe cắt được checker kiểm tra.", 23, "#52677b")
image.resize((WIDTH,710), Image.Resampling.LANCZOS).save(DEST / f"nfp_contact_{NAME}.png")
(DEST / f"nfp_contact_{NAME}.svg").write_text(render_svg(inp, candidate, scale=0.4, res=reports[1]), encoding="utf-8")
(DEST / f"nfp_contact_{NAME}_validation.json").write_text(json.dumps({"leader":reports[0],"nfp_contact":reports[1]},indent=2), encoding="utf-8")
print(json.dumps({"leader":reports[0], "nfp_contact":reports[1], "output":str(DEST)}, indent=2))
