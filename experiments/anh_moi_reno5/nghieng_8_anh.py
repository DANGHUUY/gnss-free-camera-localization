"""NGOÀI quy tắc đã chốt: phép xoay giả lập như nghieng_0712\\nghieng.py, áp cho 8 ảnh mới (độ sâu giữ nguyên)."""
import math
from pathlib import Path

import numpy as np

import cham_8_anh as c

HERE = Path(__file__).resolve().parent
c.v.init_worker()
pp = c.v.pp
z = {r["key"]: r["z"] for r in c.load_depth(HERE / "ket_qua_colab" / "p24_late.zip")["rows"]}
items = c.items_from_configs()


def rotate(d, deg):
    cs, sn = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    w, h = d["image_size_wh"]
    out = dict(d, landmarks=[])
    for m in d["landmarks"]:
        x, y = m["pixel_uv"][0] - w / 2, m["pixel_uv"][1] - h / 2
        out["landmarks"].append(dict(m, pixel_uv=[w / 2 + cs * x - sn * y, h / 2 + sn * x + cs * y]))
    return out


methods = {"De xuat": lambda d, s: pp.w1(d, z[s]), "W1 hang": lambda d, s: pp.w1(d, [1.0, 1.0, 1.0]),
           "PnP-H0": lambda d, s: pp.pnp_h(d, roll_tu_do=False), "PnP-Hr": lambda d, s: pp.pnp_h(d, roll_tu_do=True)}
for angle in (0, 1, 2, 3, 5, 8, 10):
    errs = {n: [] for n in methods}
    for sign in ([1] if angle == 0 else [1, -1]):
        for it in items:
            d = rotate(pp.bo_gt(it["ref"]), sign * angle)
            for n, fn in methods.items():
                errs[n].append(float(np.linalg.norm(np.asarray(fn(d, it["stem"])["xy"]) - it["target"])))
    print("roll %2d | " % angle + " | ".join("%s %.2f/%.2f" % (n, np.mean(e), np.median(e)) for n, e in errs.items()),
          flush=True)
