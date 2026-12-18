"""Build the S1 research proposal as Word documents on the official contest form.

    python tools/proposal/build_docx.py

Inputs : docs/proposal/S1_vi.md, docs/proposal/S1_en.md, docs/proposal/img/{vi,en}/*.png,
         the official form "01 - Hồ sơ đăng ký IT Hackathon.doc" at the repo root
         (opened read-only through Word; never modified).
Outputs: docs/proposal/S1_vi.docx, S1_en.docx and their PDF exports.

Needs Windows with Microsoft Word (COM via pywin32) and python-docx.

Steps
 1. Word converts the .doc form to a temporary .docx.
 2. python-docx keeps only "Mẫu S1" (drops the dossier cover page and the trailing empty
    section), strips the red/yellow guidance, fills A2 and replaces the B-section guidance
    with the Markdown content (headings, lists, tables, figures, captions).
 3. Word exports each .docx to PDF.
"""
from __future__ import annotations

import copy
import glob
import os
import re
import shutil
import sys
import tempfile
import unicodedata
from pathlib import Path

# Windows consoles default to cp1252; the build prints Vietnamese subscript matches.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import docx
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.shared import Cm, Emu

ROOT = Path(__file__).resolve().parents[2]
PROP = ROOT / "docs" / "proposal"

# Text width of the form's S1 section: 11907 - 1418 - 1134 twips (= 16.5 cm).
TEXT_W_TWIPS = 9355
IMG_W = Cm(16)
BODY_SZ = 26          # 13 pt, as the form's B section
TABLE_SZ = 22         # 11 pt, as the form's A5 table header
CAPTION_SZ = 24       # 12 pt, the form's Caption style size
LINE = 276            # 1.15 line spacing, as the form's B section
SYMBOL_FONT = "Cambria"
# Glyphs Times New Roman lacks (checked with fontTools on times.ttf); Cambria has them all.
SYMBOLS = set("⇒∈∪⊇⊕⌊⌋")

W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"


# --------------------------------------------------------------------------- XML helpers
def E(tag: str, **attrs) -> OxmlElement:
    e = OxmlElement(tag)
    for k, v in attrs.items():
        e.set(qn("w:" + k), str(v))
    return e


def rpr(*, b=False, i=False, sz=BODY_SZ, font=None, sub=False) -> OxmlElement:
    r = E("w:rPr")
    if font:
        r.append(E("w:rFonts", ascii=font, hAnsi=font, cs=font, eastAsia=font))
    if b:
        r.append(E("w:b"))
        r.append(E("w:bCs"))
    if i:
        r.append(E("w:i"))
        r.append(E("w:iCs"))
    if sz:
        r.append(E("w:sz", val=sz))
        r.append(E("w:szCs", val=sz))
    if sub:
        r.append(E("w:vertAlign", val="subscript"))
    return r


def text_run(text: str, *, b=False, i=False, sz=BODY_SZ, font=None, sub=False) -> OxmlElement:
    r = E("w:r")
    r.append(rpr(b=b, i=i, sz=sz, font=font, sub=sub))
    parts = text.split("\t")
    for k, part in enumerate(parts):
        if k:
            r.append(E("w:tab"))
        if part:
            t = E("w:t")
            t.text = part
            t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
            r.append(t)
    return r


# Math variables with a subscript: one letter (or Σ) not preceded by a word character, "_",
# and a known subscript token. Word identifiers such as ub_gap or set_000892 never match.
SUBSCRIPT_RE = re.compile(r"(?<![A-Za-z0-9_])([A-Za-zΣ])_(t|bộ|set)(?!\w)")
SUBSCRIPT_LOG: dict = {}   # lang -> {match: count}, reported by main()
_current_lang = [None]


# Web addresses and arXiv identifiers become clickable links (Word keeps them in the PDF).
# A URL ends before whitespace; trailing sentence punctuation is not part of it.
LINK_RE = re.compile(r"https?://[^\s]*[^\s.,;:]|arXiv:\d{4}\.\d{4,5}")
_doc_part = [None]   # the document part being built, needed to register link targets


def link_el(label: str, b, i, sz) -> OxmlElement:
    target = label if label.startswith("http") else "https://arxiv.org/abs/" + label[6:]
    rid = _doc_part[0].relate_to(target, RT.HYPERLINK, is_external=True)
    h = E("w:hyperlink")
    h.set(qn("r:id"), rid)
    r = text_run(label, b=b, i=i, sz=sz)
    rp = r.find(qn("w:rPr"))
    # schema order inside w:rPr: color before w:sz, underline after w:szCs
    rp.insert(list(rp).index(rp.find(qn("w:sz"))), E("w:color", val="0563C1"))
    rp.insert(list(rp).index(rp.find(qn("w:szCs"))) + 1, E("w:u", val="single"))
    h.append(r)
    return h


