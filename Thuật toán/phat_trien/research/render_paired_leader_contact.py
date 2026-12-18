"""Render the largest genuine holdout WA gain from saved, paired JSON layouts."""
import csv
import html
import json
from pathlib import Path
import sys

from PIL import Image, ImageDraw

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tools"))
from checker import check
from render_largefirst import draw_board,svg_board,_font,BOARD_WIDTH

TABLE=Path(r"D:\Hackathon\leader_contact_20261214")
RUN=TABLE/"runs_paired"
OUT=ROOT/"research/visuals"
SIZE=(1880,1280)


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def main():
    leaders=list(csv.DictReader((RUN/"holdout/leader/results.csv").open(encoding="utf-8")))
    candidates=list(csv.DictReader((RUN/"holdout/contact/results.csv").open(encoding="utf-8")))
    L={r["file"]:r for r in leaders};C={r["file"]:r for r in candidates}
    if len(L)!=400 or len(C)!=400 or set(L)!=set(C):raise ValueError("Need complete, exactly paired holdout CSVs")
    gains=sorted(((float(L[n]["WA"])-float(C[n]["WA"]),n) for n in L),reverse=True)
    gain,name=next(((g,n) for g,n in gains if g>=0.01), (None,None))
    if not name:raise ValueError("No checker-recorded positive-WA holdout example")
    inp_path=TABLE/"data"/name
    leader_path=RUN/"holdout/leader/out"/name
    contact_path=RUN/"holdout/contact/out"/name
    inp,leader,contact=load(inp_path),load(leader_path),load(contact_path)
    assert [inp["L"],inp["W"]]==[L[name]["L"] if "L" in L[name] else inp["L"],inp["W"]]
    a,b=check(inp,leader),check(inp,contact)
    assert a["valid"] and b["valid"] and a["n"]==int(L[name]["n"]) and b["n"]==int(C[name]["n"])
    actual=a["WA"]-b["WA"]
    assert abs(actual-gain)<0.01
    meta=json.loads((RUN/"protocol.json").read_text())
    dest=OUT/f"paired_leader_contact_{Path(name).stem}"
    dest.parent.mkdir(parents=True,exist_ok=True)
    factor=2
    image=Image.new("RGB",(SIZE[0]*factor,SIZE[1]*factor),"#f4f6f9")
    draw=ImageDraw.Draw(image)
    parts=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{SIZE[0]}" height="{SIZE[1]}" viewBox="0 0 {SIZE[0]} {SIZE[1]}">',
           '<rect width="100%" height="100%" fill="#f4f6f9"/>']
    def text(x,y,value,size=23,bold=False,color="#192b3e"):
        draw.text((x*factor,y*factor),value,font=_font(size,bold),fill=color)
        parts.append(f'<text x="{x}" y="{y+size}" font-family="Segoe UI,sans-serif" font-size="{size}" '
                     f'font-weight="{700 if bold else 400}" fill="{color}">{html.escape(value)}</text>')
    ratio=actual/a["WA"]*100 if a["WA"] else 0
    text(40,24,f"Leader {a['n']} bộ → NFP contact {b['n']} bộ",36,True)
    text(40,81,f"{name} • holdout • cùng 20 giây, 1 luồng, seed 1",24,False,"#52677b")
    text(40,116,f"WA giảm {actual/1e6:.3f} m² ({ratio:.2f}%) • cả hai bố cục qua checker",24,False,"#52677b")
    for top,layout,label,count,util in [(215,leader,"Bản gốc leader (binary đã đóng băng)",a["n"],a["utilization"]),
                                         (730,contact,"NFP contact",b["n"],b["utilization"])]:
        caption=f"{label}: {count} bộ hoàn chỉnh • dùng vải {100*util:.2f}%"
        text(40,top-45,caption,25,True)
        draw_board(draw,inp,layout,top,BOARD_WIDTH/float(inp["L"]),factor)
        svg_board(parts,inp,layout,top,BOARD_WIDTH/float(inp["L"]))
    text(40,1199,"Cùng JSON L/W, vertices và quantity; mỗi màu là một set hoàn chỉnh; vùng trắng là WA.",20,False,"#52677b")
    text(40,1234,"Ví dụ thắng trên holdout; NFP contact cũng được so tổng thể trên đủ 400 holdout.",20,False,"#52677b")
    image.resize(SIZE,Image.Resampling.LANCZOS).save(dest.with_suffix(".png"))
    parts.append("</svg>")
    dest.with_suffix(".svg").write_text("\n".join(parts),encoding="utf-8")
    summary={"file":name,"split":"holdout","leader":a,"contact":b,"WA_saved_mm2":actual,
       "WA_saved_pct":ratio,"time_budget_s":20,"threads_per_solver":1,"seed":1,
       "leader_binary_sha256":meta["programs"]["leader"]["sha256"],
       "contact_binary_sha256":meta["programs"]["contact"]["sha256"],
       "leader_source":"Frozen original leader binary; paired run, not a leader-supplied layout file",
       "input_hash":meta["input_sha256"][name]}
    dest.with_name(dest.name+"_validation.json").write_text(json.dumps(summary,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"file":name,"leader_sets":a["n"],"contact_sets":b["n"],
        "WA_saved_mm2":actual,"png":str(dest.with_suffix('.png'))},indent=2))


if __name__=="__main__":main()
