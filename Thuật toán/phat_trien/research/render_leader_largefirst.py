"""Render saved results only; the reference is an assistant rerun, not a leader-supplied layout."""
import csv
import html
import hashlib
import json
from pathlib import Path
import sys

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from checker import check
from render_largefirst import draw_board, svg_board, _font, BOARD_WIDTH


def main():
    run = ROOT / "runs/largefirst_leader_visual_20261213"
    selection = json.loads((run / "comparison.json").read_text())["selected"]
    if not selection:
        raise RuntimeError("No measured original-leader gain is available")
    name = selection["file"]
    frozen = ROOT.parent / "doi_chung_co_dinh"
    manifest = json.loads((frozen / "manifest.json").read_text())
    reference = frozen / "bo_cuc" / name
    source_input = frozen / "dau_vao" / name
    assert hashlib.sha256(reference.read_bytes()).hexdigest() == manifest["records"][name]["layout_sha256"]
    assert hashlib.sha256(source_input.read_bytes()).hexdigest() == manifest["records"][name]["input_sha256"]
    inp = json.loads(source_input.read_text())
    assert [inp["L"], inp["W"]] == [6000, 1500]
    layouts = {"leader":json.loads(reference.read_text()),
               "large50":json.loads((run/"large50/out"/name).read_text())}
    reports = {c:check(inp,out) for c,out in layouts.items()}
    assert all(r["valid"] for r in reports.values())
    rows = {c:next(r for r in csv.DictReader((run/c/"results.csv").open()) if r["file"] == name)
            for c in layouts}
    for config in layouts:
        meta = json.loads((run/config/"meta.json").read_text())
        assert meta["solver_args"][:6] == ["--time","20","--threads","2","--seed","1"]
        assert reports[config]["n"] == int(rows[config]["n"])
    saved = reports["leader"]["WA"]-reports["large50"]["WA"]
    assert saved > 0
    reduction = saved/reports["leader"]["WA"]*100
    dest = ROOT / "research/visuals"
    dest.mkdir(exist_ok=True)
    prefix = f"leader_vs_largefirst_{Path(name).stem}"
    factor = 2
    image = Image.new("RGB",(1880*factor,1280*factor),"#f4f6f9")
    draw = ImageDraw.Draw(image)
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="1880" height="1280" viewBox="0 0 1880 1280">',
             '<rect width="100%" height="100%" fill="#f4f6f9"/>']
    def text(x,y,s,size=23,bold=False,color="#192b3e"):
        draw.text((x*factor,y*factor),s,font=_font(size,bold),fill=color)
        parts.append(f'<text x="{x}" y="{y+size}" font-family="Segoe UI,sans-serif" font-size="{size}" '
                     f'font-weight="{700 if bold else 400}" fill="{color}">{html.escape(s)}</text>')
    text(40,24,f"Đối chứng đã lưu {reports['leader']['n']} bộ → Xen kẽ mảnh lớn {reports['large50']['n']} bộ",34,True)
    text(40,81,f"{name} • cùng 20 giây, 2 luồng, seed 1 • vải gốc 6000 × 1500 mm",23,color="#52677b")
    text(40,116,f"Vải thừa giảm {saved/1e6:.3f} m² ({reduction:.2f}% so với leader) • cả hai qua checker",23,color="#52677b")
    for top,config,label in [(215,"leader","Code leader — kết quả Codex chạy lại trước đây"),(730,"large50","Xen kẽ mảnh lớn trước, mảnh nhỏ đặt sau")]:
        r = reports[config]
        text(40,top-45,f"{label}: {r['n']} bộ | sử dụng vải {100*r['utilization']:.2f}%",26,True)
        draw_board(draw,inp,layouts[config],top,BOARD_WIDTH/inp["L"],factor)
        svg_board(parts,inp,layouts[config],top,BOARD_WIDTH/inp["L"])
    text(40,1199,"Mỗi màu là một bộ hoàn chỉnh; vùng trắng là vải thừa. Kích thước mảnh và tấm vải giữ nguyên.",20,color="#52677b")
    text(40,1234,"Đối chứng không phải bố cục leader cung cấp. Case riêng lẻ này không chứng minh thắng trên toàn tập.",20,color="#52677b")
    image.resize((1880,1280),Image.Resampling.LANCZOS).save(dest/f"{prefix}.png")
    (dest/f"{prefix}.svg").write_text("\n".join(parts+["</svg>"]),encoding="utf-8")
    result = {"file":name,"leader":reports["leader"],"large_first":reports["large50"],
              "WA_saved_mm2":saved,"WA_reduction_pct":reduction,"source":str(run),
              "time_budget_s":20,"threads":2,"seed":1,"illustrative_case_only":True}
    result["leader_source"] = "Saved assistant rerun of leader code; not supplied leader placements"
    result["frozen_reference"] = str(reference)
    (dest/f"{prefix}_validation.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
    print(json.dumps(result,indent=2))


if __name__ == "__main__":
    main()