def runs_for(segments, sz=BODY_SZ):
    """segments: [(text, bold, italic)] -> list of w:r / w:hyperlink; links made clickable,
    symbols switched to SYMBOL_FONT and math variables like q_t / A_bộ rendered with a real
    subscript."""
    out = []
    for text, b, i in segments:
        pos = 0
        for m in LINK_RE.finditer(text):
            out += _plain_runs(text[pos:m.start()], b, i, sz)
            out.append(link_el(m.group(0), b, i, sz))
            pos = m.end()
        out += _plain_runs(text[pos:], b, i, sz)
    return out


def _plain_runs(text, b, i, sz):
    out = []
    sym = "".join(SYMBOLS)
    if text:
        pieces, pos = [], 0
        for m in SUBSCRIPT_RE.finditer(text):
            pieces += [(text[pos:m.start(2) - 1], False), (m.group(2), True)]
            pos = m.end()
            log = SUBSCRIPT_LOG.setdefault(_current_lang[0], {})
            log[m.group(0)] = log.get(m.group(0), 0) + 1
        pieces.append((text[pos:], False))
        for piece, sub in pieces:
            for chunk in re.findall(r"[%s]+|[^%s]+" % (sym, sym), piece):
                font = SYMBOL_FONT if chunk[0] in SYMBOLS else None
                out.append(text_run(chunk, b=b, i=i, sz=sz, font=font, sub=sub))
    return out


def ppr(*, style=None, keep_next=False, keep_lines=False, num=None, before=0, after=120,
        line=LINE, left=None, hanging=None, first=None, jc="both", outline=None, mark_sz=None):
    p = E("w:pPr")
    if style:
        p.append(E("w:pStyle", val=style))
    if keep_next:
        p.append(E("w:keepNext"))
    if keep_lines:
        p.append(E("w:keepLines"))
    if num:
        n = E("w:numPr")
        n.append(E("w:ilvl", val=num[1]))
        n.append(E("w:numId", val=num[0]))
        p.append(n)
    p.append(E("w:spacing", before=before, after=after, line=line, lineRule="auto"))
    if left is not None or hanging is not None or first is not None:
        ind = E("w:ind")
        if left is not None:
            ind.set(qn("w:left"), str(left))
        if hanging is not None:
            ind.set(qn("w:hanging"), str(hanging))
        if first is not None:
            ind.set(qn("w:firstLine"), str(first))
        p.append(ind)
    if jc:
        p.append(E("w:jc", val=jc))
    if outline is not None:
        p.append(E("w:outlineLvl", val=outline))
    if mark_sz:
        # paragraph-mark size: list numbers and bullets take their size from it
        p.append(rpr(sz=mark_sz))
    return p


def para(segments, sz=BODY_SZ, **kw) -> OxmlElement:
    p = E("w:p")
    p.append(ppr(mark_sz=sz, **kw))
    for r in runs_for(segments, sz=sz):
        p.append(r)
    return p


def par_text(p_el) -> str:
    return unicodedata.normalize("NFC", "".join(t.text or "" for t in p_el.iter(qn("w:t"))))


def set_runs_text(p_el, text: str, keep_rpr_from_first=True):
    """Replace a paragraph's runs by one run (tabs kept) using the first run's formatting."""
    runs = p_el.findall(qn("w:r"))
    first_rpr = None
    for r in runs:
        rp = r.find(qn("w:rPr"))
        if rp is not None and r.find(qn("w:t")) is not None:
            first_rpr = copy.deepcopy(rp)
            break
    for child in list(p_el):
        if child.tag in (qn("w:r"), qn("w:proofErr"), qn("w:hyperlink")):
            p_el.remove(child)
    r = E("w:r")
    if keep_rpr_from_first and first_rpr is not None:
        r.append(first_rpr)
    for k, part in enumerate(text.split("\t")):
        if k:
            r.append(E("w:tab"))
        if part:
            t = E("w:t")
            t.text = part
            t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
            r.append(t)
    p_el.append(r)


def remove(el):
    el.getparent().remove(el)


