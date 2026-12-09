# -*- coding: utf-8 -*-
"""Ve hai bo diem cham goc cay len 7 anh d6 de nguoi dung kiem. Chay: py -3.9 -I -B ve_hai_bo_diem.py <tep_ngoai.json>"""
import sys, json, math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps
HERE = Path(__file__).resolve().parent
T = HERE.parents[1]
ROOT = HERE.parents[3]
RA = ROOT / "bài báo" / "paper-workspace" / "output" / "processing" / "kiem_diem_cham_d6"
RA.mkdir(parents=True, exist_ok=True)
ta = json.loads((T / "chon_bo_cay" / "dau_vao_chon.json").read_text(encoding="utf-8"))["anh"]
ngoai = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))["bo"]["P3P_R_120"]
V2 = {("d6 (2).jpg", "tree_7"): (7815.0, 4325.0)}
DO, XANH, VANG = (255, 40, 40), (0, 230, 255), (255, 230, 0)
g = lambda v: (round(v[0], 6), round(v[1], 6))
anh_ngoai = {}
for it in ngoai:
    d = anh_ngoai.setdefault(it["stem"], {})
    for l in it["ref"]["landmarks"]:
        d[g(l["gps"])] = (float(l["pixel_uv"][0]), float(l["pixel_uv"][1]))
F = lambda s: ImageFont.truetype(r"C:\Windows\Fonts\arial.ttf", s)

def dau(dr, x, y, mau, r=14):
    # chu thap ho giua de van nhin thay goc cay
    for w, c in ((5, (0, 0, 0)), (2, mau)):
        dr.line([(x - r, y), (x - 4, y)], fill=c, width=w); dr.line([(x + 4, y), (x + r, y)], fill=c, width=w)
        dr.line([(x, y - r), (x, y - 4)], fill=c, width=w); dr.line([(x, y + 4), (x, y + r)], fill=c, width=w)

tep = []
for stem, mm in sorted(anh_ngoai.items()):
    ung = []
    for n, a in ta.items():
        m = {g(x["gps"]): x for x in a["moc"]}
        if set(m) == set(mm):
            ung.append((sum(math.dist(m[q]["pixel_uv"], mm[q]) for q in mm), n, a, m))
    if not ung: continue
    _, n, a, m = min(ung, key=lambda z: z[0])
    khac = sorted((m[q]["id"], tuple(map(float, m[q]["pixel_uv"])), mm[q]) for q in mm if math.dist(m[q]["pixel_uv"], mm[q]) > 0.05)
    if not khac: continue
    im = ImageOps.exif_transpose(Image.open(a["duong_dan"])).convert("RGB")
    assert list(im.size) == list(a["kich_thuoc_wh"]), (n, im.size, a["kich_thuoc_wh"])
    W, H = im.size
    O = 480; RONG = O * 2 + 30
    toan = im.resize((RONG, round(H * RONG / W)), Image.LANCZOS); s = RONG / W
    cao = 90 + toan.height + len(khac) * (O + 70) + 10
    nen = Image.new("RGB", (RONG, cao), (25, 25, 25)); dr = ImageDraw.Draw(nen)
    ten = n.replace(".jpg", "")
    dr.text((10, 8), "Ảnh %s  (%s)" % (ten, stem), font=F(28), fill=(255, 255, 255))
    dr.text((10, 50), "ĐỎ = điểm của ta", font=F(22), fill=DO)
    dr.text((260, 50), "XANH = tệp 120 bộ", font=F(22), fill=XANH)
    if any((n, i) in V2 for i, _, _ in khac): dr.text((520, 50), "VÀNG = bản sửa 29/11", font=F(22), fill=VANG)
    nen.paste(toan, (0, 90))
    for i, p, q in khac:
        x, y = p[0] * s, p[1] * s + 90
        dr.rectangle([x - 16, y - 16, x + 16, y + 16], outline=VANG, width=2)
        dr.text((x - 28, y - 42), "cây " + i.split("_")[1], font=F(20), fill=VANG, stroke_width=2, stroke_fill=(0, 0, 0))
    top = 90 + toan.height
    for i, p, q in khac:
        diem = [(p, DO), (q, XANH)] + ([(V2[(n, i)], VANG)] if (n, i) in V2 else [])
        cx = sum(d[0][0] for d in diem) / len(diem); cy = sum(d[0][1] for d in diem) / len(diem)
        lon = max(math.dist(d[0], (cx, cy)) for d in diem)
        canh = int(max(160 * W / 4096, lon * 5))
        x0, y0 = int(cx - canh / 2), int(cy - canh / 2)
        o = im.crop((x0, y0, x0 + canh, y0 + canh)).resize((O, O), Image.BICUBIC)
        o = o.point([round(255 * (v / 255) ** 0.75) for v in range(256)] * 3)   # lam sang nhe vung toi
        o2 = o.copy(); d2 = ImageDraw.Draw(o2)
        for pt, mau in diem:
            dau(d2, (pt[0] - x0) * O / canh, (pt[1] - y0) * O / canh, mau, 22)
        dr.text((10, top + 8), "Cây %s:  đỏ (%g, %g)   xanh (%g, %g)   lệch %.0f px" % (i.split("_")[1], p[0], p[1], q[0], q[1], math.dist(p, q)), font=F(22), fill=(255, 255, 255))
        dr.text((10, top + 38), "trái: ảnh gốc phóng to  |  phải: cùng vùng, có điểm chấm", font=F(18), fill=(170, 170, 170))
        nen.paste(o, (0, top + 66)); nen.paste(o2, (O + 30, top + 66))
        top += O + 70
    ra = RA / ("%s.png" % ten.replace(" ", "").replace("(", "_").replace(")", ""))
    nen.save(ra); tep.append(ra.name)
    print(ra.name, nen.size, [(i, round(math.dist(p, q))) for i, p, q in khac])
print(len(tep), "hinh ->", RA)
