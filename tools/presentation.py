"""Build an offline, traceable presentation page from retained benchmark evidence.

Run from repository root: python tools/presentation.py
Rechecks selected historical layouts with the independent Python checker. Does not solve.
"""
from __future__ import annotations

import csv
import hashlib
import html
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
from checker import check
from viz import render_svg

DEST = ROOT / 'docs/presentation'
RUNS = [
    ('contact_projection_v1', 'Pháp tuyến trước lấy mẫu', 'Phát triển · 12 file · 20 s'),
    ('contact_projection_v2', 'Pháp tuyến khi tìm kiếm kẹt', 'Phát triển · 12 file · 20 s'),
    ('contact_force_dev', 'Gradient va chạm', 'Phát triển · 12 file · 20 s'),
    ('contact_force_holdout', 'Gradient — xác nhận', 'Giữ riêng · 40 file · 20 s'),
    ('contact_force_100', 'Gradient — ngân sách dài', '12 file chọn bằng hash · 100 s'),
]
EXAMPLES = [
    ('contact_force_holdout', 'set_000750', 29, 'Ví dụ thắng ở 20 s',
     'Chọn để giải thích một ca tăng bộ; không đại diện cho toàn bộ mẫu.'),
    ('contact_force_100', 'set_000376', 29, 'Ví dụ thua ở 100 s',
     'Ca làm mất một bộ ở lượt 100 s; cần trình bày cùng ví dụ thắng.'),
]


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def esc(value) -> str:
    return html.escape(str(value), quote=True)


def number(value, digits=0) -> str:
    return f'{value:,.{digits}f}'


def link(path: str, label: str) -> str:
    return f'<a href="{esc(path)}">{esc(label)}</a>'