# --------------------------------------------------------------------------- inline Markdown
def inline(text: str):
    """Parse **bold**, *italic*, `code` (rendered as plain text) and backslash escapes."""
    segs, buf = [], []
    b = i = False
    k = 0

    def flush():
        if buf:
            segs.append(("".join(buf), b, i))
            buf.clear()

    while k < len(text):
        c = text[k]
        if c == "\\" and k + 1 < len(text) and not text[k + 1].isalnum():
            buf.append(text[k + 1])
            k += 2
        elif c == "`":
            end = text.index("`", k + 1)
            buf.append(text[k + 1:end])
            k = end + 1
        elif text.startswith("**", k):
            flush()
            b = not b
            k += 2
        elif c == "*":
            flush()
            i = not i
            k += 1
        else:
            buf.append(c)
            k += 1
    flush()
    if b or i:
        raise ValueError("unbalanced emphasis in: " + text[:120])
    return segs


# --------------------------------------------------------------------------- block Markdown
LIST_RE = re.compile(r"^(\s*)([-*]|\d+\.)\s+(.*)$")


def parse_markdown(path: Path):
    """Return (a2_titles, sections) where sections maps 'B1'..'B6' -> list of blocks."""
    raw = path.read_text(encoding="utf-8")
    raw = re.sub(r"[ \t]*\n?[ \t]*<!--.*?-->", "", raw, flags=re.S)
    assert "<!--" not in raw and "-->" not in raw
    lines = raw.split("\n")

    a2, sections, cur = [], {}, None
    blocks = None
    k = 0
    in_a2 = False
    while k < len(lines):
        line = lines[k]
        s = line.strip()
        m_h = re.match(r"^(#{1,6})\s+(.*)$", line)
        if m_h:
            level, title = len(m_h.group(1)), m_h.group(2).strip()
            in_a2 = title.startswith("A2.")
            if level == 3 and re.match(r"B\d\.", title):
                cur = title.split(".")[0]
                blocks = sections.setdefault(cur, [])
                blocks.append(("heading", title))
            elif level == 4 and blocks is not None:
                blocks.append(("subheading", title))
            elif level <= 3:
                blocks = None  # title, A-section and B parent headings come from the form
            k += 1
            continue
        if not s or s == "---":
            k += 1
            continue
        if in_a2:
            m = LIST_RE.match(line)
            if m:
                txt = m.group(3)
                k += 1
                while k < len(lines) and lines[k].startswith("  ") and not LIST_RE.match(lines[k]):
                    txt += " " + lines[k].strip()
                    k += 1
                segs = inline(txt)
                a2.append("".join(t for t, b, _ in segs if not b).strip())
                continue
        if blocks is None:
            k += 1
            continue
        if s.startswith("!["):
            m = re.match(r"^!\[(.*)\]\((.*)\)$", s)
            blocks.append(("image", m.group(1), m.group(2)))
            k += 1
        elif s.startswith("|"):
            rows = []
            while k < len(lines) and lines[k].strip().startswith("|"):
                cells = [c.strip() for c in lines[k].strip().strip("|").split("|")]
                if not all(re.fullmatch(r":?-{3,}:?", c) for c in cells):
                    rows.append(cells)
                k += 1
            blocks.append(("table", rows))
        elif LIST_RE.match(line):
            items = []  # (indent, marker, text) and ('cont', indent, text)
            while k < len(lines):
                ln = lines[k]
                m = LIST_RE.match(ln)
                if m:
                    items.append(["item", len(m.group(1)), m.group(2), m.group(3)])
                    k += 1
                elif ln.strip() and ln.startswith(" ") and items:
                    items[-1][-1] += " " + ln.strip()
                    k += 1
                elif not ln.strip():
                    # blank: list continues if the next non-blank line is indented or an item
                    j = k + 1
                    while j < len(lines) and not lines[j].strip():
                        j += 1
                    if j < len(lines) and (LIST_RE.match(lines[j]) or lines[j].startswith("  ")) \
                            and not lines[j].lstrip().startswith(("|", "![", "#")):
                        if not LIST_RE.match(lines[j]):
                            items.append(["cont", len(lines[j]) - len(lines[j].lstrip()), None,
                                          lines[j].strip()])
                            k = j + 1
                            continue
                        k = j
                    else:
                        break
                else:
                    break
            blocks.append(("list", items))
        else:
            txt = s
            k += 1
            while k < len(lines) and lines[k].strip() and not LIST_RE.match(lines[k]) \
                    and not lines[k].strip().startswith(("|", "![", "#")):
                txt += " " + lines[k].strip()
                k += 1
            blocks.append(("para", txt))
    return a2, sections


