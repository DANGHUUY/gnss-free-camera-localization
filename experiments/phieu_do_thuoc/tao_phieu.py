"""Tạo phieu_do.html: roadmap (sơ đồ + ảnh đánh dấu cây) và phiếu ghi cho D6, D9, C3."""
import base64
import io
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
PROC = HERE.parent
sys.path.insert(0, str(PROC / "bang_bat_dinh_gum"))
import run_gum_monte_carlo_v2 as v  # noqa: E402

PHOTOS = PROC.parents[3] / "tmp" / "do_sai_so_do_sau" / "huong_1_4" / "colab" / "goi"

SITES = {
    "D6": {
        "trees": {str(i): f"D6_{i}" for i in range(1, 8)},
        "photos": ["IMG20261023121059", "IMG20261023121201", "IMG20261023121127"],
        "edges": "1-2 2-3 3-4 4-5 5-6 6-7 1-3 2-4 4-6 5-7 1-4 4-7 P-3 P-4 P-5",
    },
    "D9": {
        "trees": {"A": "D9_A", "B": "D9_B", "C": "D9_C", "1": "D6_1"},
        "photos": ["IMG20261021165213", "IMG_3645"],
        "edges": "A-B B-C C-1 A-C B-1 A-1",
    },
    "C3": {
        "trees": {"1": "C3_1", "2": "C3_2", "4": "C3_4"},
        "photos": ["IMG_3924"],
        "edges": "1-2 2-4 1-4 M-1 M-2 M-4",
    },
}

trees, cams, _ = v.load_2023_catalog()
raw = json.loads((PROC / "goi_pnp_p3p" / "dau_vao" / "dau_vao.json").read_text(encoding="utf-8"))
items = {it["stem"]: it for it in v.prepare_items_2023(raw["bo"]["S3"], trees, cams)}


def positions(site):
    lat, lon = cams[site]
    pts = {"M": np.zeros(2)}
    for label, name in SITES[site]["trees"].items():
        g = trees[name]["gps_2023"]
        pts[label] = np.array(v.enu(g[0], g[1], lat, lon)[:2], float)
    if site == "D6":
        pts["P"] = pts["4"] + np.array([18.0, 0.0])
    return pts


def photo(site, stem):
    it = items[stem]
    im = Image.open(PHOTOS / f"{stem}.jpg").convert("RGB")
    scale = im.width / it["ref"]["image_size_wh"][0]
    draw = ImageDraw.Draw(im)
    font = ImageFont.truetype("arialbd.ttf", int(im.width * 0.035))
    inv = {name: label for label, name in SITES[site]["trees"].items()}
    for mark, name in zip(it["ref"]["landmarks"], it["physical_ids"]):
        x, y = mark["pixel_uv"][0] * scale, mark["pixel_uv"][1] * scale
        r = im.width * 0.012
        draw.ellipse([x - r, y - r, x + r, y + r], outline=(255, 0, 0), width=7)
        ty = y - im.width * 0.16
        draw.line([x, y - r, x, ty], fill=(255, 0, 0), width=5)
        text = inv[name]
        box = draw.textbbox((x, ty), text, font=font, anchor="mb")
        draw.rectangle([box[0] - 10, box[1] - 8, box[2] + 10, box[3] + 8], fill=(255, 230, 0))
        draw.text((x, ty), text, font=font, fill=(0, 0, 0), anchor="mb")
    width = 1100
    im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=78)
    data = base64.b64encode(buf.getvalue()).decode()
    cls = "tall" if im.height > im.width else ""
    return (f'<figure class="{cls}"><img src="data:image/jpeg;base64,{data}">'
            f"<figcaption>Ảnh {stem}</figcaption></figure>")


