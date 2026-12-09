"""Liệt kê và vẽ bộ ba mốc của 15 ảnh (S3) cạnh mọi cây đã đánh dấu. Chỉ đọc dữ liệu, không chạy bộ giải.

Chạy: py -3.9 -B xem_bo_moc.py
"""
import ctypes
import json
import os
import sys
from pathlib import Path

import numpy as np
import pillow_heif
from PIL import Image, ImageDraw, ImageFont, ImageOps

HERE = Path(__file__).resolve().parent
PROC = HERE.parent
ROOT = PROC.parents[3]
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x00004000)
pillow_heif.register_heif_opener()
sys.path.insert(0, str(PROC / "anh_moi_reno5"))
import mo_w1 as m  # noqa: E402

v = m.v
v.init_worker()
trees, cams, _ = v.load_2023_catalog()
for key, pins in json.loads((PROC / "bo_120_2023" / "ghim_bo_sung.json").read_text(encoding="utf-8")).items():
    name = {"D9_4": "D9_D", "C3_3": "C3_3"}[key]
    mean = tuple(float(x) for x in np.mean(pins, axis=0))
    trees[name] = {"gps_2023": mean, "gps_raw_mean": mean, "u_pin_m": 0.4, "sigma_tree_m": 0.4, "label": "", "year_adjusted": False}


def short(name):
    """D6_3 -> 3, D9_A -> 1, C3_2 -> 2."""
    k = name.split("_")[1]
    return str("ABCD".index(k) + 1) if k in "ABCD" else k


def ids_of(raw, site):
    if site == "C3":
        return ["C3_" + lm["id"].split("_")[1] for lm in raw["ref"]["landmarks"]]
    return v.prepare_items_2023([raw], trees, cams)[0]["physical_ids"]


src = Path(os.environ["USERPROFILE"]) / "Downloads" / "dau_vao_P3P_R_120_bo_20261203.json"
all120 = json.loads(src.read_text(encoding="utf-8"))["bo"]["P3P_R_120"]
s3 = json.loads((PROC / "goi_pnp_p3p" / "dau_vao" / "dau_vao.json").read_text(encoding="utf-8"))["bo"]["S3"]

images = []
for it in s3:
    stem = it["stem"]
    site = "D6" if stem.startswith("IMG20261023") else "C3" if stem in ("IMG_3924", "IMG_3925") else "D9"
    marked = {}
    for other in all120:
        if other["key"].split("__")[0] != stem:
            continue
        for name, lm in zip(ids_of(other, site), other["ref"]["landmarks"]):
            marked[name] = lm["pixel_uv"]
    chosen = {}
    for lm in it["ref"]["landmarks"]:
        uv = np.array(lm["pixel_uv"])
        name = min(marked, key=lambda n: np.linalg.norm(np.array(marked[n]) - uv))
        dist = float(np.linalg.norm(np.array(marked[name]) - uv))
        assert dist < 0.06 * it["ref"]["image_size_wh"][0], (stem, lm["id"], dist)
        chosen[name] = list(uv)
    assert len(chosen) == 3, (stem, chosen)
    images.append({"stem": stem, "site": site, "marked": marked, "chosen": chosen, "wh": it["ref"]["image_size_wh"]})

order = {"D6": 0, "D9": 1, "C3": 2}
images.sort(key=lambda d: (order[d["site"]], d["stem"]))
# Trong ảnh D9, cây ngoài cùng bên phải là cây 1 của khu D6; khu D9 gọi nó là cây 5.
for d in images:
    if d["site"] == "D9":
        for key in ("marked", "chosen"):
            d[key] = {("D9_5" if k == "D6_1" else k): val for k, val in d[key].items()}

print("anh | khu | cay danh dau (trai -> phai) | bo 3 duoc dung | vi tri trong day")
for n, d in enumerate(images, 1):
    seq = sorted(d["marked"], key=lambda k: d["marked"][k][0])
    pick = [k for k in seq if k in d["chosen"]]
    d["n"], d["seq"], d["pick"] = n, seq, pick
    print("%2d %-18s %s | %s | %s | %s" % (n, d["stem"], d["site"], " ".join(map(short, seq)), "-".join(map(short, pick)),
                                           ",".join(str(seq.index(k) + 1) for k in pick)))