# --------------------------------------------------------------------------- numbering
class Numbering:
    def __init__(self, document):
        self.root = document.part.numbering_part.element
        ids = [int(a.get(qn("w:abstractNumId"))) for a in self.root.findall(qn("w:abstractNum"))]
        nids = [int(n.get(qn("w:numId"))) for n in self.root.findall(qn("w:num"))]
        self.next_abs = max(ids + [0]) + 1
        self.next_num = max(nids + [0]) + 1
        self.bullet_abs = self._abstract("bullet")
        self.decimal_abs = self._abstract("decimal")
        self.bullet_num = self.new_num(self.bullet_abs)

    def _abstract(self, kind):
        a = E("w:abstractNum", abstractNumId=self.next_abs)
        self.next_abs += 1
        a.append(E("w:multiLevelType", val="hybridMultilevel"))
        for lvl in range(3):
            l = E("w:lvl", ilvl=lvl)
            l.append(E("w:start", val=1))
            if kind == "bullet":
                l.append(E("w:numFmt", val="bullet"))
                l.append(E("w:lvlText", val=["•", "–", "•"][lvl]))
                left, hang = 567 * (lvl + 1), 283
            else:
                l.append(E("w:numFmt", val="decimal"))
                l.append(E("w:lvlText", val="%%%d." % (lvl + 1)))
                left, hang = (624, 454) if lvl == 0 else (624 + 567 * lvl, 397)
            l.append(E("w:lvlJc", val="left"))
            pp = E("w:pPr")
            tabs = E("w:tabs")
            tabs.append(E("w:tab", val="num", pos=left))
            pp.append(tabs)
            pp.append(E("w:ind", left=left, hanging=hang))
            l.append(pp)
            rp = E("w:rPr")
            rp.append(E("w:rFonts", ascii="Times New Roman", hAnsi="Times New Roman",
                        cs="Times New Roman", hint="default"))
            l.append(rp)
            a.append(l)
        first_num = self.root.find(qn("w:num"))
        if first_num is not None:
            first_num.addprevious(a)
        else:
            self.root.append(a)
        return int(a.get(qn("w:abstractNumId")))

    def new_num(self, abs_id, restart=False):
        n = E("w:num", numId=self.next_num)
        self.next_num += 1
        n.append(E("w:abstractNumId", val=abs_id))
        if restart:
            for lvl in range(3):
                o = E("w:lvlOverride", ilvl=lvl)
                o.append(E("w:startOverride", val=1))
                n.append(o)
        self.root.append(n)
        return int(n.get(qn("w:numId")))

    @staticmethod
    def text_indent(kind, lvl):
        return 567 * (lvl + 1) if kind == "bullet" else (624 if lvl == 0 else 624 + 567 * lvl)


# --------------------------------------------------------------------------- block rendering
def caption_para(text, *, keep_next):
    m = re.match(r"^((?:Hình|Figure|Bảng|Table) \d+\.)\s*(.*)$", text)
    label, rest = (m.group(1), m.group(2)) if m else ("", text)
    segs = [(label, True, False)] + ([(" " + rest, False, False)] if rest else [])
    return para(segs, sz=CAPTION_SZ, style="Caption", keep_next=keep_next, keep_lines=True,
                before=60 if keep_next else 0, after=60 if keep_next else 200, line=240)


def column_widths(rows):
    ncol = len(rows[0])
    minw, weight = [], []
    for c in range(ncol):
        texts = ["".join(t for t, _, _ in inline(r[c])) for r in rows if c < len(r)]
        longest_word = max((len(w) for t in texts for w in t.split()), default=1)
        # short headers stay on one line; long ones may wrap between words
        head = texts[0] if len(texts[0]) <= 12 else ""
        minw.append(max(longest_word, len(head)) * 115 + 260)
        body = texts[1:] or texts
        avg = sum(len(t) for t in body) / len(body)
        weight.append(max(avg, 0.8 * len(texts[0]), 4) ** 0.85)
    total = TEXT_W_TWIPS
    widths = [0] * ncol
    free = list(range(ncol))
    remaining = total
    # water-filling: columns whose proportional share is below their minimum get the minimum
    while True:
        wsum = sum(weight[c] for c in free)
        changed = False
        for c in list(free):
            share = remaining * weight[c] / wsum
            if share < minw[c]:
                widths[c] = minw[c]
                remaining -= minw[c]
                free.remove(c)
                changed = True
        if not changed:
            break
    wsum = sum(weight[c] for c in free)
    for c in free:
        widths[c] = int(remaining * weight[c] / wsum)
    widths[-1] += total - sum(widths)
    return widths


