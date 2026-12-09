"""Chấm bản FP32 đầy đủ trên 8 ảnh và so tỷ lệ độ sâu với p24_late."""
import csv
import math
from pathlib import Path

import numpy as np

import cham_8_anh as c

HERE = Path(__file__).resolve().parent
c.v.init_worker()
pp = c.v.pp
full = c.load_depth(HERE / "ket_qua_colab" / "day_du.zip")
late = c.load_depth(HERE / "ket_qua_colab" / "p24_late.zip")
print("day_du: bien the %s, loi %s, so anh %d" % (full["variant"], full["errors"], len(full["rows"])))
zf = {r["key"]: np.array(r["z"]) for r in full["rows"]}
zl = {r["key"]: np.array(r["z"]) for r in late["rows"]}
errs, ratio, dev = [], [], []
for it in c.items_from_configs():
    s, d = it["stem"], it["ref"]
    f, (w, h) = d["focal_px"], d["image_size_wh"]
    cam = np.array([it["target"][0], it["target"][1], d["H"]])
    ideal = np.array([np.linalg.norm(np.array(m["enu_m"]) - cam)
                      / math.sqrt(1 + ((m["pixel_uv"][0] - w / 2) / f) ** 2 + ((m["pixel_uv"][1] - h / 2) / f) ** 2)
                      for m in d["landmarks"]])
    e = float(np.linalg.norm(np.asarray(pp.w1(pp.bo_gt(d), zf[s].tolist())["xy"]) - it["target"]))
    x = np.log(zf[s] / ideal)
    x -= x.mean()
    y = np.log(zl[s] / zf[s])
    y -= y.mean()
    errs.append(e)
    ratio.append(float(np.sqrt(np.mean(x ** 2))))
    dev.append(y)
    print("%s vt%d | FP32 day du %.2f m | ty le %.1f%% | B C 1: %s | 24 muon so FP32: %s" % (
        s[-6:], it["pos"], e, 100 * ratio[-1], " ".join("%+.1f" % t for t in 100 * x),
        " ".join("%+.1f" % t for t in 100 * y)))
print("ca 8: TB %.2f TV %.2f max %.2f | ty le TV %.1f%% | 24 muon lech FP32 (sigma) %.4f" % (
    np.mean(errs), np.median(errs), max(errs), 100 * np.median(ratio),
    np.sqrt(sum((t ** 2).sum() for t in dev) / (2 * len(dev)))))
table = (HERE.parent / "bang_so_chot_0712.md").read_text(encoding="utf-8")
print("\n15 anh cu, cac anh dung cay 6-7 (cot: anh | cum | PnP-H0 | FP32 | de xuat Pi | de xuat x86 | u_c):")
for line in table.splitlines():
    if any(k in line for k in ("121101", "121124", "121127")):
        print("  ", line)
