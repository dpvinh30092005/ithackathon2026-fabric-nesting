"""Figures for the research proposal (docs/proposal/S1.md), in Vietnamese and English, drawn from the project's data.

Usage:
    python tools/proposal/make_figures.py [--run RUN_DIR] [--run-p1 RUN_DIR] [--out docs/proposal/img]
                                          [--lang vi|en|all] [--only 1,4,9] [--nest build/nest.exe]
                                          [--data data/raw/train]

Every number and every shape comes from files in the repo: bench runs (`runs/<ts>_<label>/results.csv`,
`meta.json`, `out/*.json`, `out/*.log`), training inputs (`data/raw/train`), the solver's own collision
shapes (`nest.exe <input> --dump-shapes <file>`), `research/headroom_features.csv` and `git log`.
Example files are picked by rule (printed, and written to figures.md), never by name, so the script
can be pointed at a new run. Writes `<out>/<lang>/figNN_<name>.png` (300 dpi) for each language,
`<out>/fig06_min_gap.csv` (shared cache of the exact minimum gaps) and `<out>/../figures.md` (captions in
both languages, sources, numbers, rules). All visible figure text comes from the STR table; an English
figure that still contains a Vietnamese letter stops the script.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import math
import os
import re
import statistics as st
import subprocess
import sys
import tempfile
import unicodedata
import warnings
from pathlib import Path

import numpy as np

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import matplotlib.text as mtext  # noqa: E402
from matplotlib import patches as mpatches  # noqa: E402
from matplotlib.collections import PolyCollection  # noqa: E402
from matplotlib.ticker import FuncFormatter, MaxNLocator  # noqa: E402

import shapely  # noqa: E402
import shapely.ops  # noqa: E402
from shapely import STRtree  # noqa: E402
from shapely.geometry import Polygon  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from checker import fit_rigid  # noqa: E402

DEFAULT_RUN = ROOT / "runs" / "20261208-221345_full1000"
DEFAULT_RUN_P1 = ROOT / "runs" / "20261209-021502_full1000_p1"

# ---- style (dataviz skill reference palette, light mode) ------------------------------------------
SERIES = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
INK, INK2 = "#191919", "#666666"
GRID, AXIS = "#e7e7e7", "#c2c2c2"
PLANE = "#f9f9f9"
WIDTH_IN = 16 / 2.54          # A4 portrait text width
DPI = 300

plt.rcParams.update({
    "font.family": ["Arial", "Segoe UI"],
    "font.size": 8,
    "axes.titlesize": 9,
    "axes.labelsize": 8,
    "xtick.labelsize": 7.5,
    "ytick.labelsize": 7.5,
    "legend.fontsize": 7.5,
    "axes.edgecolor": AXIS,
    "axes.labelcolor": INK2,
    "xtick.color": INK2,
    "ytick.color": INK2,
    "text.color": INK,
    "axes.titlecolor": INK,
    "axes.linewidth": 0.6,
    "xtick.major.width": 0.6,
    "ytick.major.width": 0.6,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "savefig.facecolor": "white",
    "axes.unicode_minus": False,
})
# A missing glyph (a Vietnamese letter drawn as a box) must stop the script, not pass silently.
warnings.filterwarnings("error", message=r".*[Gg]lyph.*missing.*")

# ---- language ---------------------------------------------------------------------------------------
LANGS = ("vi", "en")
LANG = "vi"   # language of the figure being drawn; set by main() before each pass
MONTH_EN = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def num(x: float, nd: int = 2, lg: str | None = None) -> str:
    """Number for readers. vi: decimal comma; en: decimal point. No thousands separator in either language."""
    s = f"{x:.{nd}f}".replace("-", "−")
    return s.replace(".", ",") if (lg or LANG) == "vi" else s


def pct(x: float, nd: int = 1, lg: str | None = None) -> str:
    """Fraction as percent. vi: '79,3 %' (space before %, Vietnamese typography); en: '79.3%'."""
    lg = lg or LANG
    return num(100 * x, nd, lg) + (" %" if lg == "vi" else "%")


def vn(x: float, nd: int = 2) -> str:
    """Vietnamese number for figures.md (sources, numbers and rules stay in Vietnamese)."""
    return num(x, nd, "vi")


def pv(x: float, nd: int = 1) -> str:
    return pct(x, nd, "vi")


def day_label(d, lg=None) -> str:
    return f"{d.day}/{d.month}" if (lg or LANG) == "vi" else f"{d.day} {MONTH_EN[d.month - 1]}"


class _Fmt:
    """Number formatters of one language, handed to the callable entries of STR."""

    def __init__(self, lg):
        self.lg = lg

    def n(self, x, nd=2):
        return num(x, nd, self.lg)

    def p(self, x, nd=1):
        return pct(x, nd, self.lg)

    def d(self, x):
        return day_label(x, self.lg)


# Every visible figure string and every caption. Plain entries use str.format; entries with numbers are
# callables (F, **kw) so the number format follows the language. Identifiers (ub_gap, --time, file names)
# stay as they are in both languages.
STR = {
    "vi": {
        "sets": "{n} bộ",
        "layout": lambda F, pre, f, n, u, r, ut: (f"{pre}{f}: n = {n} bộ, ub_gap = {u}, n/ub_gap = {F.n(r, 3)}, "
                                                  f"tận dụng vải {F.p(ut)}"),
        # fig01
        "f01.a": lambda F, f, nt, ps, a: f"(a) Một bộ của {f}: {nt} loại mảnh, {ps} mảnh, diện tích {F.n(a, 3)} m²",
        "f01.hull": "bao lồi (mảnh lõm: {c}/{nt} loại)",
        "f01.b": "(b) Đề cho xoay tự do, không lật;\nmỗi biến thể dùng tập góc hữu hạn:\ncác góc của {pid} trong lời giải",
        "f01.c": lambda F, n, m, ut: (f"(c) Tấm vải 6000 × 1500 mm (đúng tỉ lệ): n = {n} bộ = {m} mảnh, "
                                      f"tận dụng vải {F.p(ut)}; mỗi màu là một bộ"),
        "f01.cap": lambda F, f, pid, var, pol, desc, n: (
            f"Bài toán trên một file huấn luyện thật ({f}). (a) Các loại mảnh của một bộ, vẽ đúng tỉ lệ; nét đứt là bao lồi, "
            "cho thấy mảnh lõm. (b) Đề cho xoay góc bất kỳ nhưng không lật; bộ giải dùng cho mỗi biến thể một tập góc hữu hạn "
            f"(in4, in2, hull4, mbr4, thêm góc dự phòng khi mảnh không vừa tấm). Hình vẽ mảnh {pid} ở đúng các góc (so với "
            f"hướng đầu vào) mà lời giải dùng; lời giải này đến từ biến thể {var} ({pol}: {desc}). (c) Tấm vải "
            f"6000 × 1500 mm với {n} bộ hoàn chỉnh do bộ giải xếp."),
        "pol.In4": "hướng đầu vào + k·90°",
        "pol.In2": "hướng đầu vào + {{0°, 180°}}",
        "pol.Hull4": "cạnh dài nhất của bao lồi nằm ngang + k·90°",
        "pol.Mbr4": "cạnh dài của hình chữ nhật bao nhỏ nhất nằm ngang + k·90°",
        "pol.unknown": "không rõ",
        # fig02
        "f02.a": "(a) Mảnh {pid} ({f}), đúng tỉ lệ",
        "f02.b": "(b) Góc lồi nhọn nhất",
        "f02.c": "(c) Rút gọn chỉ thêm diện tích",
        "f02.orig": "mảnh gốc",
        "f02.exact": "offset chính xác 0,5 mm (cung tròn)",
        "f02.col": lambda F, d: f"hình va chạm của bộ giải (miter {F.n(d, 3)} mm + rút gọn)",
        "f02.note": lambda F, m: (f"Không phóng đại khoảng phình: (b), (c) chỉ phóng to một ô nhỏ của chính mảnh (a), giữ tỉ lệ "
                                  f"x:y; (b) phóng to khoảng {F.n(m, 0)} lần so với (a)."),
        "f02.cap": lambda F, d: (
            "Bảo đảm khe cắt trên một mảnh thật: hình va chạm mà bộ giải dùng (cam) luôn bao ngoài offset chính xác 0,5 mm "
            "(xanh, nét đứt). (b) Ở góc lồi, đường gấp khúc miter nằm ngoài cung tròn; (c) phép rút gọn chỉ thêm diện tích. "
            f"Khoảng cách nhỏ nhất từ mảnh gốc tới hình va chạm là {F.n(d, 4)} mm ≥ 0,5 mm."),
        # fig03
        "f03.in": "tấm L × W, các loại mảnh (đa giác / hình tròn), số lượng mỗi bộ",
        "f03.pre": "Tiền xử lý (mỗi loại mảnh, một lần)",
        "f03.pre.body": lambda F, d, s: (
            f"• phình {F.n(d, 3)} mm có bảo đảm: góc miter ngoại tiếp, bao ngoài offset chính xác 0,5 mm\n"
            f"• rút gọn chỉ-thêm-diện-tích (≤ {F.n(100 * s, 2)} % diện tích): hình va chạm ít đỉnh\n"
            "• cận trên ub_gap từ diện tích offset 0,5 mm; dừng sớm khi n = ub_gap"),
        "f03.p1": "Giai đoạn 1: xếp dựng",
        "f03.p1.body": lambda F, v, cap: (
            f"• {v} biến thể NFP bottom-left-fill (góc xoay × thứ tự × tiêu chí) chạy song song\n"
            f"• mỗi biến thể tìm N lớn nhất vừa tấm; giữ lời giải tốt nhất → n₀ (tối đa {F.n(cap, 0)} s)"),
        "f03.p2": "Giai đoạn 2: cải thiện",
        "f03.p2.body": lambda F, r: (
            "• thêm 1 bộ (N = n + 1) vào cuối dải, dải dài hơn 6000 mm\n"
            "• co dải dần về 6000 mm, gỡ chồng lấn bằng tìm kiếm cục bộ\n"
            "  có hướng dẫn (GLS), nhiều luồng chia sẻ lời giải tốt nhất\n"
            f"• thành công → N + 1; dừng khi N = ub_gap hoặc hết giờ (--time − {F.n(r, 1)} s)"),
        "f03.out": "trên đĩa luôn là lời giải hợp lệ tốt nhất (ghi đè nguyên tử mỗi khi n tăng)",
        "f03.val": "Validator chặt",
        "f03.val.body": lambda F, g: (
            f"kiểm tra lại trên hình gốc,\ntừ đỉnh đầu ra (số thực):\n• khe ≥ {F.n(g, 4)} mm\n  (đề: ≥ 1 mm)\n"
            "• nằm trong tấm\n• đủ bộ, khớp phép\n  xoay + dời\n\nvi phạm → bỏ bộ vi phạm\n(giai đoạn 1) / giữ lời\n"
            "giải cũ (giai đoạn 2)"),
        "f03.n0sets": "n₀ bộ",
        "f03.newN": "mỗi N mới",
        "f03.only": "chỉ ghi khi hợp lệ",
        "f03.cap": lambda F, v, g: (
            f"Kiến trúc bộ giải: tiền xử lý hình học có bảo đảm khe cắt, giai đoạn 1 xếp dựng bằng {v} biến thể NFP-BLF "
            "song song, giai đoạn 2 thêm từng bộ bằng co dải và GLS đa luồng. Mọi lời giải đều qua validator chặt "
            f"(khe ≥ {F.n(g, 4)} mm trên hình gốc) trước khi được ghi ra."),
        # fig04
        "f04.a": lambda F, f, n, ut, u: f"(a) {f}, chỉ giai đoạn 1: n = {n} bộ, tận dụng vải {F.p(ut)} (ub_gap = {u})",
        "f04.b": lambda F, f, n, dn, ut: f"(b) {f}, giai đoạn 1 + 2: n = {n} bộ (+{dn}), tận dụng vải {F.p(ut)}",
        "f04.cap": ("Cùng một file ({f}): lời giải chỉ có giai đoạn 1 ({q} bộ) và lời giải đầy đủ ({n} bộ). Giai đoạn 2 nén "
                    "các mảnh sát nhau hơn để có chỗ cho thêm bộ, vẫn giữ khe cắt ≥ 1 mm."),
        # fig05
        "f05.p1": lambda F, m: f"chỉ giai đoạn 1 (trung vị {F.n(m, 3)})",
        "f05.full": lambda F, m: f"giai đoạn 1 + 2 (trung vị {F.n(m, 3)})",
        "f05.x": "n / ub_gap (số bộ / cận trên có tính khe cắt)",
        "files": "số file",
        "f05.a": "(a) Phân bố n/ub_gap trên {N} file",
        "f05.bx": "số bộ giai đoạn 2 thêm được",
        "f05.b": "(b) Số bộ thêm nhờ giai đoạn 2",
        "f05.cap": lambda F, N, mb, ma, k, neg: (
            f"Kết quả trên {N} file huấn luyện. (a) Giai đoạn 2 dịch cả phân bố n/ub_gap sang phải (trung bình "
            f"{F.n(mb, 3)} → {F.n(ma, 3)}). (b) Giai đoạn 2 thêm ít nhất một bộ ở {k} file"
            + (" và không làm mất bộ nào." if neg == 0 else f"; {neg} file bị mất bộ.")),
        # fig06
        "f06.limit": "  giới hạn của đề: 1 mm",
        "f06.min": lambda F, g, f: f"nhỏ nhất: {F.n(g, 4)} mm\n({f})",
        "f06.x": "khoảng cách nhỏ nhất giữa hai mảnh trong một lời giải (mm, tính lại trên đỉnh đầu ra)",
        "f06.t": "Khe cắt nhỏ nhất của {N} lời giải trên {N} file huấn luyện",
        "f06.over": lambda F, k, hi: f"; {k} file > {F.n(hi, 3)} mm gộp vào cột cuối",
        "f06.cap": lambda F, N, g, below: (
            f"Kiểm chứng tính hợp lệ: với từng lời giải trong {N} file, khoảng cách nhỏ nhất giữa hai mảnh bất kỳ, tính lại "
            f"độc lập từ toạ độ đầu ra. Giá trị nhỏ nhất là {F.n(g, 4)} mm; "
            + ("không file nào dưới 1 mm." if below == 0 else f"{below} file dưới 1 mm.")),
        # fig07
        "f07.floor": "phần dư do số bộ phải nguyên (không cách xếp nào dùng được)",
        "f07.gap": "khe cắt 1 mm (diện tích offset 0,5 mm quanh mảnh)",
        "f07.head": "khoảng trống xếp còn lại (so với cận xếp kín 100 %)",
        "f07.item": lambda F, name, v: f"{name}: {F.n(v, 1)}·10⁶ mm²",
        "f07.t": lambda F, t, N: f"Tổng diện tích vải thừa WA = {F.n(t, 1)}·10⁶ mm² trên {N} file huấn luyện",
        "f07.cap": lambda F, a, b, c: (
            f"Phần vải thừa đi đâu: {F.p(a)} là phần dư không thể dùng do số bộ phải nguyên, {F.p(b)} là diện tích bắt buộc "
            f"của khe cắt 1 mm, còn {F.p(c)} là khoảng trống xếp — phần duy nhất thuật toán còn có thể giảm."),
        # fig08
        "f08.pt": lambda F, b, v, s: f"--time {b}: {F.n(v, 4)}\n({s} bộ)",
        "f08.base": lambda F, v, s: f"sau giai đoạn 1: {F.n(v, 4)} ({s} bộ)",
        "f08.miss": lambda F, m, t: f"--time {m}: lần chạy này chỉ dài {F.n(t, 1)} s ",
        "f08.x": "thời gian từ lúc bắt đầu (s)",
        "f08.y": "n/ub_gap trung bình",
        "f08.t": "n/ub_gap trung bình theo thời gian trên {N} file huấn luyện (đọc từ nhật ký bộ giải)",
        "f08.cap": lambda F, r, missing: (
            "n/ub_gap trung bình theo thời gian chạy, đọc từ nhật ký của bộ giải: một lần chạy với giới hạn T giây dừng giai "
            f"đoạn 2 ở T − {F.n(r, 1)} s, nên giá trị tại vạch đứt chính là kết quả của --time T trên cùng quỹ đạo tìm kiếm. "
            "Phần lớn số bộ thêm được đến trong 20 giây đầu."
            + (f" Mốc {', '.join(str(m) for m in missing)} s không có trong lần chạy này." if missing else "")),
        # fig09
        "f09.low": "(a) Thấp nhất — ",
        "f09.med": "(b) Trung vị — ",
        "f09.high": "(c) Cao nhất — ",
        "f09.cap": ("Ba sơ đồ thật của bộ giải, từ file có n/ub_gap thấp nhất, trung vị và cao nhất trong lần chạy {N} file. "
                    "Mỗi màu là một bộ; mọi sơ đồ đều hợp lệ theo checker."),
        # fig10
        "ph.research": "Nghiên cứu cải tiến",
        "ph.bench": "Benchmark, giao diện thử",
        "ph.docs": "Thuyết minh, tài liệu",
        "ph.p2": "Giai đoạn 2: GLS",
        "ph.p1": "Giai đoạn 1: danh mục BLF",
        "ph.geom": "Hình học, offset, validator",
        "ph.data": "Phân tích dữ liệu, checker",
        "ms.register": "Đăng ký, nộp thuyết minh",
        "ms.qual": "Chấm vòng loại",
        "ms.list": "Công bố danh sách",
        "ms.public": "Công khai repo (trước 26/12)",
        "ms.final": "Chung kết: 9h 26/12 – 11h 27/12",
        "f10.last": lambda F, d: f"commit cuối: {F.d(d)}",
        "f10.x": "ngày (tháng 12/2026)",
        "f10.done": "đã làm (từ git log; chấm tròn = ngày có commit, to hơn = nhiều commit)",
        "f10.ms": "mốc theo thể lệ",
        "f10.cap": lambda F, a, b: (f"Tiến độ: các nhóm công việc đã làm từ {a.day}/12 đến {b.day}/12/2026 (theo ngày commit "
                                    "trong git) và các mốc sắp tới theo thể lệ cuộc thi."),
    },
    "en": {
        "sets": "{n} sets",
        "layout": lambda F, pre, f, n, u, r, ut: (f"{pre}{f}: n = {n} sets, ub_gap = {u}, n/ub_gap = {F.n(r, 3)}, "
                                                  f"fabric utilisation {F.p(ut)}"),
        # fig01
        "f01.a": lambda F, f, nt, ps, a: f"(a) One set of {f}: {nt} piece types, {ps} pieces, area {F.n(a, 3)} m²",
        "f01.hull": "convex hull (concave pieces: {c} of {nt} types)",
        "f01.b": "(b) Free rotation, no flipping;\neach variant uses a finite angle set:\nangles of {pid} in the solution",
        "f01.c": lambda F, n, m, ut: (f"(c) Sheet 6000 × 1500 mm, to scale: n = {n} sets = {m} pieces, "
                                      f"fabric utilisation {F.p(ut)}; one colour per set"),
        "f01.cap": lambda F, f, pid, var, pol, desc, n: (
            f"The problem on a real training file ({f}). (a) The piece types of one set, drawn to scale; dashed lines are "
            "convex hulls, which show the concave pieces. (b) Pieces may be rotated by any angle but not flipped; for each "
            "variant the solver uses a finite angle set (in4, in2, hull4, mbr4, plus fallback angles when a piece does not "
            f"fit the sheet). Piece {pid} is drawn at exactly the angles (relative to its input orientation) used in the "
            f"solution, which comes from variant {var} ({pol}: {desc}). (c) The 6000 × 1500 mm fabric sheet with {n} "
            "complete sets placed by the solver."),
        "pol.In4": "input orientation + k·90°",
        "pol.In2": "input orientation + {{0°, 180°}}",
        "pol.Hull4": "longest convex-hull edge horizontal + k·90°",
        "pol.Mbr4": "long side of the minimum-area bounding rectangle horizontal + k·90°",
        "pol.unknown": "unknown",
        # fig02
        "f02.a": "(a) Piece {pid} ({f}), to scale",
        "f02.b": "(b) Sharpest convex corner",
        "f02.c": "(c) Simplifying only adds area",
        "f02.orig": "original piece",
        "f02.exact": "exact 0.5 mm offset (arcs)",
        "f02.col": lambda F, d: f"solver collision shape ({F.n(d, 3)} mm miter + add-only simplification)",
        "f02.note": lambda F, m: (f"The offset is not exaggerated: (b) and (c) zoom into small windows of piece (a) at equal x:y "
                                  f"scale; (b) is magnified about {F.n(m, 0)}×."),
        "f02.cap": lambda F, d: (
            "Cutting-gap guarantee on a real piece: the collision shape used by the solver (orange) always contains the exact "
            "0.5 mm offset (blue, dashed). (b) At a convex corner the miter polyline lies outside the circular arc; (c) the "
            "simplification only adds area. The minimum distance from the original piece to the collision shape is "
            f"{F.n(d, 4)} mm ≥ 0.5 mm."),
        # fig03
        "f03.in": "sheet L × W, piece types (polygons / circles), quantity per set",
        "f03.pre": "Preprocessing (once per piece type)",
        "f03.pre.body": lambda F, d, s: (
            f"• guaranteed {F.n(d, 3)} mm inflation: miter corners lie outside the exact 0.5 mm offset\n"
            f"• add-only simplification (≤ {F.n(100 * s, 2)}% of the area): collision shapes with few vertices\n"
            "• upper bound ub_gap from the 0.5 mm offset area; stop early when n = ub_gap"),
        "f03.p1": "Phase 1: construction",
        "f03.p1.body": lambda F, v, cap: (
            f"• {v} NFP bottom-left-fill variants (rotation × order × criterion) run in parallel\n"
            f"• each variant finds the largest N that fits; keep the best → n₀ (at most {F.n(cap, 0)} s)"),
        "f03.p2": "Phase 2: improvement",
        "f03.p2.body": lambda F, r: (
            "• add 1 set (N = n + 1) at the strip end; the strip grows beyond 6000 mm\n"
            "• shrink the strip back to 6000 mm, removing overlaps with guided\n"
            "  local search (GLS); threads share the best solution\n"
            f"• success → N + 1; stop at N = ub_gap or at the time limit (--time − {F.n(r, 1)} s)"),
        "f03.out": "the file on disk is always the best valid solution (atomic overwrite whenever n grows)",
        "f03.val": "Strict validator",
        "f03.val.body": lambda F, g: (
            f"re-checks the original shapes\nfrom output vertices (floats):\n• gap ≥ {F.n(g, 4)} mm\n  (rule: ≥ 1 mm)\n"
            "• inside the sheet\n• complete sets, exact\n  rotation + translation\n\nviolation → drop those sets\n"
            "(Phase 1) / keep the previous\nsolution (Phase 2)"),
        "f03.n0sets": "n₀ sets",
        "f03.newN": "new N",
        "f03.only": "written only if valid",
        "f03.cap": lambda F, v, g: (
            "Solver architecture: geometric preprocessing with a guaranteed cutting gap, Phase 1 construction with "
            f"{v} parallel NFP-BLF variants, and Phase 2 adding one set at a time by strip shrinking and multi-threaded GLS. "
            f"Every solution passes the strict validator (gap ≥ {F.n(g, 4)} mm on the original shapes) before it is written."),
        # fig04
        "f04.a": lambda F, f, n, ut, u: f"(a) {f}, Phase 1 only: n = {n} sets, fabric utilisation {F.p(ut)} (ub_gap = {u})",
        "f04.b": lambda F, f, n, dn, ut: f"(b) {f}, Phases 1 + 2: n = {n} sets (+{dn}), fabric utilisation {F.p(ut)}",
        "f04.cap": ("The same file ({f}): the Phase-1-only solution ({q} sets) and the full solution ({n} sets). Phase 2 packs "
                    "the pieces more tightly to make room for another set, still keeping the cutting gap ≥ 1 mm."),
        # fig05
        "f05.p1": lambda F, m: f"Phase 1 only (median {F.n(m, 3)})",
        "f05.full": lambda F, m: f"Phases 1 + 2 (median {F.n(m, 3)})",
        "f05.x": "n / ub_gap (sets / upper bound with cutting gap)",
        "files": "files",
        "f05.a": "(a) Distribution of n/ub_gap over {N} files",
        "f05.bx": "sets added by Phase 2",
        "f05.b": "(b) Sets added by Phase 2",
        "f05.cap": lambda F, N, mb, ma, k, neg: (
            f"Results on {N} training files. (a) Phase 2 shifts the whole n/ub_gap distribution to the right (mean "
            f"{F.n(mb, 3)} → {F.n(ma, 3)}). (b) Phase 2 adds at least one set in {k} files"
            + (" and never loses a set." if neg == 0 else f"; {neg} files lose a set.")),
        # fig06
        "f06.limit": "  required minimum: 1 mm",
        "f06.min": lambda F, g, f: f"minimum: {F.n(g, 4)} mm\n({f})",
        "f06.x": "minimum distance between two pieces in a solution (mm, recomputed from the output vertices)",
        "f06.t": "Minimum cutting gap in the solutions for {N} training files",
        "f06.over": lambda F, k, hi: f"; {k} files > {F.n(hi, 3)} mm counted in the last bin",
        "f06.cap": lambda F, N, g, below: (
            f"Validity check: for each solution of the {N} files, the minimum distance between any two pieces, recomputed "
            f"independently from the output coordinates. The smallest value is {F.n(g, 4)} mm; "
            + ("no file is below 1 mm." if below == 0 else f"{below} files are below 1 mm.")),
        # fig07
        "f07.floor": "remainder because the number of sets is whole (no layout can use it)",
        "f07.gap": "1 mm cutting gap (area of the 0.5 mm offset around the pieces)",
        "f07.head": "remaining packing gaps (compared with a 100% dense packing bound)",
        "f07.item": lambda F, name, v: f"{name}: {F.n(v, 1)}·10⁶ mm²",
        "f07.t": lambda F, t, N: f"Total wasted fabric WA = {F.n(t, 1)}·10⁶ mm² over {N} training files",
        "f07.cap": lambda F, a, b, c: (
            f"Where the wasted fabric goes: {F.p(a)} is the remainder that no layout can use because the number of sets is "
            f"whole, {F.p(b)} is the area the 1 mm cutting gap requires, and {F.p(c)} is packing gaps — the only part an "
            "algorithm can still reduce."),
        # fig08
        "f08.pt": lambda F, b, v, s: f"--time {b}: {F.n(v, 4)}\n({s} sets)",
        "f08.base": lambda F, v, s: f"after Phase 1: {F.n(v, 4)} ({s} sets)",
        "f08.miss": lambda F, m, t: f"--time {m}: this run lasts only {F.n(t, 1)} s ",
        "f08.x": "time since start (s)",
        "f08.y": "mean n/ub_gap",
        "f08.t": "Mean n/ub_gap over time on {N} training files (from the solver logs)",
        "f08.cap": lambda F, r, missing: (
            "Mean n/ub_gap over run time, read from the solver logs: a run with a limit of T seconds stops Phase 2 at "
            f"T − {F.n(r, 1)} s, so the value at a dashed line is the result of --time T on the same search trajectory. "
            "Most of the added sets arrive within the first 20 seconds."
            + (f" The {', '.join(str(m) for m in missing)} s budget is not covered by this run." if missing else "")),
        # fig09
        "f09.low": "(a) Lowest — ",
        "f09.med": "(b) Median — ",
        "f09.high": "(c) Highest — ",
        "f09.cap": ("Three real layouts produced by the solver, from the files with the lowest, median and highest n/ub_gap "
                    "in the {N}-file run. Each colour is one set; every layout passes the checker."),
        # fig10
        "ph.research": "Improvement study",
        "ph.bench": "Benchmark, test UI",
        "ph.docs": "Proposal, documentation",
        "ph.p2": "Phase 2: GLS",
        "ph.p1": "Phase 1: BLF portfolio",
        "ph.geom": "Geometry, offset, validator",
        "ph.data": "Data analysis, checker",
        "ms.register": "Registration, proposal due",
        "ms.qual": "Qualifying round judged",
        "ms.list": "Finalists announced",
        "ms.public": "Repository public (before 26 Dec)",
        "ms.final": "Final: 09:00 26 Dec – 11:00 27 Dec",
        "f10.last": lambda F, d: f"last commit: {F.d(d)}",
        "f10.x": "date (December 2026)",
        "f10.done": "done (from git log; dot = day with commits, larger = more commits)",
        "f10.ms": "contest milestones",
        "f10.cap": lambda F, a, b: (f"Timeline: work packages done from {a.day} to {b.day} December 2026 (by commit date in "
                                    "git) and the upcoming contest milestones."),
    },
}
assert set(STR["vi"]) == set(STR["en"]), sorted(set(STR["vi"]) ^ set(STR["en"]))


def tr(key: str, lg: str | None = None, **kw) -> str:
    lg = lg or LANG
    v = STR[lg][key]
    return v(_Fmt(lg), **kw) if callable(v) else v.format(**kw)


def both(key: str, **kw) -> dict:
    """The same entry in every language (captions go to figures.md in both languages)."""
    return {lg: tr(key, lg, **kw) for lg in LANGS}


def non_english_text(fig) -> list:
    """Texts of a drawn figure that contain a non-ASCII letter or combining mark (any Vietnamese diacritic, đ, ơ, ư...).
    Symbols such as × ° · − ≥ → ² ⁶ ₀ are allowed."""
    fig.canvas.draw()   # fills tick labels
    bad = []
    for t in fig.findobj(mtext.Text):
        s = t.get_text()
        if any(ord(c) > 127 and unicodedata.category(c)[0] in "LM" for c in s):
            bad.append(s)
    return bad


def comma_axis(ax, which="y", nd=None):
    lg = LANG

    def f(v, _):
        d = nd if nd is not None else (0 if abs(v - round(v)) < 1e-9 else 2)
        return num(v, d, lg)
    (ax.yaxis if which == "y" else ax.xaxis).set_major_formatter(FuncFormatter(f))


def style_axes(ax, grid_axis="y"):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    if grid_axis:
        ax.grid(axis=grid_axis, color=GRID, linewidth=0.6)
        ax.set_axisbelow(True)


def rel(p: Path) -> str:
    try:
        return Path(p).resolve().relative_to(ROOT).as_posix()
    except ValueError:
        return str(p)


def save(fig, out: Path, name: str) -> Path:
    if LANG == "en":
        bad = non_english_text(fig)
        if bad:
            raise SystemExit(f"{name} (en): Vietnamese text left in the English figure: {bad}")
    path = out / f"{name}.png"
    fig.savefig(path, dpi=DPI)
    plt.close(fig)
    print(f"  wrote {rel(path)}")
    return path


# ---- data -------------------------------------------------------------------------------------------
class Run:
    def __init__(self, d: Path):
        self.dir = Path(d)
        self.name = self.dir.name
        if not (self.dir / "results.csv").exists():
            raise SystemExit(f"{self.dir}: no results.csv (bench run still in progress or not a bench run dir)")
        self.meta = json.loads((self.dir / "meta.json").read_text(encoding="utf-8"))
        rows = list(csv.DictReader(open(self.dir / "results.csv", encoding="utf-8")))
        self.rows = {}
        self.invalid = []
        for r in rows:
            if r["valid"] != "True":
                self.invalid.append(r["file"])
                continue
            r["n"] = int(r["n"])
            r["ub_gap"] = int(r["ub_gap"])
            r["ratio"] = r["n"] / r["ub_gap"] if r["ub_gap"] > 0 else float("nan")
            r["util"] = float(r["utilization"])
            r["A_set"] = float(r["A_set"])
            r["WA"] = float(r["WA"])
            self.rows[r["file"]] = r
        self.total_rows = len(rows)
        self.label = self.name.split("_", 1)[1] if "_" in self.name else self.name

    def files(self):
        return sorted(self.rows)

    def out_json(self, f: str) -> Path:
        return self.dir / "out" / f

    def log(self, f: str) -> Path:
        return self.dir / "out" / (f[:-5] + ".log")

    def time_arg(self):
        a = self.meta.get("solver_args", [])
        return float(a[a.index("--time") + 1]) if "--time" in a else None


def load_json(p: Path):
    with open(p, encoding="utf-8") as fh:
        return json.load(fh)


def input_path(data: Path, f: str) -> Path:
    return data / f


def pick_median(run: Run, files=None):
    files = files if files is not None else run.files()
    med = st.median(run.rows[f]["ratio"] for f in run.files())
    medu = st.median(run.rows[f]["util"] for f in run.files())
    return min(files, key=lambda f: (abs(run.rows[f]["ratio"] - med), abs(run.rows[f]["util"] - medu), f)), med, medu


def placements(inp: dict, out: dict):
    """[(set_id, piece_id, 'poly', Nx2 array) | (set_id, piece_id, 'circle', (cx, cy, r))]"""
    radius = {p["id"]: p.get("radius") for p in inp["pieces"]}
    res = []
    for p in out["placements"]:
        if "vertices" in p:
            res.append((p["set_id"], p["piece_id"], "poly", np.asarray(p["vertices"], dtype=float)))
        else:
            c = p["center"]
            res.append((p["set_id"], p["piece_id"], "circle", (float(c[0]), float(c[1]), float(radius[p["piece_id"]]))))
    return res


# ---- drawing helpers --------------------------------------------------------------------------------
def set_color(sid: int) -> str:
    return SERIES[(int(sid) - 1) % len(SERIES)]


def scale_bar(ax, x0, y0, length, label, h=None, fontsize=7, boxed=False):
    h = h if h is not None else length * 0.04
    if boxed:   # white backing so the bar stays readable over the drawing
        ax.add_patch(mpatches.Rectangle((x0 - h, y0 - 2.2 * h), length * 1.9 + 2 * h, 4.4 * h, fc="white", ec="none",
                                        alpha=0.9, zorder=4))
    ax.plot([x0, x0 + length], [y0, y0], color=INK, lw=1.0, solid_capstyle="butt", zorder=5)
    for x in (x0, x0 + length):
        ax.plot([x, x], [y0 - h / 2, y0 + h / 2], color=INK, lw=1.0, zorder=5)
    ax.text(x0 + length + h, y0, label, va="center", ha="left", fontsize=fontsize, color=INK, zorder=5)


def draw_layout(ax, inp: dict, out: dict, bar=1000):
    L, W = float(inp["L"]), float(inp["W"])
    ax.add_patch(mpatches.Rectangle((0, 0), L, W, fill=True, fc="white", ec=INK, lw=0.8, zorder=1))
    verts, cols = [], []
    for sid, _pid, kind, g in placements(inp, out):
        if kind == "poly":
            verts.append(g)
            cols.append(set_color(sid))
        else:
            ax.add_patch(mpatches.Circle(g[:2], g[2], fc=set_color(sid), ec=INK, lw=0.15, zorder=2))
    ax.add_collection(PolyCollection(verts, facecolors=cols, edgecolors=INK, linewidths=0.15, zorder=2))
    ax.set_xlim(-30, L + 30)
    ax.set_ylim(-0.2 * W, W + 30)
    ax.set_aspect("equal")
    ax.axis("off")
    scale_bar(ax, 0, -0.11 * W, bar, f"{bar} mm", h=0.05 * W)


def layout_title(r: dict, prefix="") -> str:
    return tr("layout", pre=prefix, f=r["file"][:-5], n=r["n"], u=r["ub_gap"], r=r["ratio"], ut=r["util"])


# ---- fig01 ------------------------------------------------------------------------------------------
def fig01(ctx):
    run, data = ctx["run"], ctx["data"]
    f, med, medu = pick_median(run)
    ctx["median_file"] = f
    r = run.rows[f]
    print(f"  fig01: median file {f} (run median n/ub_gap {med:.4f}, utilisation {100 * medu:.2f} %)")
    inp = load_json(input_path(data, f))
    out = load_json(run.out_json(f))
    pieces = [p for p in inp["pieces"]]
    n_types = len(pieces)
    per_set = sum(int(p["quantity"]) for p in pieces)
    a_set = r["A_set"]

    # shapes of one set in input orientation, shelf-packed side by side (spacing only, no overlap)
    shapes = []
    for p in pieces:
        if "vertices" in p:
            P = np.asarray(p["vertices"], dtype=float)
            P = P - P.min(axis=0)
            poly = Polygon(P)
            concave = poly.area / poly.convex_hull.area < 0.995
            shapes.append(("poly", P, p, concave))
        else:
            rr = float(p["radius"])
            shapes.append(("circle", rr, p, False))
    def ext(s):
        return (s[1].max(axis=0) if s[0] == "poly" else np.array([2 * s[1], 2 * s[1]]))
    # rows balanced by width (widest first into the shortest row), each row sorted by height
    gap = 60.0
    n_rows = 2 if len(shapes) <= 10 else 3
    rows_k, rows_w = [[] for _ in range(n_rows)], [0.0] * n_rows
    for k in sorted(range(len(shapes)), key=lambda k: -ext(shapes[k])[0]):
        j = int(np.argmin(rows_w))
        rows_k[j].append(k)
        rows_w[j] += ext(shapes[k])[0] + gap
    pos, y = {}, 0.0
    for ks in rows_k:
        ks.sort(key=lambda k: -ext(shapes[k])[1])
        row_h = max(ext(shapes[k])[1] for k in ks)
        x = 0.0
        for k in ks:
            pos[k] = (x, y - row_h)
            x += ext(shapes[k])[0] + gap
        y -= row_h + gap * 1.7
    # angles actually used in the layout, per type (official rigid fit, as the checker does it)
    used = {}
    inP = {p["id"]: np.asarray(p["vertices"], dtype=float) for p in pieces if "vertices" in p}
    for _sid, pid, kind, g in placements(inp, out):
        if kind == "poly":
            _F, th, _e = fit_rigid(inP[pid], g)
            used.setdefault(pid, set()).add(round(math.degrees(th) % 360.0, 1) % 360.0)
    all_angles = sorted({a for s in used.values() for a in s})

    fig = plt.figure(figsize=(WIDTH_IN, 5.0))
    ax1 = fig.add_axes([0.01, 0.43, 0.66, 0.50])
    ax2 = fig.add_axes([0.70, 0.43, 0.29, 0.38])
    ax3 = fig.add_axes([0.01, 0.0, 0.98, 0.37])

    n_conc = 0
    for k, s in enumerate(shapes):
        ox, oy = pos[k]
        p = s[2]
        if s[0] == "poly":
            P = s[1] + [ox, oy]
            ax1.add_patch(mpatches.Polygon(P, closed=True, fc="#cce3fd", ec=INK, lw=0.6))
            if s[3]:
                n_conc += 1
                H = np.asarray(Polygon(P).convex_hull.exterior.coords)
                ax1.plot(H[:, 0], H[:, 1], color=INK2, lw=0.6, ls=(0, (3, 2)))
            w, h = s[1].max(axis=0)
        else:
            rr = s[1]
            ax1.add_patch(mpatches.Circle((ox + rr, oy + rr), rr, fc="#cce3fd", ec=INK, lw=0.6))
            w = h = 2 * rr
        ax1.text(ox + w / 2, oy - 18, f"×{p['quantity']}", ha="center", va="top", fontsize=6.5, color=INK2)
    xs = [pos[k][0] + ext(shapes[k])[0] for k in pos]
    ys_lo = min(pos[k][1] for k in pos)
    ys_hi = max(pos[k][1] + ext(shapes[k])[1] for k in pos)
    ax1.set_xlim(-20, max(xs) + 20)
    ax1.set_ylim(ys_lo - 170, ys_hi + 20)
    ax1.set_aspect("equal")
    ax1.axis("off")
    scale_bar(ax1, 0, ys_lo - 120, 200, "200 mm", h=25)
    ax1.set_title(tr("f01.a", f=f[:-5], nt=n_types, ps=per_set, a=a_set / 1e6), loc="left")
    ax1.plot([], [], color=INK2, lw=0.6, ls=(0, (3, 2)), label=tr("f01.hull", c=n_conc, nt=n_types))
    ax1.legend(loc="lower right", frameon=False, handlelength=2.5, bbox_to_anchor=(1.0, 0.0))

    # (b) rotation: the type whose placements use the most distinct angles (0.1 deg), tie: larger area, id
    cand = [s for s in shapes if s[0] == "poly"]
    big = max(cand, key=lambda s: (len(used.get(s[2]["id"], ())), Polygon(s[1]).area, s[2]["id"]))
    pid = big[2]["id"]
    angs = sorted(used.get(pid, {0.0}))
    print(f"  fig01: panel (b) type {pid}, angles {angs}")
    variant = int(r["solver_variant"]) if r.get("solver_variant", "") not in ("", None) else None
    pol_name, pol_key = variant_policy(variant)
    P0 = big[1] - Polygon(big[1]).centroid.coords[0]
    R = float(np.max(np.hypot(P0[:, 0], P0[:, 1])))
    cols_n = 2
    for i, a in enumerate(angs[:4]):
        t = math.radians(a)
        Rm = np.array([[math.cos(t), -math.sin(t)], [math.sin(t), math.cos(t)]])
        cx, cy = (i % cols_n) * 2.3 * R, -(i // cols_n) * 2.45 * R
        Q = P0 @ Rm.T + [cx, cy]
        ax2.add_patch(mpatches.Polygon(Q, closed=True, fc="#cce3fd", ec=INK, lw=0.6))
        ax2.text(cx, cy - 1.12 * R, f"{num(a, 1)}°", ha="center", va="top", fontsize=7, color=INK)
    nrow = (min(len(angs), 4) + cols_n - 1) // cols_n
    ax2.set_xlim(-1.2 * R, (cols_n - 1) * 2.3 * R + 1.2 * R)
    ax2.set_ylim(-(nrow - 1) * 2.45 * R - 1.45 * R, 1.15 * R)
    ax2.set_aspect("equal")
    ax2.axis("off")
    ax2.set_title(tr("f01.b", pid=pid), loc="left", fontsize=8)

    draw_layout(ax3, inp, out)
    ax3.set_title(tr("f01.c", n=r["n"], m=r["n"] * per_set, ut=r["util"]), loc="left")
    save(fig, ctx["img"], "fig01_problem")
    return {
        "name": "fig01_problem",
        "caption": {lg: tr("f01.cap", lg, f=f[:-5], pid=pid, var=variant, pol=pol_name, desc=tr(pol_key, lg),
                           n=r["n"]) for lg in LANGS},
        "sources": [rel(input_path(data, f)), rel(run.out_json(f)), rel(run.dir / "results.csv")],
        "numbers": [f"{n_types} loại mảnh, {per_set} mảnh/bộ, A_bộ = {vn(a_set, 0)} mm²; mảnh lõm: {n_conc}/{n_types} loại",
                    f"n = {r['n']}, ub_gap = {r['ub_gap']}, n/ub_gap = {vn(r['ratio'], 4)}, tận dụng {pv(r['util'], 2)}",
                    f"góc xoay dùng trong lời giải (mọi loại mảnh, so với hướng đầu vào): "
                    f"{', '.join(vn(a, 1) + '°' for a in all_angles)}; biến thể {variant} = {pol_name}",
                    "chính sách góc (solver/src/geom/polygon.hpp, place/portfolio.cpp): in4 = đầu vào + k·90°, in2 = đầu vào + "
                    "{0°, 180°}, hull4 = cạnh dài nhất của bao lồi nằm ngang + k·90°, mbr4 = cạnh dài của hình chữ nhật bao "
                    "nhỏ nhất nằm ngang + k·90°; góc dự phòng khi không góc nào vừa tấm (ALGO §14.14); giai đoạn 2 giữ tập "
                    "góc của biến thể xuất phát (xoay liên tục --free-rot tắt mặc định)"],
        "rule": ("File có n/ub_gap gần trung vị của lần chạy nhất (trung vị " + vn(med, 4) + "); hoà thì tận dụng gần trung vị "
                 "nhất (" + pv(medu, 2) + "), rồi theo tên file. Panel (b): loại mảnh có nhiều góc xoay khác nhau "
                 "nhất trong lời giải (làm tròn 0,1°), hoà thì diện tích lớn hơn, rồi theo id; vẽ tối đa 4 góc. Mảnh lõm: "
                 "diện tích/diện tích bao lồi < 0,995."),
    }


def variant_policy(k):
    """(policy name, STR key of its description) of phase-1 variant k, read from the variant table in
    solver/src/place/portfolio.cpp."""
    if k is None or k < 0:
        return ("?", "pol.unknown")
    src = (ROOT / "solver/src/place/portfolio.cpp").read_text(encoding="utf-8")
    table = src[src.index("static const BlfConfig base["):]
    table = table[:table.index("};")]
    pols = re.findall(r"\{(In4|In2|Hull4|Mbr4),", table)
    name = pols[((k % 16) + 16) % len(pols)]
    return (name.lower(), "pol." + name)


# ---- fig02 ------------------------------------------------------------------------------------------
def dump_shapes(ctx, inp_path: Path) -> dict:
    """`nest <input> --dump-shapes`, once per input per script run (both languages draw the same shapes)."""
    memo = ctx.setdefault("_shapes", {})
    if inp_path in memo:
        return memo[inp_path]
    nest = ctx["nest"]
    with tempfile.TemporaryDirectory() as td:
        dst = Path(td) / "shapes.json"
        res = subprocess.run([str(nest), str(inp_path), "--dump-shapes", str(dst)], capture_output=True, text=True)
        if res.returncode != 0 or not dst.exists():
            raise SystemExit(f"fig02: {nest} --dump-shapes failed (rc {res.returncode}): {res.stderr.strip()}")
        memo[inp_path] = load_json(dst)
    return memo[inp_path]


def fig02(ctx):
    run, data = ctx["run"], ctx["data"]
    f = ctx.get("median_file") or pick_median(run)[0]
    sh = dump_shapes(ctx, input_path(data, f))
    delta = float(sh["col_delta"])
    # piece: the polygon type where the outward simplification added the largest single region (col minus
    # the exact 0.5 mm offset); corner (b): its sharpest convex corner (largest exterior turn), where a
    # polygonal offset sits farthest outside the exact arc
    def excess(t):
        """Points of colShape's boundary (densified to 0.05 mm) and how far each lies beyond the exact
        0.5 mm offset: distance to the original piece minus 0.5."""
        orig = Polygon(np.asarray(t["orig"], dtype=float))
        pts = shapely.get_coordinates(shapely.segmentize(Polygon(np.asarray(t["col"], dtype=float)).exterior, 0.05))
        return pts, shapely.distance(shapely.points(pts), orig) - 0.5

    best = None
    for t in sh["types"]:
        if not t["is_circle"]:
            pts, ex = excess(t)
            if best is None or ex.max() > best[0]:
                best = (float(ex.max()), t)
    t = best[1]
    O = np.asarray(t["orig"], dtype=float)
    C = np.asarray(t["col"], dtype=float)
    orig, col = Polygon(O), Polygon(C)
    exact = orig.buffer(0.5, quad_segs=512)
    turn, vi = -1.0, 0
    for i in range(len(O)):
        u, v = O[i] - O[i - 1], O[(i + 1) % len(O)] - O[i]
        cr = u[0] * v[1] - u[1] * v[0]
        if cr > 0 and math.atan2(cr, float(u @ v)) > turn:
            turn, vi = math.atan2(cr, float(u @ v)), i
    pts, ex = excess(t)
    far = np.hypot(pts[:, 0] - O[vi][0], pts[:, 1] - O[vi][1]) > 5.0
    kc = int(np.argmax(np.where(far, ex, -1.0)))
    pc, exc = pts[kc], float(ex[kc])
    _q, near = shapely.ops.nearest_points(shapely.points(pc), orig.exterior)
    cmid = ((pc[0] + near.x) / 2, (pc[1] + near.y) / 2)
    d_min = float(shapely.distance(orig.exterior, col.exterior))
    outside = float(exact.difference(col).area)
    added = col.area / orig.area - 1.0
    print(f"  fig02: {f} type {t['id']}: orig {len(O)} vertices -> colShape {len(C)}; sharpest convex corner "
          f"turn {math.degrees(turn):.1f} deg; min dist orig->col {d_min:.6f} mm; exact 0.5 offset outside col {outside:.3g} mm2")

    fig = plt.figure(figsize=(WIDTH_IN, 2.6))
    axm = fig.add_axes([0.0, 0.22, 0.42, 0.64])
    axb = fig.add_axes([0.46, 0.22, 0.25, 0.64])
    axc = fig.add_axes([0.74, 0.22, 0.25, 0.64])

    def draw(ax, lw_scale=1.0):
        ax.add_patch(mpatches.Polygon(O, closed=True, fc="#efefef", ec="none"))
        E = np.asarray(exact.exterior.coords)
        ax.add_patch(mpatches.Polygon(C, closed=True, fc=SERIES[1], alpha=0.10, ec="none"))
        ax.plot(*np.vstack([O, O[:1]]).T, color=INK, lw=1.0 * lw_scale)
        ax.plot(E[:, 0], E[:, 1], color=SERIES[0], lw=1.4 * lw_scale, ls=(0, (4, 2)))
        ax.plot(*np.vstack([C, C[:1]]).T, color=SERIES[1], lw=1.2 * lw_scale)

    draw(axm, 0.6)
    x0, y0, x1, y1 = col.bounds
    axm.set_xlim(x0 - 10, x1 + 10)
    axm.set_ylim(y0 - 0.16 * (y1 - y0), y1 + 0.12 * (y1 - y0))
    axm.set_aspect("equal")
    axm.axis("off")
    bar = 50 if (x1 - x0) < 400 else 100
    scale_bar(axm, x0, y0 - 0.09 * (y1 - y0), bar, f"{bar} mm", h=0.03 * (y1 - y0))
    axm.set_title(tr("f02.a", pid=t["id"], f=f[:-5]), loc="left")

    def zoom(ax, cx, cy, half, tag, title):
        draw(ax)
        ax.set_xlim(cx - half, cx + half)
        ax.set_ylim(cy - half, cy + half)
        ax.set_aspect("equal", adjustable="box")
        ax.set_xticks([])
        ax.set_yticks([])
        for s in ax.spines.values():
            s.set_color(INK2)
            s.set_linewidth(0.6)
        axm.add_patch(mpatches.Rectangle((cx - half, cy - half), 2 * half, 2 * half, fill=False, ec=INK, lw=0.8))
        axm.annotate(tag, (cx + half, cy + half), xytext=(4, 2), textcoords="offset points", fontsize=8,
                     fontweight="bold", color=INK)
        ax.set_title(title, loc="left", fontsize=8.5)
        sb = 1.0 if half < 4 else (2.0 if half < 10 else 5.0)
        # scale bar in the first corner whose bar + label box crosses none of the three contours
        lines = shapely.union_all([orig.exterior, col.exterior, exact.exterior])
        w_box, h_box, m = sb + half * 0.55, half * 0.16, half * 0.06
        corners = [(cx - half + m, cy - half + m), (cx - half + m, cy + half - m - h_box),
                   (cx + half - m - w_box, cy + half - m - h_box), (cx + half - m - w_box, cy - half + m)]
        x0, y0 = next(((x, y) for x, y in corners if not shapely.box(x, y, x + w_box, y + h_box).intersects(lines)),
                      corners[0])
        scale_bar(ax, x0 + half * 0.02, y0 + h_box / 2, sb, f"{num(sb, 0)} mm", h=half * 0.05, fontsize=6.5)

    V = O[vi]
    hb = 1.6
    zoom(axb, V[0], V[1], hb, "b", tr("f02.b"))
    hc = max(2.5, 1.8 * (exc + 0.5))
    zoom(axc, cmid[0], cmid[1], hc, "c", tr("f02.c"))
    mag_b = (axm.get_xlim()[1] - axm.get_xlim()[0]) / (2 * hb)
    handles = [
        mpatches.Patch(fc="#efefef", ec=INK, lw=0.8, label=tr("f02.orig")),
        plt.Line2D([], [], color=SERIES[0], lw=1.4, ls=(0, (4, 2)), label=tr("f02.exact")),
        plt.Line2D([], [], color=SERIES[1], lw=1.2, label=tr("f02.col", d=delta)),
    ]
    fig.legend(handles=handles, loc="lower left", ncol=3, frameon=False, bbox_to_anchor=(0.0, 0.0),
               columnspacing=1.2 if LANG == "en" else 2.0)
    fig.text(0.01, 0.125, tr("f02.note", m=mag_b), fontsize=7, color=INK2)
    save(fig, ctx["img"], "fig02_gap_guarantee")
    return {
        "name": "fig02_gap_guarantee",
        "caption": both("f02.cap", d=d_min),
        "sources": [rel(input_path(data, f)), f"`{rel(ctx['nest'])} {rel(input_path(data, f))} --dump-shapes <tmp>` "
                    "(orig, col = colShape của solver/src/io/problem.cpp)", "shapely buffer(0,5, quad_segs=512) cho offset chính xác"],
        "numbers": [f"loại mảnh {t['id']}: {len(O)} đỉnh gốc → {len(C)} đỉnh hình va chạm; diện tích tăng {pv(added, 2)} so với mảnh gốc",
                    f"khoảng cách nhỏ nhất biên gốc → biên hình va chạm: {vn(d_min, 6)} mm (offset {vn(delta, 3)} mm)",
                    f"diện tích offset chính xác 0,5 mm nằm ngoài hình va chạm: {outside:.3g} mm²",
                    f"góc lồi nhọn nhất: đổi hướng {vn(math.degrees(turn), 1)}°; tại (c) hình va chạm nằm ngoài offset "
                    f"chính xác {vn(exc, 3)} mm (do rút gọn)"],
        "rule": ("Cùng file với Hình 1. Loại mảnh đa giác có điểm trên biên hình va chạm nằm xa offset chính xác 0,5 mm nhất "
                 "(biên lấy mẫu mỗi 0,05 mm); (b) phóng to ±1,6 mm quanh góc lồi nhọn nhất (góc đổi hướng lớn nhất) của mảnh "
                 "đó; (c) phóng to quanh điểm xa nhất cách đỉnh (b) hơn 5 mm."),
    }


# ---- fig03 ------------------------------------------------------------------------------------------
def solver_constants():
    """Values the diagram prints, read from the code so the figure follows it."""
    port = (ROOT / "solver/src/place/portfolio.hpp").read_text(encoding="utf-8")
    prob = (ROOT / "solver/src/io/problem.hpp").read_text(encoding="utf-8")
    main = (ROOT / "solver/src/main.cpp").read_text(encoding="utf-8")
    val = (ROOT / "solver/src/validate/validate.hpp").read_text(encoding="utf-8")
    val += (ROOT / "solver/src/validate/validate.cpp").read_text(encoding="utf-8")
    c = {
        "variants": int(re.search(r"kNumVariants\s*=\s*(\d+)", port).group(1)),
        "col_delta": float(re.search(r"kColDelta\s*=\s*([\d.]+)", prob).group(1)),
        "simplify": float(re.search(r"kSimplifyFrac\s*=\s*([\d.]+)", prob).group(1)),
        "time": float(re.search(r"double timeLimit\s*=\s*([\d.]+)", main).group(1)),
        "p1cap": float(re.search(r"std::min\(([\d.]+), timeLimit - reserve\)\)", main).group(1)),
        "reserve": float(re.search(r"reserve = std::min\(([\d.]+),", main).group(1)),
        "max_threads": int(re.search(r"std::min\(threads, (\d+)\)", main).group(1)),
    }
    c["gap"] = float(re.search(r"kGapReq\s*=\s*([\d.]+)", val).group(1))
    return c


def fig03(ctx):
    c = solver_constants()
    print(f"  fig03: constants from code {c}")
    fig = plt.figure(figsize=(WIDTH_IN, 4.6))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 160)
    ax.set_ylim(0, 115)
    ax.axis("off")

    def box(x, y, w, h, title, body, fc="white", ec=AXIS, lw=0.8):
        ax.add_patch(mpatches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=1.6",
                                             fc=fc, ec=ec, lw=lw))
        ax.text(x + 2.2, y + h - 2.4, title, ha="left", va="top", fontsize=8.5, fontweight="bold", color=INK)
        if body:
            ax.text(x + 2.2, y + h - 8.2, body, ha="left", va="top", fontsize=7.3, color=INK, linespacing=1.35)

    def arrow(p, q, text=None, both=False, off=(0, 0), ha="left", rad=0.0, color=INK2):
        ax.add_patch(mpatches.FancyArrowPatch(p, q, arrowstyle="<|-|>" if both else "-|>", mutation_scale=9,
                                              color=color, lw=1.0, connectionstyle=f"arc3,rad={rad}"))
        if text:
            ax.text((p[0] + q[0]) / 2 + off[0], (p[1] + q[1]) / 2 + off[1], text, fontsize=6.8, color=INK2,
                    ha=ha, va="center")

    X, Wm = 4, 100
    box(X, 103, 30, 9, "input.json", None, fc=PLANE)
    ax.text(X + 32, 107.5, tr("f03.in"), fontsize=7.3, color=INK2, va="center")
    box(X, 77, Wm + 6, 21, tr("f03.pre"), tr("f03.pre.body", d=c["col_delta"], s=c["simplify"]))
    box(X, 53, Wm, 19, tr("f03.p1"), tr("f03.p1.body", v=c["variants"], cap=c["p1cap"]), fc="#f2f8ff", ec=SERIES[0])
    box(X, 22, Wm, 26, tr("f03.p2"), tr("f03.p2.body", r=c["reserve"]), fc="#f2f8ff", ec=SERIES[0])
    box(X, 3, 30, 9, "output.json", None, fc=PLANE)
    ax.text(X + 32, 4.2, tr("f03.out"), fontsize=7.3, color=INK2, va="center")
    VX, VW = 116, 41
    box(VX, 22, VW, 50, tr("f03.val"), tr("f03.val.body", g=c["gap"]), fc="#fff6f0", ec=SERIES[1])
    cx = X + 15
    arrow((cx, 103), (cx, 98.2))
    arrow((cx, 77), (cx, 72.2))
    arrow((cx, 53), (cx, 48.2), "n₀", off=(2, 0))
    arrow((X + Wm, 62.5), (VX, 62.5), tr("f03.n0sets"), both=True, off=(0, 2.2), ha="center")
    arrow((X + Wm, 35), (VX, 35), tr("f03.newN"), both=True, off=(0, 2.2), ha="center")
    ax.plot([VX + VW / 2, VX + VW / 2], [22, 9.5], color=INK2, lw=1.0)
    arrow((VX + VW / 2, 9.5), (X + 30.4, 9.5))
    ax.text(VX + VW / 2 - 2, 12, tr("f03.only"), fontsize=6.8, color=INK2, ha="right", va="center")
    save(fig, ctx["img"], "fig03_architecture")
    return {
        "name": "fig03_architecture",
        "caption": both("f03.cap", v=c["variants"], g=c["gap"]),
        "sources": ["solver/src/main.cpp (timeLimit, phase1Cap, reserve, publish/publishStrict)",
                    "solver/src/place/portfolio.hpp (kNumVariants)", "solver/src/io/problem.hpp (kColDelta, kSimplifyFrac)",
                    "solver/src/validate/validate.* (ngưỡng khe)", "docs/ALGO.md §2–§6"],
        "numbers": [f"{c['variants']} biến thể giai đoạn 1; giai đoạn 1 tối đa {vn(c['p1cap'], 0)} s; --time mặc định "
                    f"{vn(c['time'], 0)} s, dự phòng {vn(c['reserve'], 1)} s; tối đa {c['max_threads']} luồng",
                    f"phình {vn(c['col_delta'], 3)} mm, ngân sách rút gọn {vn(100 * c['simplify'], 2)} %, "
                    f"validator khe ≥ {vn(c['gap'], 4)} mm"],
        "rule": "Sơ đồ vẽ bằng matplotlib; các hằng số đọc trực tiếp từ mã nguồn khi chạy script.",
    }


# ---- fig04 ------------------------------------------------------------------------------------------
def fig04(ctx):
    run, p1, data = ctx["run"], ctx["run_p1"], ctx["data"]
    common = [f for f in run.files() if f in p1.rows]
    excl = ctx.get("median_file")
    cand = [f for f in common if run.rows[f]["n"] - p1.rows[f]["n"] >= 1 and f != excl]
    if not cand:
        print("  fig04: skipped, no file where phase 2 gained a set")
        return None
    f, med, medu = pick_median(run, cand)
    r, q = run.rows[f], p1.rows[f]
    print(f"  fig04: {f} (phase-1 n {q['n']} -> full n {r['n']}; {len(cand)} candidates)")
    inp = load_json(input_path(data, f))
    fig = plt.figure(figsize=(WIDTH_IN, 4.3))
    a1 = fig.add_axes([0.0, 0.53, 1.0, 0.40])
    a2 = fig.add_axes([0.0, 0.03, 1.0, 0.40])
    draw_layout(a1, inp, load_json(p1.out_json(f)))
    draw_layout(a2, inp, load_json(run.out_json(f)))
    a1.set_title(tr("f04.a", f=f[:-5], n=q["n"], ut=q["util"], u=r["ub_gap"]), loc="left")
    a2.set_title(tr("f04.b", f=f[:-5], n=r["n"], dn=r["n"] - q["n"], ut=r["util"]), loc="left")
    save(fig, ctx["img"], "fig04_phase2_gain")
    return {
        "name": "fig04_phase2_gain",
        "caption": both("f04.cap", f=f[:-5], q=q["n"], n=r["n"]),
        "sources": [rel(p1.out_json(f)), rel(run.out_json(f)), rel(p1.dir / "results.csv"), rel(run.dir / "results.csv")],
        "numbers": [f"giai đoạn 1: n = {q['n']}, tận dụng {pv(q['util'], 2)}; đầy đủ: n = {r['n']}, tận dụng {pv(r['util'], 2)}; "
                    f"ub_gap = {r['ub_gap']}, n/ub_gap {vn(q['ratio'], 3)} → {vn(r['ratio'], 3)}"],
        "rule": (f"Trong các file mà lần chạy đầy đủ có n lớn hơn lần chạy chỉ giai đoạn 1 ít nhất 1 bộ ({len(cand)} file, "
                 "không tính file của Hình 1): file có n/ub_gap (lần chạy đầy đủ) gần trung vị của cả lần chạy nhất "
                 f"({vn(med, 4)}); hoà thì tận dụng gần trung vị nhất, rồi theo tên file."),
    }


# ---- fig05 ------------------------------------------------------------------------------------------
def fig05(ctx):
    run, p1 = ctx["run"], ctx["run_p1"]
    common = [f for f in run.files() if f in p1.rows]
    a = np.array([run.rows[f]["ratio"] for f in common])
    b = np.array([p1.rows[f]["ratio"] for f in common])
    has_n0 = all(run.rows[f].get("solver_n0", "") not in ("", None) for f in common)
    gains = np.array([run.rows[f]["n"] - (int(run.rows[f]["solver_n0"]) if has_n0 else p1.rows[f]["n"]) for f in common])
    src_gain = "n − solver_n0 (cùng lần chạy)" if has_n0 else "n (đầy đủ) − n (chỉ giai đoạn 1)"
    cats = ["0", "+1", "+2", "≥ +3"]
    counts = [int(np.sum(gains == 0)), int(np.sum(gains == 1)), int(np.sum(gains == 2)), int(np.sum(gains >= 3))]
    neg = int(np.sum(gains < 0))
    lo = math.floor(min(a.min(), b.min()) / 0.02) * 0.02
    hi = math.ceil(max(a.max(), b.max()) / 0.02) * 0.02
    bins = np.arange(lo, hi + 1e-9, 0.02)
    fig = plt.figure(figsize=(WIDTH_IN, 2.9))
    ax = fig.add_axes([0.07, 0.17, 0.55, 0.70])
    bx = fig.add_axes([0.71, 0.17, 0.26, 0.70])
    for vals, colr, lab in ((b, SERIES[1], tr("f05.p1", m=float(np.median(b)))),
                            (a, SERIES[0], tr("f05.full", m=float(np.median(a))))):
        h, e = np.histogram(vals, bins=bins)
        ax.stairs(h, e, color=colr, lw=1.3, label=lab)
        ax.stairs(h, e, fill=True, color=colr, alpha=0.10)
    style_axes(ax)
    comma_axis(ax, "x", 2)
    ax.set_xlabel(tr("f05.x"))
    ax.set_ylabel(tr("files"))
    ax.set_ylim(0, ax.get_ylim()[1] * 1.3)
    ax.legend(frameon=False, loc="upper left")
    ax.set_title(tr("f05.a", N=len(common)), loc="left")
    xs = np.arange(len(cats))
    bx.bar(xs, counts, width=0.55, color=SERIES[0])
    for x_, c_ in zip(xs, counts):
        bx.text(x_, c_ + max(counts) * 0.02, str(c_), ha="center", va="bottom", fontsize=7.5, color=INK)
    bx.set_xticks(xs, cats)
    style_axes(bx)
    bx.set_ylim(0, max(counts) * 1.15)
    bx.set_xlabel(tr("f05.bx"))
    bx.set_ylabel(tr("files"))
    bx.set_title(tr("f05.b"), loc="left")
    save(fig, ctx["img"], "fig05_results_1000")
    mean_a, mean_b = float(a.mean()), float(b.mean())
    return {
        "name": "fig05_results_1000",
        "caption": both("f05.cap", N=len(common), mb=mean_b, ma=mean_a, k=sum(counts[1:]), neg=neg),
        "sources": [rel(run.dir / "results.csv"), rel(p1.dir / "results.csv")],
        "numbers": [f"n/ub_gap trung bình: chỉ giai đoạn 1 {vn(mean_b, 4)}, đầy đủ {vn(mean_a, 4)}; trung vị {vn(float(np.median(b)), 4)} → "
                    f"{vn(float(np.median(a)), 4)}",
                    "số bộ thêm (" + src_gain + "): " + ", ".join(f"{c_}: {k}" for c_, k in zip(cats, counts)) + f"; âm: {neg}",
                    f"tổng số bộ: {int(sum(p1.rows[f]['n'] for f in common))} → {int(sum(run.rows[f]['n'] for f in common))}; "
                    f"file không hợp lệ: {len(run.invalid)} (đầy đủ), {len(p1.invalid)} (giai đoạn 1)"],
        "rule": "Tất cả file hợp lệ có trong cả hai lần chạy; bin rộng 0,02.",
    }


# ---- fig06 ------------------------------------------------------------------------------------------
def min_gaps(inp: dict, out: dict):
    L, W = float(inp["L"]), float(inp["W"])
    pl = placements(inp, out)
    if len(pl) < 2:
        return len(pl), float("nan"), "", float("nan")
    geoms, radii, boxes, border = [], [], [], []
    for _sid, _pid, kind, g in pl:
        if kind == "poly":
            geoms.append(shapely.polygons(g))
            radii.append(0.0)
            (x0, y0), (x1, y1) = g.min(axis=0), g.max(axis=0)
        else:
            cx, cy, rr = g
            geoms.append(shapely.points(cx, cy))
            radii.append(rr)
            x0, y0, x1, y1 = cx - rr, cy - rr, cx + rr, cy + rr
        boxes.append((x0, y0, x1, y1))
        border.append(min(x0, y0, L - x1, W - y1))
    b = np.array(boxes)
    pad = 25.0
    tree = STRtree(shapely.box(b[:, 0], b[:, 1], b[:, 2], b[:, 3]))
    qa, qb = tree.query(shapely.box(b[:, 0] - pad, b[:, 1] - pad, b[:, 2] + pad, b[:, 3] + pad), predicate="intersects")
    keep = qa < qb
    qa, qb = qa[keep], qb[keep]
    G = np.array(geoms, dtype=object)
    R = np.array(radii)
    d = shapely.distance(G[qa], G[qb]) - R[qa] - R[qb]
    if len(d) == 0:
        return len(pl), float("nan"), "", float(min(border))
    k = int(np.argmin(d))
    i, j = int(qa[k]), int(qb[k])
    pair = f"{pl[i][0]}/{pl[i][1]} – {pl[j][0]}/{pl[j][1]}"
    return len(pl), float(d[k]), pair, float(min(border))


def fig06(ctx):
    run, data = ctx["run"], ctx["data"]
    cache = ctx["out"] / "fig06_min_gap.csv"   # shared by both languages
    old = {}
    if cache.exists():
        for r in csv.DictReader(open(cache, encoding="utf-8")):
            old[(r["run"], r["file"])] = r
    rows, done, t0 = [], 0, dt.datetime.now()
    for f in run.files():
        p = run.out_json(f)
        mt = str(p.stat().st_mtime_ns)
        o = old.get((run.name, f))
        if o and o["out_mtime_ns"] == mt:
            rows.append(o)
            continue
        npcs, g, pair, bd = min_gaps(load_json(input_path(data, f)), load_json(p))
        rows.append({"run": run.name, "file": f, "pieces": npcs, "min_gap_mm": repr(g), "pair": pair,
                     "min_border_mm": repr(bd), "out_mtime_ns": mt})
        done += 1
        if done % 100 == 0:
            print(f"    fig06: {done} layouts measured ({(dt.datetime.now() - t0).total_seconds():.0f} s)")
    keep = [r for r in old.values() if r["run"] != run.name]
    with open(cache, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["run", "file", "pieces", "min_gap_mm", "pair", "min_border_mm", "out_mtime_ns"])
        w.writeheader()
        w.writerows(keep + rows)
    print(f"  fig06: {done} measured, {len(rows) - done} from cache {rel(cache)}")
    g = np.array([float(r["min_gap_mm"]) for r in rows])
    bd = np.array([float(r["min_border_mm"]) for r in rows])
    ok = ~np.isnan(g)
    g = g[ok]
    rr = [r for r, k in zip(rows, ok) if k]
    kmin = int(np.argmin(g))
    gmin, fmin = float(g[kmin]), rr[kmin]["file"]
    below = int(np.sum(g < 1.0))
    p99 = float(np.quantile(g, 0.99))
    hi = max(1.0 + 1e-3, p99)
    edges = np.linspace(1.0, hi, 41)
    over = int(np.sum(g > hi))
    fig = plt.figure(figsize=(WIDTH_IN, 2.9))
    ax = fig.add_axes([0.08, 0.17, 0.90, 0.68])
    h, e = np.histogram(np.clip(g, 1.0, hi), bins=edges)
    ax.bar(e[:-1], h, width=np.diff(e) * 0.85, align="edge", color=SERIES[0])
    style_axes(ax)
    ax.axvline(1.0, color=INK2, lw=1.5, ls=(0, (6, 4)))
    ax.text(1.0, ax.get_ylim()[1] * 0.97, tr("f06.limit"), color=INK2, fontsize=7, va="top")
    kb = min(int(np.searchsorted(e, gmin, side="right")) - 1, len(h) - 1)
    ax.annotate(tr("f06.min", g=gmin, f=fmin[:-5]), (gmin, h[kb]), xytext=(1.0 + (gmin - 1.0) * 0.55, max(h) * 0.45),
                ha="center", fontsize=7.5, color=INK, arrowprops=dict(arrowstyle="-", color=INK2, lw=0.8))
    comma_axis(ax, "x", 3)
    ax.xaxis.set_major_locator(MaxNLocator(8))
    ax.set_xlabel(tr("f06.x"))
    ax.set_ylabel(tr("files"))
    ax.set_title(tr("f06.t", N=len(g)) + (tr("f06.over", k=over, hi=hi) if over else ""), loc="left")
    save(fig, ctx["img"], "fig06_min_gap")
    return {
        "name": "fig06_min_gap",
        "caption": both("f06.cap", N=len(g), g=gmin, below=below),
        "sources": [rel(run.dir / "out") + "/*.json", rel(data) + "/*.json", rel(cache) + " (cache, tạo lại khi đầu ra đổi)"],
        "numbers": [f"nhỏ nhất {vn(gmin, 6)} mm ({fmin}, cặp {rr[kmin]['pair']}); trung vị {vn(float(np.median(g)), 4)} mm; "
                    f"p99 {vn(p99, 4)} mm; số file < 1 mm: {below}",
                    f"khoảng cách mảnh–mép tấm nhỏ nhất: {vn(float(np.nanmin(bd)), 6)} mm (đề cho phép chạm mép, ≥ −1e-6)",
                    f"số mảnh đã đo: {sum(int(r['pieces']) for r in rr)}"],
        "rule": ("Mọi file của lần chạy. Khoảng cách chính xác GEOS (shapely.distance) giữa mọi cặp mảnh có hộp bao cách "
                 "nhau ≤ 25 mm (STRtree); hình tròn: khoảng cách tâm trừ bán kính."),
    }


# ---- fig07 ------------------------------------------------------------------------------------------
def fig07(ctx):
    run = ctx["run"]
    feat_p = ROOT / "research" / "headroom_features.csv"
    feats = {r["file"]: r for r in csv.DictReader(open(feat_p, encoding="utf-8"))}
    miss = [f for f in run.files() if f not in feats]
    if miss:
        print(f"  fig07: skipped, {len(miss)} files missing from {rel(feat_p)}")
        return None
    fl = gp = hd = tot = 0.0
    for f in run.files():
        r, ft = run.rows[f], feats[f]
        L, W, A, ai = float(ft["L"]), float(ft["W"]), float(ft["A_set"]), float(ft["a_round"])
        n_ub, n_area = math.floor(L * W / A), math.floor(L * W / ai)
        fl += L * W - n_ub * A
        gp += (n_ub - n_area) * A
        hd += (n_area - r["n"]) * A
        tot += r["WA"]
    parts = [fl / tot, gp / tot, hd / tot]
    # cross-check against research/headroom_bound.out when it has a section for this run
    outp = ROOT / "research" / "headroom_bound.out"
    check = "không có mục cho lần chạy này trong research/headroom_bound.out"
    if outp.exists():
        txt = outp.read_text(encoding="utf-8")
        m = re.search(r"# run " + re.escape(run.label) + r":.*?\| total \| ([\d.]+) \|", txt, re.S)
        if m:
            sec = txt[m.start():m.end()]
            vals = [float(x) for x in re.findall(r"\| ([\d.]+) \| ([\d.]+) % \|", sec) for x in x[1:]]
            ours = [round(100 * p, 1) for p in parts]
            check = (f"khớp research/headroom_bound.out (# run {run.label}): {vals[:3]} %" if vals[:3] == ours
                     else f"KHÁC research/headroom_bound.out: file {vals[:3]} % vs tính lại {ours} %")
    print(f"  fig07: parts {[round(100 * p, 2) for p in parts]} %, total WA {tot / 1e6:.1f}e6; {check}")
    names = [tr("f07.floor"), tr("f07.gap"), tr("f07.head")]
    vals = [fl, gp, hd]
    fig = plt.figure(figsize=(WIDTH_IN, 1.7))
    ax = fig.add_axes([0.01, 0.50, 0.98, 0.27])
    x = 0.0
    for k, (p, v) in enumerate(zip(parts, vals)):
        ax.add_patch(mpatches.Rectangle((x + 0.0015, 0), p - 0.003, 1, fc=SERIES[k], ec="none"))
        ax.text(x + 0.012, 0.5, pct(p), ha="left", va="center", fontsize=8, color="white", fontweight="bold")
        x += p
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    ax.set_title(tr("f07.t", t=tot / 1e6, N=len(run.files())), loc="left")
    handles = [mpatches.Patch(color=SERIES[k], label=tr("f07.item", name=names[k], v=vals[k] / 1e6)) for k in range(3)]
    fig.legend(handles=handles, loc="lower left", ncol=1, frameon=False, bbox_to_anchor=(0.0, -0.03), fontsize=7,
               handlelength=1.2)
    save(fig, ctx["img"], "fig07_waste_split")
    return {
        "name": "fig07_waste_split",
        "caption": both("f07.cap", a=parts[0], b=parts[1], c=parts[2]),
        "sources": [rel(run.dir / "results.csv"), rel(feat_p) + " (A_set, a_round = diện tích offset tròn 0,5 mm)",
                    "research/headroom_bound.py, research/headroom_bound.out (đối chiếu)", "docs/ALGO.md §14.15"],
        "numbers": [f"phần dư {vn(fl / 1e6, 1)}·10⁶ mm² ({pv(parts[0])}), khe cắt {vn(gp / 1e6, 1)}·10⁶ ({pv(parts[1])}), "
                    f"khoảng trống {vn(hd / 1e6, 1)}·10⁶ ({pv(parts[2])}); tổng WA {vn(tot / 1e6, 1)}·10⁶ mm²", check],
        "rule": ("Tính lại theo đúng công thức của research/headroom_bound.py: n_ub = ⌊L·W/A_bộ⌋, n_area = ⌊L·W/A_phình⌋; "
                 "phần dư = L·W − n_ub·A_bộ, khe cắt = (n_ub − n_area)·A_bộ, khoảng trống = (n_area − n)·A_bộ."),
    }


# ---- fig08 ------------------------------------------------------------------------------------------
GAIN = re.compile(r"nest: phase2 N=(\d+) by worker \d+ \(policy \d+, \w+\) at t=([\d.]+)")
KV = re.compile(r"([A-Za-z_][A-Za-z0-9_.\-]*)=(\S+)")


def parse_gains(path: Path):
    gains, last = [], ""
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            m = GAIN.search(line)
            if m:
                gains.append((int(m.group(1)), float(m.group(2))))
            if line.startswith("n="):
                last = line
    kv = dict(KV.findall(last))
    return int(kv.get("n0", 0)), int(kv.get("n", 0)), float(kv.get("time", "nan")), gains


def fig08(ctx):
    run = ctx["run"]
    files = run.files()
    if not all(run.log(f).exists() for f in files):
        print("  fig08: skipped, run has no solver logs")
        return None
    per, mism = [], 0
    for f in files:
        n0, n, tend, gains = parse_gains(run.log(f))
        if max([n0] + [g[0] for g in gains]) != run.rows[f]["n"]:
            mism += 1
        per.append((f, n0, gains, run.rows[f]["ub_gap"], run.rows[f]["A_set"]))
    t_end = st.median(float(run.rows[f]["solver_time"]) for f in files)
    reserve = 2.5
    budgets = [b for b in (20, 60, 100) if b - reserve <= t_end + 0.5]
    missing = [b for b in (20, 60, 100) if b not in budgets]
    ts = np.linspace(0, t_end, 600)
    events = []   # (t, file index, N)
    for k, (_f, _n0, gains, _u, _a) in enumerate(per):
        events += [(t, k, N) for N, t in gains]
    events.sort()

    def state_at(t):
        cur = [p[1] for p in per]
        for te, k, N in events:
            if te > t:
                break
            cur[k] = max(cur[k], N)
        return cur

    curve = []
    for t in ts:
        cur = state_at(t)
        curve.append(np.mean([c / p[3] for c, p in zip(cur, per)]))
    pts = []
    for b in budgets:
        cur = state_at(b - reserve)
        pts.append((b, float(np.mean([c / p[3] for c, p in zip(cur, per)])), int(sum(cur)),
                    float(sum(p[4] * c for c, p in zip(cur, per)))))
    base = [p[1] for p in per]
    base_ratio = float(np.mean([c / p[3] for c, p in zip(base, per)]))
    print(f"  fig08: {len(files)} files, median end {t_end:.1f} s, budgets {budgets} (missing {missing}); "
          f"log/CSV n mismatches {mism}; points {[(b, round(v, 4), s) for b, v, s, _ in pts]}")
    fig = plt.figure(figsize=(WIDTH_IN, 2.8))
    ax = fig.add_axes([0.08, 0.17, 0.90, 0.70])
    ax.plot(ts, curve, color=SERIES[0], lw=1.5, solid_joinstyle="round")
    style_axes(ax)
    for b, v, s, _ in pts:
        ax.axvline(b - reserve, color=INK2, lw=1.0, ls=(0, (6, 4)), zorder=0)
        ax.plot([b - reserve], [v], "o", ms=5, color=SERIES[0], mec="white", mew=1.5, zorder=3)
        ax.text(b - reserve - 0.8, v + (max(curve) - min(curve)) * 0.04, tr("f08.pt", b=b, v=v, s=s),
                ha="right", va="bottom", fontsize=7, color=INK)
    span = max(curve) - min(curve)
    ax.text(0.5, base_ratio - span * 0.03, tr("f08.base", v=base_ratio, s=sum(base)), fontsize=7,
            color=INK2, va="top", bbox=dict(fc="white", ec="none", pad=0.6))
    for m in missing:
        ax.text(t_end, min(curve) + span * 0.1, tr("f08.miss", m=m, t=t_end), fontsize=7, color=INK2, ha="right")
    comma_axis(ax, "y", 3)
    ax.set_xlim(0, t_end * 1.02)
    ax.set_ylim(min(curve) - span * 0.16, max(curve) + span * 0.35)
    ax.set_xlabel(tr("f08.x"))
    ax.set_ylabel(tr("f08.y"))
    ax.set_title(tr("f08.t", N=len(files)), loc="left")
    save(fig, ctx["img"], "fig08_time_budget")
    tw = pts[-1][3] if pts else float("nan")
    return {
        "name": "fig08_time_budget",
        "caption": both("f08.cap", r=reserve, missing=missing),
        "sources": [rel(run.dir / "out") + "/*.log (dòng `nest: phase2 N=.. by worker .. at t=..` và dòng tóm tắt n0)",
                    rel(run.dir / "results.csv"), "docs/ALGO.md §14.6 (cùng phương pháp cắt quỹ đạo)"],
        "numbers": [f"sau giai đoạn 1: {vn(base_ratio, 4)} ({sum(base)} bộ)"]
                   + [f"--time {b} (cắt tại {vn(b - reserve, 1)} s): n/ub_gap {vn(v, 4)}, {s} bộ, diện tích các bộ đã xếp "
                      f"{vn(w / 1e6, 1)}·10⁶ mm²" for b, v, s, w in pts]
                   + [f"số file mà n cuối từ nhật ký ≠ n trong CSV: {mism}"],
        "rule": (f"Mọi file của lần chạy ({len(files)}). Mốc T được vẽ khi T − {vn(reserve, 1)} s ≤ thời gian chạy trung vị "
                 f"của lần chạy ({vn(t_end, 1)} s). n tại thời điểm t = max(n₀, mọi N đã công bố trước t); n₀ coi như có từ t = 0 "
                 "(giai đoạn 1 xong trong ≤ 12 s)."),
        "_total_wa_last": tw,
    }


# ---- fig09 ------------------------------------------------------------------------------------------
def fig09(ctx):
    run, data = ctx["run"], ctx["data"]
    fs = run.files()
    low = min(fs, key=lambda f: (run.rows[f]["ratio"], run.rows[f]["util"], f))
    high = min(fs, key=lambda f: (-run.rows[f]["ratio"], -run.rows[f]["util"], f))
    med = ctx.get("median_file") or pick_median(run)[0]
    print(f"  fig09: low {low}, median {med}, high {high}")
    fig = plt.figure(figsize=(WIDTH_IN, 6.2))
    tags = ((tr("f09.low"), low), (tr("f09.med"), med), (tr("f09.high"), high))
    for k, (tag, f) in enumerate(tags):
        ax = fig.add_axes([0.0, 0.69 - k * 0.33, 1.0, 0.27])
        draw_layout(ax, load_json(input_path(data, f)), load_json(run.out_json(f)))
        ax.set_title(layout_title(run.rows[f], tag), loc="left")
    save(fig, ctx["img"], "fig09_gallery")
    r = run.rows
    return {
        "name": "fig09_gallery",
        "caption": both("f09.cap", N=len(fs)),
        "sources": [rel(run.out_json(f)) for f in (low, med, high)] + [rel(run.dir / "results.csv")],
        "numbers": [f"{f[:-5]}: n = {r[f]['n']}, ub_gap = {r[f]['ub_gap']}, n/ub_gap = {vn(r[f]['ratio'], 4)}, "
                    f"tận dụng {pv(r[f]['util'], 2)}" for f in (low, med, high)],
        "rule": ("Thấp nhất: n/ub_gap nhỏ nhất, hoà thì tận dụng thấp nhất; cao nhất: n/ub_gap lớn nhất, hoà thì tận dụng cao "
                 "nhất; trung vị: như Hình 1. Cuối cùng theo tên file."),
    }


# ---- fig10 ------------------------------------------------------------------------------------------
PHASES = [  # (STR key of the label, regex on the commit subject), first match wins
    ("ph.research", r"improvement study|headroom|ALGO 14|compression|speed-?ups|fallback angles|ESICUP|synthetic"),
    ("ph.bench", r"bench|UI|1000-file results|viz"),
    ("ph.docs", r"S1|REFERENCES|Geist|README|spec, plan"),
    ("ph.p2", r"phase 2|GLS"),
    ("ph.p1", r"phase 1|NFP"),
    ("ph.geom", r"geometry|validator|offset|collision"),
    ("ph.data", r"checker|statistics|scaffold|dataset"),
]
ORDER = ["ph.data", "ph.geom", "ph.p1", "ph.p2", "ph.bench", "ph.research", "ph.docs"]
MILESTONES = [  # contest rules (docs/SPEC.md §9, Thể lệ IT Hackathon 2026); third field: STR key of the label
    (dt.date(2026, 12, 20), dt.date(2026, 12, 20), "ms.register"),
    (dt.date(2026, 12, 21), dt.date(2026, 12, 21), "ms.qual"),
    (dt.date(2026, 12, 22), dt.date(2026, 12, 22), "ms.list"),
    (dt.date(2026, 12, 25), dt.date(2026, 12, 25), "ms.public"),
    (dt.datetime(2026, 12, 26, 9, 0), dt.datetime(2026, 12, 27, 11, 0), "ms.final"),
]


def fig10(ctx):
    res = subprocess.run(["git", "log", "--date=short", "--format=%ad|%s"], cwd=ROOT, capture_output=True, text=True,
                         encoding="utf-8")
    commits = [ln.split("|", 1) for ln in res.stdout.splitlines() if "|" in ln]
    groups, unmatched = {k: [] for k in ORDER}, []
    for d, s in commits:
        for key, rx in PHASES:
            if re.search(rx, s):
                groups[key].append(dt.date.fromisoformat(d))
                break
        else:
            unmatched.append(s)
    last = max(dt.date.fromisoformat(d) for d, _ in commits)
    first = min(dt.date.fromisoformat(d) for d, _ in commits)
    print(f"  fig10: {len(commits)} commits {first}..{last}; unmatched {unmatched}")
    labels = [tr(k) for k in ORDER if groups[k]] + [tr(m[2]) for m in MILESTONES]
    fig = plt.figure(figsize=(WIDTH_IN, 3.8))
    ax = fig.add_axes([0.29, 0.19, 0.68, 0.76])
    y = 0
    yt = []
    for k in ORDER:
        ds = groups[k]
        if not ds:
            continue
        a, b = min(ds), max(ds)
        ax.add_patch(mpatches.FancyBboxPatch((a.toordinal(), y - 0.3), (b - a).days + 1, 0.6,
                                             boxstyle="round,pad=0,rounding_size=0.15", fc=SERIES[0], ec="none",
                                             mutation_aspect=0.6))
        for d in sorted(set(ds)):
            c = ds.count(d)
            ax.plot([d.toordinal() + 0.5], [y], "o", ms=3 + c, color="white", mec=SERIES[0], mew=1.0, zorder=3)
        yt.append(y)
        y += 1
    def day_pos(t):   # days since 0001-01-01 midnight, with the time of day as a fraction
        if isinstance(t, dt.datetime):
            return t.toordinal() + (t.hour + t.minute / 60) / 24
        return t.toordinal() + 0.5   # a date-only milestone: drawn at midday of its day

    for a, b, _lab in MILESTONES:
        if a == b:
            ax.plot([day_pos(a)], [y], "D", ms=6, color=SERIES[1], mec="white", mew=1.2)
        else:
            ax.add_patch(mpatches.FancyBboxPatch((day_pos(a), y - 0.3), day_pos(b) - day_pos(a), 0.6,
                                                 boxstyle="round,pad=0,rounding_size=0.15", fc=SERIES[1], ec="none",
                                                 mutation_aspect=0.6))
        yt.append(y)
        y += 1
    ax.axvline(last.toordinal() + 1, color=INK2, lw=1.0, ls=(0, (6, 4)))
    ax.text(last.toordinal() + 1.15, -0.55, tr("f10.last", d=last), fontsize=7, color=INK2, va="center")
    ax.set_yticks(yt, labels)
    ax.set_ylim(y - 0.4, -0.9)
    days = [first + dt.timedelta(d) for d in range((dt.date(2026, 12, 28) - first).days + 1)]
    ax.set_xlim(first.toordinal() - 0.3, dt.date(2026, 12, 28).toordinal() + 0.3)
    ax.set_xticks([d.toordinal() for d in days[::2]], [day_label(d) for d in days[::2]])   # tick = 00:00
    ax.grid(axis="x", color=GRID, lw=0.6)
    ax.set_axisbelow(True)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.tick_params(axis="y", length=0, labelcolor=INK)
    ax.set_xlabel(tr("f10.x"))
    handles = [mpatches.Patch(color=SERIES[0], label=tr("f10.done")),
               plt.Line2D([], [], marker="D", ls="", color=SERIES[1], label=tr("f10.ms"))]
    fig.legend(handles=handles, loc="lower left", frameon=False, bbox_to_anchor=(0.0, 0.0), ncol=2)
    save(fig, ctx["img"], "fig10_timeline")
    nums = [f"{tr(k, 'vi')}: {len(groups[k])} commit, {min(groups[k]).day}/12–{max(groups[k]).day}/12" for k in ORDER
            if groups[k]]
    return {
        "name": "fig10_timeline",
        "caption": both("f10.cap", a=first, b=last),
        "sources": ["`git log --date=short --format=%ad|%s`", "docs/SPEC.md §9, thể lệ IT Hackathon 2026 (các mốc)"],
        "numbers": nums + ([f"commit không xếp nhóm: {len(unmatched)}"] if unmatched else []),
        "rule": ("Vạch chia trục = 00:00 của ngày. Mỗi commit vào nhóm đầu tiên có từ khoá khớp tiêu đề (bảng PHASES trong script); thanh = ngày commit đầu → "
                 "ngày commit cuối của nhóm. Thanh 'đã làm' lấy theo ngày commit, không phải ngày làm thực tế: mã được commit "
                 "theo đợt, nên các giai đoạn đầu cùng một ngày (8/12). Mốc theo thể lệ; chung kết 09:00 26/12 – 11:00 27/12 "
                 "(Điều 8), các mốc một ngày vẽ ở giữa ngày."),
    }


# ---- figures.md -------------------------------------------------------------------------------------
def write_md(path: Path, out: Path, results: list, ctx):
    lines = ["# Hình cho thuyết minh (Mẫu S1) / Proposal figures", "",
             f"Tạo bằng `python tools/proposal/make_figures.py --run {rel(ctx['run'].dir)} --run-p1 {rel(ctx['run_p1'].dir)} "
             f"--out {rel(out)} --lang {ctx['lang_arg']}` ngày {dt.date.today().isoformat()}. Mỗi hình có hai bản: tiếng Việt "
             f"(`{rel(out)}/vi/`) và tiếng Anh (`{rel(out)}/en/`), cùng dữ liệu, cùng bố cục; chú thích dưới đây ghi cả hai "
             "thứ tiếng (vi trước, en sau). Mọi số và mọi hình đều tính từ dữ liệu của dự án (đầu ra bộ giải, CSV benchmark, "
             "hình học đầu vào, git log); không có hình vẽ tay hay ảnh sinh bằng AI.", "",
             f"- Lần chạy đầy đủ: `{rel(ctx['run'].dir)}` (tham số: `{' '.join(ctx['run'].meta.get('argv', []))}`), "
             f"{ctx['run'].total_rows} file, hợp lệ {len(ctx['run'].rows)}.",
             f"- Lần chạy chỉ giai đoạn 1: `{rel(ctx['run_p1'].dir)}` (tham số: `{' '.join(ctx['run_p1'].meta.get('argv', []))}`), "
             f"{ctx['run_p1'].total_rows} file, hợp lệ {len(ctx['run_p1'].rows)}.",
             f"- Đầu vào: `{rel(ctx['data'])}`; hình va chạm: `{rel(ctx['nest'])} --dump-shapes`.", ""]
    for r in results:
        if r is None:
            continue
        lines += [f"## {r['name']}", ""]
        for lg in LANGS:
            img = out / lg / (r["name"] + ".png")
            if img.exists():
                lines += [f"![{r['name']} ({lg})]({os.path.relpath(img, path.parent).replace(os.sep, '/')})", ""]
        lines += [f"**Chú thích (vi).** {r['caption']['vi']}", "", f"**Caption (en).** {r['caption']['en']}", "",
                  "**Nguồn dữ liệu.**", ""]
        lines += [f"- {s}" for s in r["sources"]]
        lines += ["", "**Số liệu chính.**", ""] + [f"- {s}" for s in r["numbers"]]
        lines += ["", f"**Quy tắc chọn.** {r['rule']}", ""]
    for name, why in ctx["skipped"]:
        lines += [f"## {name} (bỏ qua)", "", why, ""]
    path.write_text("\n".join(lines), encoding="utf-8", newline="\n")
    print(f"wrote {rel(path)}")


def main(argv=None) -> int:
    global LANG
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--run", default=str(DEFAULT_RUN), help="full-solver bench run dir")
    ap.add_argument("--run-p1", default=str(DEFAULT_RUN_P1), help="phase-1-only bench run dir")
    ap.add_argument("--out", default=str(ROOT / "docs" / "proposal" / "img"),
                    help="image root: PNGs go to <out>/<lang>/, the fig06 cache to <out>/, figures.md to <out>/..")
    ap.add_argument("--lang", default="vi", choices=["vi", "en", "all"], help="figure language (all = vi and en)")
    ap.add_argument("--data", default=str(ROOT / "data" / "raw" / "train"))
    ap.add_argument("--nest", default=str(ROOT / "build" / "nest.exe"), help="solver binary with --dump-shapes")
    ap.add_argument("--only", default="", help="comma-separated figure numbers, e.g. 1,4 (figures.md is then not written)")
    a = ap.parse_args(argv)

    def rp(p):
        p = Path(p)
        return p if p.is_absolute() else (Path.cwd() / p)

    out = rp(a.out)
    out.mkdir(parents=True, exist_ok=True)
    ctx = {"run": Run(rp(a.run)), "run_p1": Run(rp(a.run_p1)), "out": out, "data": rp(a.data), "nest": rp(a.nest),
           "skipped": [], "lang_arg": a.lang}
    print(f"run {ctx['run'].name}: {len(ctx['run'].rows)} valid of {ctx['run'].total_rows}; "
          f"p1 run {ctx['run_p1'].name}: {len(ctx['run_p1'].rows)} valid of {ctx['run_p1'].total_rows}")
    figs = [fig01, fig02, fig03, fig04, fig05, fig06, fig07, fig08, fig09, fig10]
    only = {int(x) for x in a.only.split(",") if x.strip()}
    langs = list(LANGS) if a.lang == "all" else [a.lang]
    results = []
    for li, lg in enumerate(langs):
        LANG = lg
        ctx["img"] = out / lg
        ctx["img"].mkdir(parents=True, exist_ok=True)
        print(f"[{lg}] -> {rel(ctx['img'])}")
        results = []
        for k, fn in enumerate(figs, 1):
            if only and k not in only:
                continue
            if k != 1 and "median_file" not in ctx and k in (2, 4, 9):
                ctx["median_file"] = pick_median(ctx["run"])[0]
            r = fn(ctx)
            if r is None and li == 0:
                ctx["skipped"].append((fn.__name__, "Không đủ dữ liệu (xem log của script)."))
            results.append(r)
    if not only:
        write_md(out.parent / "figures.md", out, results, ctx)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