def table_el(rows):
    ncol = len(rows[0])
    widths = column_widths(rows)
    tbl = E("w:tbl")
    tp = E("w:tblPr")
    tp.append(E("w:tblW", w=TEXT_W_TWIPS, type="dxa"))
    tp.append(E("w:jc", val="center"))
    borders = E("w:tblBorders")
    for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
        borders.append(E("w:" + side, val="single", sz=4, space=0, color="A6A6A6"))
    tp.append(borders)
    tp.append(E("w:tblLayout", type="fixed"))
    mar = E("w:tblCellMar")
    mar.append(E("w:top", w=28, type="dxa"))
    mar.append(E("w:left", w=85, type="dxa"))
    mar.append(E("w:bottom", w=28, type="dxa"))
    mar.append(E("w:right", w=85, type="dxa"))
    tp.append(mar)
    tp.append(E("w:tblLook", val="04A0", firstRow=1, lastRow=0, firstColumn=0, lastColumn=0,
                noHBand=1, noVBand=1))
    tbl.append(tp)
    grid = E("w:tblGrid")
    for w in widths:
        grid.append(E("w:gridCol", w=w))
    tbl.append(grid)
    for ri, row in enumerate(rows):
        tr = E("w:tr")
        trp = E("w:trPr")
        trp.append(E("w:cantSplit"))
        if ri == 0:
            trp.append(E("w:tblHeader"))
        tr.append(trp)
        for c in range(ncol):
            cell = row[c] if c < len(row) else ""
            tc = E("w:tc")
            tcp = E("w:tcPr")
            tcp.append(E("w:tcW", w=widths[c], type="dxa"))
            tc.append(tcp)
            segs = inline(cell)
            if ri == 0:
                segs = [(t, True, i) for t, _, i in segs]
            tc.append(para(segs, sz=TABLE_SZ, before=0, after=0, line=240,
                           jc="center" if ri == 0 else "left", keep_next=ri == 0))
            tr.append(tc)
        tbl.append(tr)
    return tbl


def render_blocks(document, blocks, numbering, md_dir: Path, sub_template, lang, jc="both"):
    """Yield body elements (w:p / w:tbl) for one B section (without its heading)."""
    out = []
    pending_caption = None
    for blk in blocks:
        kind = blk[0]
        if kind == "heading":
            continue
        if kind == "subheading":
            p = copy.deepcopy(sub_template)
            set_runs_text(p, blk[1])
            out.append(p)
        elif kind == "para":
            txt = blk[1]
            m = re.match(r"^\*((?:Bảng|Table) \d+\..*)\*$", txt)
            if m:
                pending_caption = m.group(1)
                continue
            # short lead-in lines (bold run-in titles, "Vì sao.", text ending in ":") stay
            # with what follows them
            lead = len(txt) < 200 and (txt.startswith("*") or txt.rstrip().endswith(":"))
            out.append(para(inline(txt), keep_next=lead))
        elif kind == "image":
            alt, src = blk[1], blk[2]
            path = (md_dir / src).resolve()
            inline_el = document.part.new_pic_inline(str(path), IMG_W, None)
            p = para([], keep_next=True, keep_lines=True, before=120, after=60, line=240,
                     jc="center")
            r = E("w:r")
            drawing = E("w:drawing")
            drawing.append(inline_el)
            r.append(drawing)
            p.append(r)
            out.append(p)
            out.append(caption_para(alt, keep_next=False))
        elif kind == "table":
            if pending_caption:
                out.append(caption_para(pending_caption, keep_next=True))
                pending_caption = None
            out.append(table_el(blk[1]))
            # a little room after the table
            out.append(para([], before=0, after=0, line=240))
        elif kind == "list":
            items = blk[1]
            stack = []          # marker indents
            kinds = {}          # level -> (kind, numId)
            last = None
            for it in items:
                if it[0] == "item":
                    ind, marker, txt = it[1], it[2], it[3]
                    while stack and stack[-1] > ind:
                        stack.pop()
                    if not stack or stack[-1] < ind:
                        stack.append(ind)
                    lvl = len(stack) - 1
                    lkind = "bullet" if marker in "-*" else "decimal"
                    # a decimal list gets its own numbering instance (restart at 1)
                    if lvl not in kinds or kinds[lvl][0] != lkind:
                        num = numbering.bullet_num if lkind == "bullet" else \
                            numbering.new_num(numbering.decimal_abs, restart=True)
                        kinds[lvl] = (lkind, num)
                    for deeper in [l for l in kinds if l > lvl]:
                        del kinds[deeper]
                    p = para(inline(txt), num=(kinds[lvl][1], lvl), after=60, jc=jc)
                    out.append(p)
                    last = {"lvl": lvl, "p": p}
                else:  # continuation paragraph inside the list
                    ind, txt = it[1], it[3]
                    lvl = max([l for l, s_ind in enumerate(stack) if s_ind < ind] or [0])
                    lkind = kinds.get(lvl, ("bullet", 0))[0]
                    p = para(inline(txt), left=Numbering.text_indent(lkind, lvl), after=60,
                             before=60, jc=jc)
                    out.append(p)
                    last = {"lvl": lvl, "p": p}
            if last is not None:
                sp = last["p"].find(qn("w:pPr")).find(qn("w:spacing"))
                sp.set(qn("w:after"), "160")
        else:
            raise ValueError(kind)
    assert pending_caption is None, "table caption without table"
    return out