print("\nThu tu uu tien theo khu (chon = 3 cay dung dau trong so cay danh dau):")
for site in ("D6", "D9", "C3"):
    sub = [d for d in images if d["site"] == site]
    names = sorted({k for d in sub for k in d["marked"]})
    beats = {a: set() for a in names}
    for d in sub:
        for a in d["chosen"]:
            for b in d["marked"]:
                if b not in d["chosen"]:
                    beats[a].add(b)
    left, out = set(names), []
    while left:
        free = sorted(a for a in left if not any(a in beats[b] for b in left))
        if not free:
            break
        out.append(free)
        left -= set(free)
    conflicts = sorted({(short(a), short(b)) for a in names for b in beats[a] if a in beats[b] and a < b})
    print(" ", site, "bac:", [[short(a) for a in g] for g in out], "| mau thuan:", conflicts, "| ket:", sorted(map(short, left)))
    for d in sub:
        pass

# ---------------- bang anh
files = {}
for base in (ROOT / "data" / "data d6 d9" / "F1.8", ROOT / "data" / "Datasheet"):
    for p in base.iterdir():
        if p.suffix.lower() in (".jpg", ".heic"):
            files.setdefault(p.stem, p)
font = ImageFont.truetype("arialbd.ttf", 26)
small = ImageFont.truetype("arial.ttf", 22)
W, H = 760, 400
cells = []
for d in images:
    im = ImageOps.exif_transpose(Image.open(files[d["stem"]])).convert("RGB")
    assert list(im.size) == list(d["wh"]), (d["stem"], im.size, d["wh"])
    pts = np.array(list(d["marked"].values()), float)
    x0, y0 = pts.min(0)
    x1, y1 = pts.max(0)
    cw = max((x1 - x0) * 1.25, im.width * 0.45)
    ch = cw * (H - 40) / W
    if ch > im.height:
        ch, cw = im.height, im.height * W / (H - 40)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2 - ch * 0.08
    left = min(max(cx - cw / 2, 0), im.width - cw)
    top = min(max(cy - ch / 2, 0), im.height - ch)
    crop = im.crop((int(left), int(top), int(left + cw), int(top + ch))).resize((W, H - 40), Image.LANCZOS)
    cell = Image.new("RGB", (W, H), "white")
    cell.paste(crop, (0, 40))
    g = ImageDraw.Draw(cell)
    g.text((8, 6), "%d. %s - %s: dùng cây %s" % (d["n"], d["site"], d["stem"], ", ".join(map(short, d["pick"]))), fill="black", font=small)
    s = W / cw
    for name, uv in d["marked"].items():
        used = name in d["chosen"]
        u, w_ = d["chosen"].get(name, uv)
        px, py = (u - left) * s, (w_ - top) * s + 40
        g.ellipse((px - 7, py - 7, px + 7, py + 7), fill=(220, 30, 30) if used else None, outline="white", width=3)
        ty = max(py - 52, 44)
        g.rectangle((px - 16, ty, px + 16, ty + 32), fill=(220, 30, 30) if used else (235, 235, 235))
        g.text((px, ty + 16), short(name), fill="white" if used else "black", font=font, anchor="mm")
    cells.append(cell)

for k, (a, b) in enumerate(((0, 9), (9, 15)), 1):
    part = cells[a:b]
    rows = (len(part) + 2) // 3
    sheet = Image.new("RGB", (3 * W + 20, rows * H + (rows - 1) * 10), (90, 90, 90))
    for i, c in enumerate(part):
        sheet.paste(c, ((i % 3) * (W + 10), (i // 3) * (H + 10)))
    name = "bo_moc_15_anh_%d_%s.jpg" % (k, "D6" if k == 1 else "D9_C3")
    sheet.save(HERE / name, quality=88)
    print("da luu", name)
