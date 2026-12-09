"""Soát đầu vào 4 ảnh D9 của tập cũ trước khi quyết đưa vào bài. KHÔNG chạy bộ giải, KHÔNG xem sai số.

Chạy: py -3.9 -B soat_4_anh_d9.py
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
PROC = HERE.parent
ROOT = PROC.parents[3]
sys.path.insert(0, str(PROC / "anh_moi_reno5"))
import mo_w1 as m  # noqa: E402

v = m.v
v.init_worker()
trees, cams, _ = v.load_2023_catalog()
pins = json.loads((PROC / "bo_120_2023" / "ghim_bo_sung.json").read_text(encoding="utf-8"))
trees["D9_D"] = {"gps_2023": tuple(np.mean(pins["D9_4"], axis=0))}
print("ghim camera D9 dang dung cho 120 bo:", [round(x, 6) for x in cams["D9"]])
cam_old = (21.003883, 105.84375)
print("ghim trong nhan 4 anh cu lech ghim do: %.1f m" % np.linalg.norm(v.enu(cam_old[0], cam_old[1], cams["D9"][0], cams["D9"][1])[:2]))

data = json.loads((PROC / "goi_pnp_p3p" / "dau_vao" / "dau_vao.json").read_text(encoding="utf-8"))["bo"]
new4 = [it for it in data["S2"] if it["stem"].startswith("d9_")]
ref3 = [it for it in data["S3"] if it["stem"] in ("IMG20261021165213", "IMG20261021165232", "IMG_3645", "IMG_3646")]


def physical(gps):
    names = [n for n in trees if n.startswith("D9_") or n == "D6_1"]
    best = min(names, key=lambda n: np.linalg.norm(v.enu(gps[0], gps[1], *trees[n]["gps_2023"])[:2]))
    return best, float(np.linalg.norm(v.enu(gps[0], gps[1], *trees[best]["gps_2023"])[:2]))


def angle_check(it):
    """So góc ngang giữa các cây trên ảnh với góc nhìn từ ghim camera. Cho phép một hướng nhìn chung bất kỳ."""
    ref = it["ref"]
    f, w = float(ref["focal_px"]), ref["image_size_wh"][0]
    seen, geo, names = [], [], []
    for lm in ref["landmarks"]:
        name, _ = physical(lm["gps"])
        e, n_ = v.enu(*trees[name]["gps_2023"], cams["D9"][0], cams["D9"][1])[:2]
        geo.append(math.atan2(e, n_))
        seen.append(math.atan((lm["pixel_uv"][0] - w / 2) / f))
        names.append(name)
    seen, geo = np.array(seen), np.unwrap(np.array(geo))
    diff = np.degrees(geo - seen)
    diff -= diff.mean()
    span = np.degrees(seen.max() - seen.min())
    span_geo = np.degrees(geo.max() - geo.min())
    return names, float(np.sqrt(np.mean(diff ** 2))), span, span_geo


def exif_of(stem):
    for p in list((ROOT / "data" / "d9").glob(stem + ".*")) + list((ROOT / "data" / "data d6 d9" / "F1.8").glob(stem + ".*")):
        if p.suffix.lower() == ".jpg":
            im = Image.open(p)
            ex = im.getexif()
            sub = ex.get_ifd(0x8769)
            return im.size, ex.get(272), sub.get(41989)
    return None, None, None


print("\nanh | so moc | goc nhin tu anh / tu ghim (do) | lech goc RMS (do) | tieu cu (px) | cao (m) | may, tieu cu 35mm")
for tag, group in (("-- 4 anh D9 cu", new4), ("-- doi chung: 4 anh D9 dang co trong bai", ref3)):
    print(tag)
    for it in group:
        names, rms, span, span_geo = angle_check(it)
        size, model, f35 = exif_of(it["stem"])
        print("%-18s %d  %5.1f / %5.1f  %5.2f   %7.0f  %5.2f   %s %s %s" % (
            it["stem"], len(names), span, span_geo, rms, it["ref"]["focal_px"], it["ref"]["H"], model, f35, size))
        if tag.startswith("-- 4"):
            print("      cay:", names, "| nguon do sau da luu:", sorted(it["nguon"]))

print("\nban do do sau FP32 day du da luu (buoc1\\ban_do\\day_du):")
base = ROOT / "tmp" / "do_sai_so_do_sau" / "buoc1" / "ban_do"
for it in new4:
    print("  %-14s" % it["stem"], {d.name: (d / (it["stem"] + ".npz")).exists() for d in base.iterdir() if d.is_dir()})