# --------------------------------------------------------------------------- form handling
EN_LABELS = {
    "header": ["VIETNAM NATIONAL UNIVERSITY", "HO CHI MINH CITY", "INTERNATIONAL UNIVERSITY"],
    "form": "Form S1",
    "title1": "RESEARCH PROPOSAL",
    "title2": "IT HACKATHON 2026 QUALIFYING ROUND",
    "A": "GENERAL INFORMATION",
    "A1": "A1. Team name",
    "A2": "A2. Project title",
    "vi_title": "Vietnamese title:",
    "en_title": "English title:",
    "A3": "A3. Team leader",
    "A3_fields": {
        "Họ và tên:": "Full name:\t",
        "Khoa:": "Faculty:\t",
        "Trường:": "University:\t",
        "Mã số sinh viên:": "Student ID:.................................. \t",
        "Ngày, tháng, năm sinh:": "Date of birth: \tSex: \t",
        "Địa chỉ:": "Address:\t",
        "Điện thoại:": "Phone: \tEmail: \t",
    },
    "A5": "A5. Team members",
    "A5_header": ["No.", "Full name", "Student ID", "Faculty", "University", "Email",
                  "Phone number"],
    "A5_members": "Members (NOT including the team leader)",
    "B": "PROJECT DESCRIPTION",
    "date": "Day ......  month ...... year ....",
    "leader": "Team leader",
    "sign": "(Full name, signature)",
}


def body_children(d):
    return list(d.element.body.iterchildren())


def find_p(d, pred, start=None):
    for el in body_children(d):
        if el.tag == qn("w:p") and pred(par_text(el).strip()):
            return el
    raise LookupError("paragraph not found")