def sketch(site):
    pts = positions(site)
    xy = {k: np.array([p[0], -p[1]]) for k, p in pts.items()}
    arr = np.array(list(xy.values()))
    lo, hi = arr.min(0), arr.max(0)
    span = max((hi - lo)[0], (hi - lo)[1] * 1.4)
    pad = span * 0.09
    u = span / 100.0
    out = [f'<svg viewBox="{lo[0]-pad:.1f} {lo[1]-pad:.1f} {hi[0]-lo[0]+2*pad:.1f} {hi[1]-lo[1]+2*pad:.1f}">']
    labels = []
    for edge in SITES[site]["edges"].split():
        a, b = edge.split("-")
        p, q = xy[a], xy[b]
        length = float(np.linalg.norm(p - q))
        cam = a == "M"
        style = (f'stroke="#c00" stroke-width="{0.35*u:.2f}" stroke-dasharray="{1.6*u:.2f},{u:.2f}"'
                 if cam else f'stroke="#000" stroke-width="{0.25*u:.2f}"')
        out.append(f'<line x1="{p[0]:.1f}" y1="{p[1]:.1f}" x2="{q[0]:.1f}" y2="{q[1]:.1f}" {style}/>')
        m = p + (q - p) * (0.45 if cam else 0.5)
        text = f"~{int(round(length))}"
        labels.append(f'<text x="{m[0]:.1f}" y="{m[1]:.1f}" font-size="{2.3*u:.2f}" text-anchor="middle" '
                      f'fill="{"#c00" if cam else "#000"}" stroke="#fff" stroke-width="{0.8*u:.2f}" '
                      f'paint-order="stroke">{text}</text>')
    out += labels
    for k, p in xy.items():
        fill = {"M": "#c00", "P": "#fff"}.get(k, "#ffe600")
        out.append(f'<circle cx="{p[0]:.1f}" cy="{p[1]:.1f}" r="{2.6*u:.2f}" fill="{fill}" stroke="#000" '
                   f'stroke-width="{0.25*u:.2f}"/>')
        out.append(f'<text x="{p[0]:.1f}" y="{p[1]+1.1*u:.2f}" font-size="{3.1*u:.2f}" font-weight="bold" '
                   f'text-anchor="middle" fill="{"#fff" if k == "M" else "#000"}">{k}</text>')
    out.append(f'<text x="{hi[0]+pad*0.4:.1f}" y="{lo[1]-pad*0.2:.1f}" font-size="{3*u:.2f}" '
               f'text-anchor="middle">Bắc ↑</text></svg>')
    return "".join(out)


def tables(site):
    pts = positions(site)
    rows = []
    for n, edge in enumerate(SITES[site]["edges"].split(), 1):
        a, b = edge.split("-")
        length = float(np.linalg.norm(pts[a] - pts[b]))
        note = "dài hơn thước: chia đoạn" if length > 50 else ""
        rows.append(f"<tr><td>{n}</td><td><b>{a} – {b}</b></td><td>~{int(round(length))}</td>"
                    f"<td></td><td></td><td>{note}</td></tr>")
    tree_rows = []
    for k in SITES[site]["trees"]:
        done = "đã đo ở D6" if site == "D9" and k == "1" else ""
        tree_rows.append(f"<tr><td><b>{k}</b></td><td>{done}</td><td></td></tr>")
    return ("<table><tr><th>TT</th><th>Đoạn</th><th>Dài khoảng (m)</th><th>Lần 1 (m)</th>"
            "<th>Lần 2 (m)</th><th>Ghi chú</th></tr>" + "".join(rows) + "</table>"
            "<h2>Chu vi thân (quấn một vòng, ngang hông)</h2>"
            "<table><tr><th>Cây</th><th>Chu vi (m)</th><th>Ghi chú</th></tr>" + "".join(tree_rows) + "</table>")


HEIGHT = """<h2>Độ cao chỗ đứng</h2>
<table>
<tr><td>Thả thước thẳng từ mép sàn xuống đất (m):</td><td style="width:30%"></td></tr>
<tr><td>Máy cao hơn mép sàn đó (m):</td><td></td></tr>
<tr><td>Máy lùi vào trong so với mép (m):</td><td></td></tr>
<tr><td>Tầng / cửa sổ nào:</td><td></td></tr>
</table>"""