def build() -> None:
    DEST.mkdir(parents=True, exist_ok=True)
    assets = DEST / 'assets'
    assets.mkdir(exist_ok=True)
    manifest = {'purpose': 'Presentation evidence, not new solver measurements',
                'selection': 'One favorable example and the unfavorable 100-second example; illustrative, not representative',
                'files': {}, 'examples': []}
    rows = []
    total_runs = 0
    for name, title, scope in RUNS:
        base = ROOT / 'research/contact_evidence' / name
        data = json.loads((base / 'summary.json').read_text(encoding='utf-8'))
        if sha(base / 'results.csv') != data['results_csv_sha256']:
            raise ValueError(f'CSV hash mismatch: {name}')
        records = list(csv.DictReader((base / 'results.csv').open(encoding='utf-8')))
        if len(records) != data['runs'] or any(r['valid'] != 'True' or r['timeout'] != 'False' for r in records):
            raise ValueError(f'Coverage/validity mismatch: {name}')
        total_runs += data['runs']
        for filename in ['results.csv', 'meta.json', 'summary.json', 'source.patch']:
            path = base / filename
            if path.exists():
                manifest['files'][path.relative_to(ROOT).as_posix()] = sha(path)
        delta = data['candidate_WA'] - data['baseline_WA']
        change = -data['WA_reduction_percent']
        refs = ' · '.join(link(f'../../research/contact_evidence/{name}/{f}', label)
                          for f, label in [('results.csv','CSV'),('summary.json','Thống kê'),('meta.json','Cấu hình'),('source.patch','Diff mã')])
        rows.append(f'<tr><th scope="row">{esc(title)}<small>{esc(scope)}</small></th>'
                    f'<td>{data["baseline_sets"]:,}</td><td>{data["candidate_sets"]:,}</td>'
                    f'<td>{change:+.2f}%<small>{delta:+,.0f} mm²</small></td>'
                    f'<td>{data["runs"]}</td><td>{refs}</td></tr>')

    examples = []
    for run, stem, seed, title, caveat in EXAMPLES:
        source = ROOT / 'runs' / run
        inp_path = ROOT / 'data/raw/train' / f'{stem}.json'
        inp = json.loads(inp_path.read_text(encoding='utf-8'))
        label = f'{run}-{stem}-seed{seed}'
        saved_input = assets / f'{label}-input.json'
        shutil.copyfile(inp_path, saved_input)
        manifest['files'][saved_input.relative_to(ROOT).as_posix()] = sha(saved_input)
        panels = []
        for mode, arm in [(0,'Baseline'),(1,'Gradient')]:
            name = f'{label}-contact{mode}'
            original = source / f'seed{seed}_contact{mode}' / f'{stem}.json'
            out = json.loads(original.read_text(encoding='utf-8'))
            result = check(inp, out, max_errors=None)
            if not result['valid']:
                raise ValueError(f'Selected historical layout no longer validates: {original}')
            layout = assets / f'{name}-layout.json'
            log = assets / f'{name}.log'
            report = assets / f'{name}-check.json'
            shutil.copyfile(original, layout)
            shutil.copyfile(original.with_suffix('.log'), log)
            report.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
            svg = render_svg(inp, out, scale=0.14, res=result)
            svg_path = assets / f'{name}.svg'
            svg_path.write_text(svg, encoding='utf-8')
            for path in [layout, log, report, svg_path]:
                manifest['files'][path.relative_to(ROOT).as_posix()] = sha(path)
            manifest['examples'].append({'run':run,'file':stem,'seed':seed,'contact':mode,
                                         'n':result['n'],'valid':result['valid'],
                                         'original_layout':original.relative_to(ROOT).as_posix(),
                                         'original_sha256':sha(original),
                                         'saved_layout':layout.relative_to(ROOT).as_posix()})
            refs=' · '.join(link(f'assets/{p.name}',t) for p,t in [(layout,'Output JSON'),(report,'Checker JSON'),(log,'Log'),(svg_path,'SVG')])
            panels.append(f'<figure><figcaption><strong>{arm}: {result["n"]} bộ</strong>'
                          f'<span>WA {number(result["WA"],1)} mm² · hợp lệ</span></figcaption>'
                          f'<img src="assets/{svg_path.name}" alt="Sơ đồ {esc(arm)}: {result["n"]} bộ rập, mỗi bộ một màu">'
                          f'<p class="links">{refs}</p></figure>')
        examples.append(f'<article><h3>{esc(title)} — {esc(stem)}, seed {seed}</h3><p>{esc(caveat)} '
                        f'{link("assets/"+saved_input.name,"Input JSON")}</p><div class="pair">{"".join(panels)}</div></article>')

    manifest['checked_runs_in_saved_csvs'] = total_runs
    (DEST / 'manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding='utf-8')
    page = '''<!doctype html>
<html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Chứng cứ thuật toán — IT Hackathon</title>
<style>
:root{--ink:#171717;--muted:#4d4d4d;--line:#c9c9c9;--paper:#fff;--soft:#fafafa;--blue:#0059ec}
*{box-sizing:border-box}body{margin:0;color:var(--ink);background:var(--paper);font:16px/1.6 "Segoe UI",sans-serif}
main{max-width:1200px;margin:auto;padding:40px 24px 80px}h1{font-size:clamp(28px,4vw,44px);line-height:1.18;max-width:850px;margin:12px 0 20px}h2{font-size:25px;line-height:1.3;margin:0 0 16px}h3{font-size:19px;margin:0 0 8px}p{max-width:95ch}a{color:var(--blue);text-underline-offset:3px}a:focus-visible{outline:3px solid var(--blue);outline-offset:4px}
.kicker{color:var(--muted);font-size:14px}.lead{font-size:19px;max-width:85ch}.notice{border-left:4px solid var(--ink);padding:12px 20px;background:var(--soft);max-width:100ch}.nav{display:flex;flex-wrap:wrap;gap:12px 24px;margin:24px 0}.facts{display:grid;grid-template-columns:repeat(3,1fr);border:1px solid var(--line);margin:32px 0}.facts div{padding:20px;border-right:1px solid var(--line)}.facts div:last-child{border:0}.facts strong{display:block;font:500 30px/1.4 Consolas,monospace}.facts span{color:var(--muted);font-size:14px}section{margin-top:48px;padding-top:24px;border-top:1px solid var(--line)}.scroll{overflow-x:auto}table{border-collapse:collapse;width:100%;font-size:14px}th,td{padding:13px 12px;border-bottom:1px solid var(--line);vertical-align:top;text-align:left}thead{background:var(--soft)}td:nth-child(2),td:nth-child(3),td:nth-child(4),td:nth-child(5){font-variant-numeric:tabular-nums;white-space:nowrap}small{display:block;color:var(--muted);font-size:12px;font-weight:400}article{margin:28px 0 40px}.pair{display:grid;grid-template-columns:1fr 1fr;gap:20px}figure{margin:0;border:1px solid var(--line);padding:16px;min-width:0}figcaption span{display:block;color:var(--muted);font-size:13px}img{display:block;width:100%;height:auto;margin-top:16px}.links{font-size:13px}code,pre{font-family:Consolas,monospace;font-size:14px}pre{background:var(--soft);padding:16px;border:1px solid var(--line);overflow:auto}li{margin:8px 0}.muted{color:var(--muted)}@media(max-width:760px){main{padding:24px 16px}.pair{grid-template-columns:1fr}.facts{grid-template-columns:1fr}.facts div{border-right:0;border-bottom:1px solid var(--line)}}@media print{main{padding:0}.nav{display:none}section,article{break-inside:avoid}a{color:var(--ink)}pre{white-space:pre-wrap}}
</style></head><body><main>
<header><p class="kicker">IT Hackathon 2026 / Nhánh improve/phase2-compression / Chứng cứ ngày 13/12/2026</p>
<p><a href="orbit.html">Mới: giảm 18,56% thời gian phase 1 bằng xoay NFP →</a></p>
<h1>Gradient va chạm chưa cho thấy lợi ích ổn định</h1>
<p class="lead">Bổ sung lân cận dịch chuyển theo hình học và gradient va chạm cho GLS trên nền mã của Vinh. Kết quả tăng nhẹ ở 20 giây không được xác nhận ở ngân sách 100 giây.</p>
<p class="notice"><strong>Kết luận được phép nói:</strong> đã triển khai và kiểm nghiệm một cơ chế tìm nước đi mới so với mã nền 434f6bc; chưa chứng minh tốt hơn ổn định. Giữ <code>contactMoves=0</code> mặc định. Không nhận NFP–BLF, GLS hay validator nền là đóng góp mới của nhánh.</p>
<nav class="nav" aria-label="Mục thuyết trình"><a href="#algorithm">Khác gì?</a><a href="#results">Số liệu tổng</a><a href="#examples">Layout thắng và thua</a><a href="#proof">Mở chứng cứ</a><a href="#demo">App demo</a></nav></header>
<div class="facts"><div><strong>__TOTAL__</strong><span>Lượt solver đã đo, mỗi đầu ra qua checker Python</span></div><div><strong>40 file</strong><span>Tập giữ riêng, 2 seed, 20 s / lượt</span></div><div><strong>100 s</strong><span>Kiểm tra dài: mất 1 bộ so với baseline</span></div></div>
<section id="algorithm"><h2>1. Khác gì so với mã nền?</h2>
<p><strong>Nền:</strong> NFP–BLF tạo layout, GLS dùng lấy mẫu ngẫu nhiên và coordinate descent để gỡ chồng lấn. <strong>Phần mới:</strong> tạo thêm hướng dịch chuyển từ trạng thái va chạm hiện tại, không chỉ tăng số mẫu hoặc thời gian.</p>
<ol><li><strong>Pháp tuyến cạnh:</strong> đề xuất dịch chuyển để tách các hình chiếu của hai mảnh đang va chạm. Hai cách kích hoạt đều thua trong tập phát triển.</li><li><strong>Gradient pole:</strong> lấy đạo hàm proxy chồng lấn của các hình tròn nội tiếp, thử hướng lực tổng hợp và lực cặp mạnh nhất ở 4 mức bước. Mọi ứng viên vẫn qua hàm đánh giá cũ và cổng validator.</li></ol>
<p>Không phải tuyên bố mới toàn cầu; đây là khác biệt mã nguồn so với baseline. Xem <a href="../../solver/src/opt/state.cpp">State::forceCandidates</a>, <a href="../../solver/src/opt/gls.cpp">Searcher::searchPosition</a> và <a href="../contact-results.md">công thức + nhật ký</a>.</p></section>
<section id="results"><h2>2. Kết quả đầy đủ, không chỉ chọn ca thắng</h2><p>WA thấp hơn là tốt hơn. Cột chênh WA: số âm là giảm vải thừa, số dương là tệ hơn. Số bộ và WA được cộng qua hai seed; không phải số trên một tấm. Baseline của từng dòng chạy ghép cặp trong cùng lượt, không so chéo giữa các dòng.</p>
<div class="scroll"><table><thead><tr><th scope="col">Thử nghiệm</th><th scope="col">Bộ nền</th><th scope="col">Bộ mới</th><th scope="col">Chênh WA mới − nền</th><th scope="col">Số lượt</th><th scope="col">Chứng cứ</th></tr></thead><tbody>__ROWS__</tbody></table></div>
<p><strong>Holdout 20 s:</strong> +1 bộ, WA giảm 0,53%, nhưng hai seed trái dấu; khoảng bootstrap theo file chứa 0. <strong>100 s:</strong> −1 bộ, WA tăng 0,45%. Không đủ bằng chứng bật mặc định.</p>
<p class="muted">Giới hạn: MSVC; 2 tiến trình × 2 luồng; hai seed 17/29; sample cố định. Lượt 100 s dùng 12 file chọn bằng hash từ holdout đã đo, không phải dữ liệu chưa thấy mới. Lượt phát triển có chồng một số tác vụ build/test nên chỉ dùng để khám phá. Không suy rộng sang test ẩn hay MinGW.</p></section>
<section id="examples"><h2>3. Xem bố cục thật: một ca thắng và một ca thua</h2><p>Các layout dưới đây là đầu ra lịch sử được sao chép, không chạy lại solver. Khi tạo trang, checker Python đã kiểm tra lại cả bốn layout. Mỗi màu biểu diễn một bộ; hình không phải bằng chứng tổng quát cho hiệu quả.</p>__EXAMPLES__</section>
<section id="proof"><h2>4. Khi được hỏi “bằng chứng đâu?”</h2><ol>
<li><a href="../contact-results.md">Báo cáo toàn bộ nghiên cứu</a>: thiết kế, công thức, kết quả âm/dương và kết luận.</li>
<li>Trong bảng, mở <strong>CSV</strong> để thấy từng file/seed/bật-tắt; <strong>Cấu hình</strong> để xem ngân sách, số luồng, SHA-256 binary; <strong>Thống kê</strong> để thấy gain theo seed và khoảng bootstrap; <strong>Diff mã</strong> để xem nguồn lúc đo.</li>
<li>Trong mỗi hình, mở <strong>Output JSON</strong>, <strong>Checker JSON</strong>, <strong>Log</strong>. Giữ cả ví dụ thắng lẫn thua.</li>
<li><a href="manifest.json">manifest.json</a> lưu SHA-256 của CSV/meta/patch và các tài liệu minh hoạ. Hash xác định byte, không tự chứng minh code đúng. <a href="GUIDE.md">GUIDE.md</a> có kịch bản nói và lệnh mở/chạy.</li></ol>
<p><a href="../proposal/S1.md">Proposal B1–B6</a> · <a href="../proposal/verification.md">Kiểm thử và phần kế thừa</a> · <a href="../../research/contact_protocol.md">Quy trình đo</a> · <a href="../../research/contact_plan.json">Danh sách file/seed cố định</a></p></section>
<section id="demo"><h2>5. App Vinh trong ảnh: dùng để demo pipeline</h2><pre>python tools/ui/server.py --open
# http://127.0.0.1:8765</pre><p>App dùng để tải input, xem phase 1/2, layout và kết quả checker. Các run A/B ở trang này không tự xuất hiện trong mục Previous Runs của app, vì định dạng lưu khác nhau. UI hiện chưa truyền <code>--param contactMoves=2</code>; chạy mặc định chỉ minh hoạ bản nền, không phải bật gradient.</p>
<p>Xem <a href="../UI.md">hướng dẫn app</a>. Khi thuyết trình, dùng trang tĩnh này để giải thích bằng chứng đã đo, rồi mới dùng app để demo thao tác. Demo trực tiếp không thay thế benchmark lịch sử.</p></section>
<footer><p class="muted">Trang ngoại tuyến, không CDN, không cần mạng. Dữ liệu nguồn nằm trong repo. Cập nhật bằng tools/presentation.py; không sửa số liệu bằng tay.</p></footer>
</main></body></html>'''
    page = page.replace('__TOTAL__', str(total_runs)).replace('__ROWS__', ''.join(rows)).replace('__EXAMPLES__', ''.join(examples))
    (DEST / 'index.html').write_text(page, encoding='utf-8')
    print(f'Built {DEST / "index.html"}: {total_runs} saved runs, 4 independently rechecked example layouts')


if __name__ == '__main__':
    build()