def build(form_docx: Path, lang: str, out_docx: Path):
    _current_lang[0] = lang
    md = PROP / f"S1_{lang}.md"
    a2, sections = parse_markdown(md)
    assert len(a2) == 2, a2
    assert sorted(sections) == ["B1", "B2", "B3", "B4", "B5", "B6"], sorted(sections)

    d = docx.Document(str(form_docx))
    _doc_part[0] = d.part
    body = d.element.body
    numbering = Numbering(d)

    # ---- keep only Mẫu S1: drop the dossier cover (everything before the S1 header table)
    title_p = find_p(d, lambda t: t == "THUYẾT MINH")
    header_tbl = title_p.getprevious()
    while header_tbl.tag != qn("w:tbl"):
        header_tbl = header_tbl.getprevious()
    for el in body_children(d):
        if el is header_tbl:
            break
        remove(el)

    # ---- drop the trailing empty section: move the S1 section properties to the body end
    kids = body_children(d)
    final_sect = kids[-1]
    assert final_sect.tag == qn("w:sectPr")
    s1_sect_p = None
    for el in kids:
        if el.tag == qn("w:p") and el.find(qn("w:pPr")) is not None and \
                el.find(qn("w:pPr")).find(qn("w:sectPr")) is not None:
            s1_sect_p = el
    s1_sect = s1_sect_p.find(qn("w:pPr")).find(qn("w:sectPr"))
    closing_tbl = s1_sect_p.getprevious()
    assert closing_tbl.tag == qn("w:tbl")
    el = s1_sect_p
    while el is not final_sect:
        nxt = el.getnext()
        remove(el)
        el = nxt
    body.replace(final_sect, s1_sect)

    # ---- guidance blocks
    imp = find_p(d, lambda t: t.startswith("[QUAN TRỌNG]"))
    el = imp
    while not par_text(el).strip() == "THÔNG TIN CHUNG":
        nxt = el.getnext()
        remove(el)
        el = nxt
    a_head = el

    a1_head = find_p(d, lambda t: t.startswith("A1."))
    a1_guid = a1_head.getnext()
    dotted_src = find_p(d, lambda t: t.startswith("Khoa:"))
    a1_line = copy.deepcopy(dotted_src)
    set_runs_text(a1_line, "\t")
    a1_guid.addprevious(a1_line)
    remove(a1_guid)

    vi_label = find_p(d, lambda t: t.startswith("Tên tiếng Việt"))
    el = vi_label.getnext()
    while par_text(el).strip() != "":
        nxt = el.getnext()
        remove(el)
        el = nxt
    en_label = find_p(d, lambda t: t.startswith("Tên tiếng Anh"))
    if lang == "en":
        set_runs_text(vi_label, EN_LABELS["vi_title"])
        set_runs_text(en_label, EN_LABELS["en_title"])
    vi_label.append(text_run(" " + a2[0]))
    en_label.append(text_run(" " + a2[1]))

    # ---- A5 table: drop the sample name
    a5_head = find_p(d, lambda t: t.startswith("A5."))
    a5_tbl = a5_head.getnext()
    while a5_tbl.tag != qn("w:tbl"):
        a5_tbl = a5_tbl.getnext()
    for p in a5_tbl.iter(qn("w:p")):
        if par_text(p).strip() == "Nguyễn Văn A":
            for r in p.findall(qn("w:r")):
                p.remove(r)

    # ---- B section: keep the form's B1-B6 headings, replace the guidance with content
    b_heads = {}
    for el in body_children(d):
        if el.tag == qn("w:p"):
            m = re.match(r"^(B\d)\.\s", par_text(el).strip())
            if m:
                b_heads[m.group(1)] = el
    assert sorted(b_heads) == ["B1", "B2", "B3", "B4", "B5", "B6"], sorted(b_heads)
    sub_template = copy.deepcopy(find_p(d, lambda t: t.startswith("B5.1")))
    # the paragraph mark of the template carries the form's red guidance colour: neutralise
    for rp in sub_template.iter(qn("w:rPr")):
        for c in rp.findall(qn("w:color")):
            c.set(qn("w:val"), "0000FF")
        for c in rp.findall(qn("w:i")):
            rp.remove(c)
    sp = sub_template.find(qn("w:pPr"))
    sp.insert(1, E("w:keepNext"))  # after w:pStyle
    # delete everything between B1 heading and the closing signature table except headings
    el = b_heads["B1"].getnext()
    head_set = set(map(id, b_heads.values()))
    while el is not closing_tbl:
        nxt = el.getnext()
        if id(el) not in head_set:
            remove(el)
        el = nxt
    order = ["B1", "B2", "B3", "B4", "B5", "B6"]
    for k, key in enumerate(order):
        anchor = b_heads[order[k + 1]] if k + 1 < len(order) else closing_tbl
        if lang == "en":
            set_runs_text(b_heads[key], sections[key][0][1])
        # references are full of long URLs/DOIs: justified lines would stretch badly
        jc = "left" if key == "B4" else "both"
        for new_el in render_blocks(d, sections[key], numbering, md.parent, sub_template, lang,
                                    jc=jc):
            anchor.addprevious(new_el)

    # ---- English labels for the form parts
    if lang == "en":
        L = EN_LABELS
        cells_p = [p for p in header_tbl.iter(qn("w:p")) if par_text(p).strip()]
        mapping = {"ĐẠI HỌC QUỐC GIA": L["header"][0], "THÀNH PHỐ HỒ CHÍ MINH": L["header"][1],
                   "TRƯỜNG ĐẠI HỌC QUỐC TẾ": L["header"][2], "Mẫu S1": L["form"]}
        for p in cells_p:
            t = par_text(p).strip()
            assert t in mapping, ascii(t)
            set_runs_text(p, mapping[t])
        # the English university lines are longer: widen the name cell, shrink the blank spacer
        cols = header_tbl.find(qn("w:tblGrid")).findall(qn("w:gridCol"))
        widths = [int(c.get(qn("w:w"))) for c in cols]
        assert len(widths) == 4, widths
        moved = widths[2] - 300
        widths[1] += moved
        widths[2] -= moved
        for c, w in zip(cols, widths):
            c.set(qn("w:w"), str(w))
        for tr in header_tbl.findall(qn("w:tr")):
            for tc, w in zip(tr.findall(qn("w:tc")), widths):
                tc.find(qn("w:tcPr")).find(qn("w:tcW")).set(qn("w:w"), str(w))
        set_runs_text(title_p, L["title1"])
        set_runs_text(find_p(d, lambda t: t.startswith("ĐỀ TÀI THAM GIA")), L["title2"])
        set_runs_text(a_head, L["A"])
        set_runs_text(a1_head, L["A1"])
        set_runs_text(find_p(d, lambda t: t.startswith("A2.")), L["A2"])
        set_runs_text(find_p(d, lambda t: t.startswith("A3.")), L["A3"])
        for prefix, new in L["A3_fields"].items():
            set_runs_text(find_p(d, lambda t, p=prefix: t.startswith(p)), new)
        set_runs_text(a5_head, L["A5"])
        rows = a5_tbl.findall(qn("w:tr"))
        for tc, label in zip(rows[0].findall(qn("w:tc")), L["A5_header"]):
            set_runs_text(tc.find(qn("w:p")), label)
        set_runs_text(rows[1].find(qn("w:tc")).find(qn("w:p")), L["A5_members"])
        set_runs_text(find_p(d, lambda t: t == "MÔ TẢ ĐỀ TÀI"), L["B"])
        for p in closing_tbl.iter(qn("w:p")):
            t = par_text(p).strip()
            if t.startswith("Ngày"):
                set_runs_text(p, L["date"])
            elif t == "Nhóm trưởng":
                set_runs_text(p, L["leader"])
            elif t.startswith("(Họ tên"):
                set_runs_text(p, L["sign"])

    # ---- remove the form's red guidance colour and all highlighting
    for h in list(body.iter(qn("w:highlight"))):
        h.getparent().remove(h)
    for c in list(body.iter(qn("w:color"))):
        if c.get(qn("w:val"), "").upper() == "FF0000":
            c.getparent().remove(c)
    for s in list(body.iter(qn("w:shd"))):
        if s.getparent().tag == qn("w:rPr"):
            s.getparent().remove(s)

    # ---- sanity checks on the final text
    full = "\n".join(par_text(p) for p in body.iter(qn("w:p")))
    for bad in ("<!--", "-->", "QUAN TRỌNG", "VUI LÒNG", "Nguyễn Văn A", "**", "`"):
        assert bad not in full, bad

    if lang == "en":
        d.core_properties.title = "Form S1 - Research proposal, IT Hackathon 2026"
        d.core_properties.language = "en-US"
    else:
        d.core_properties.title = "Mẫu S1 - Thuyết minh đề tài, IT Hackathon 2026"
        d.core_properties.language = "vi-VN"
    d.core_properties.author = ""
    d.core_properties.last_modified_by = ""
    d.core_properties.comments = ""
    d.save(str(out_docx))