CHECK = """<h2>Kiểm trước khi rời chỗ</h2>
<ul>
<li>Đủ các đoạn, mỗi đoạn 2 lần</li>
<li>Hai lần lệch quá 0,20 m thì đo lại</li>
<li>Ghi số đọc thô từ vỏ cây, chưa cộng bán kính</li>
<li>Đoạn cắt qua hồ hoặc nhà: ghi X rồi báo lại</li>
<li>Chụp ảnh chỗ M và từng gốc cây</li>
<li>Chụp lại tờ phiếu này</li>
</ul>"""

CSS = """@page{size:A4;margin:9mm}
body{font-family:"Segoe UI",Arial,sans-serif;font-size:11.5px;color:#000;background:#fff;max-width:192mm;margin:0 auto}
h1{font-size:16px;margin:0 0 6px}h2{font-size:12.5px;margin:8px 0 4px}p{margin:3px 0}
section{break-after:page;margin-bottom:24px}
table{width:100%;border-collapse:collapse}td,th{border:1px solid #000;padding:2.5px 5px;height:17px;text-align:left}
svg{width:100%;max-height:105mm;border:1px solid #000}
figure{margin:5px 0;display:inline-block;width:49.5%;vertical-align:top}
figure.tall{width:32%}figure img{width:100%}figcaption{font-size:10px}
ul{list-style:none;padding:0;margin:0;columns:2}li{margin-bottom:3px;break-inside:avoid}li::before{content:"☐ "}"""

parts = [f'<!DOCTYPE html><html lang="vi"><head><meta charset="utf-8"><title>Phiếu đo thước</title><style>{CSS}</style></head><body>']
parts.append("""<section><h1>CẦN ĐO NHỮNG GÌ</h1>
<p>1. Các đoạn <b>cây – cây</b> (nét đen trên sơ đồ).</p>
<p>2. Chu vi thân từng cây.</p>
<p>3. Độ cao chỗ đứng (thả thước từ mép sàn).</p>
<p><b>Riêng D6:</b> thêm điểm <b>P</b> trên bờ. Từ cây 4 đi thẳng ra xa hồ khoảng 18 m, đánh dấu một vạch, rồi đo P đến cây 3, 4, 5.</p>
<p><b>Riêng C3:</b> thêm 3 đoạn từ <b>M</b> (điểm ngay dưới chỗ cầm máy) đến 3 cây. Đo lúc bãi xe vắng.</p>
<p>D6 và D9 <b>không đo từ chỗ đứng đến cây</b> vì vướng hồ. Vị trí máy lấy theo ghim bản đồ.</p>
<p><b>Đoạn kéo ngang mặt hồ:</b> hai người đứng trên bờ, cầm ngang ngực, kéo căng, không để thước chạm nước. Không trèo lên mép hồ.</p>
<h2>Đi theo thứ tự</h2>
<table><tr><th>Chỗ</th><th>Số đoạn</th><th>Tọa độ chỗ đứng (dán vào Google Maps)</th></tr>""")
for site, cfg in SITES.items():
    lat, lon = cams[site]
    parts.append(f"<tr><td>{site}</td><td>{len(cfg['edges'].split())}</td><td>{lat:.7f}, {lon:.7f}</td></tr>")
parts.append("""</table>
<p>Cây <b>1</b> ở D9 chính là cây <b>1</b> của D6.</p>
<p>Số "~" trên sơ đồ chỉ để nhận đúng cây (tính từ ghim bản đồ). <b>Đừng chép vào ô đo.</b></p>
<p>Cẩn thận khi thả thước từ trên cao: không nhoài người, không để ai đứng bên dưới.</p></section>""")

for site in SITES:
    parts.append(f"<section><h1>{site} — roadmap</h1>{sketch(site)}")
    parts.append("<h2>Nhận cây trên ảnh</h2>" + "".join(photo(site, s) for s in SITES[site]["photos"]) + "</section>")
    parts.append(f"<section><h1>{site} — phiếu ghi</h1><p>Ngày, giờ: ........................</p>"
                 f"{tables(site)}{HEIGHT}{CHECK}</section>")

parts.append("</body></html>")
(HERE / "phieu_do.html").write_text("".join(parts), encoding="utf-8")
print("OK", (HERE / "phieu_do.html").stat().st_size)