# --------------------------------------------------------------------------- Word COM
def word_app():
    import win32com.client  # pywin32

    w = win32com.client.DispatchEx("Word.Application")
    w.Visible = False
    w.DisplayAlerts = 0
    return w


def convert_form(tmp: Path) -> Path:
    forms = glob.glob(str(ROOT / "01 - *.doc"))
    assert len(forms) == 1, forms
    out = tmp / "form.docx"
    w = word_app()
    try:
        doc = w.Documents.Open(os.path.abspath(forms[0]), ConfirmConversions=False, ReadOnly=True,
                               AddToRecentFiles=False)
        doc.SaveAs2(str(out), FileFormat=16)  # wdFormatXMLDocument
        doc.Close(False)
    finally:
        w.Quit()
    return out


def export_pdfs(paths):
    w = word_app()
    try:
        for p in paths:
            doc = w.Documents.Open(str(p), ReadOnly=True, AddToRecentFiles=False)
            doc.ExportAsFixedFormat(str(p.with_suffix(".pdf")), 17)  # wdExportFormatPDF
            print(f"{p.name}: {doc.ComputeStatistics(2)} pages")  # wdStatisticPages
            doc.Close(False)
    finally:
        w.Quit()


def main():
    tmp = Path(tempfile.mkdtemp(prefix="s1docx_"))
    try:
        form = convert_form(tmp)
        outs = []
        for lang in ("vi", "en"):
            out = PROP / f"S1_{lang}.docx"
            build(form, lang, out)
            outs.append(out)
        export_pdfs(outs)
        for lang, hits in SUBSCRIPT_LOG.items():
            print(f"subscripts ({lang}):", ", ".join(f"{k} x{v}" for k, v in sorted(hits.items())))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
