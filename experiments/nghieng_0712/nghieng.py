"""Nghiêng ngang giả lập (xoay điểm ảnh quanh tâm), 15 ảnh, tọa độ 2023 và độ sâu Pi 5 (bảng chốt 07/12).
Độ sâu giữ nguyên khi xoay (không chạy lại Depth Pro).
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PROC = HERE.parent
sys.path.insert(0, str(PROC / "bang_bat_dinh_gum"))
import run_gum_monte_carlo_v2 as v  # noqa: E402

v.init_worker()
pp = v.pp
trees, cams, _ = v.load_2023_catalog()
raw = json.loads((PROC / "goi_pnp_p3p" / "dau_vao" / "dau_vao.json").read_text(encoding="utf-8"))
items = v.prepare_items_2023(raw["bo"]["S3"], trees, cams)
run = PROC / "DO_PI_24" / "ket_qua" / "20261207_145437" / "p24_late_vong1.json"
depth = {r["key"]: r["z"] for r in json.loads(run.read_text(encoding="utf-8"))["rows"]}


def rotate(d, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    w, h = d["image_size_wh"]
    out = dict(d, landmarks=[])
    for m in d["landmarks"]:
        x, y = m["pixel_uv"][0] - w / 2, m["pixel_uv"][1] - h / 2
        out["landmarks"].append(dict(m, pixel_uv=[w / 2 + c * x - s * y, h / 2 + s * x + c * y]))
    return out


METHODS = {"W1 Depth Pro": lambda d, it: pp.w1(d, depth[it["stem"]]),
           "W1 do sau hang": lambda d, it: pp.w1(d, [1.0, 1.0, 1.0]),
           "PnP-H0": lambda d, it: pp.pnp_h(d, roll_tu_do=False),
           "PnP-Hr": lambda d, it: pp.pnp_h(d, roll_tu_do=True)}
ANGLES = [0, 1, 2, 3, 5, 8, 10]
rows = []
for angle in ANGLES:
    for sign in ([1] if angle == 0 else [1, -1]):
        for it in items:
            d = rotate(pp.bo_gt(it["ref"]), sign * angle)
            for name, fn in METHODS.items():
                xy = fn(d, it)["xy"]
                err = None if xy is None else float(np.linalg.norm(np.asarray(xy) - np.asarray(it["target_xy"])))
                rows.append({"goc": angle, "dau": sign, "anh": it["stem"], "cum": it["cluster"], "pp": name, "e": err})
    (HERE / "ket_qua.json").write_text(json.dumps(rows), encoding="utf-8")
    line = []
    for name in METHODS:
        e = [r["e"] for r in rows if r["goc"] == angle and r["pp"] == name]
        ok = [x for x in e if x is not None]
        line.append("%s %.2f/%.2f%s" % (name, np.mean(ok), np.median(ok), "" if len(ok) == len(e) else " (mat %d)" % (len(e) - len(ok))))
    print("roll %2d do | " % angle + " | ".join(line), flush=True)
for angle in (0, 5):
    print("theo cum, roll", angle)
    for c in ("D6", "D9", "C3"):
        print("  ", c, " ".join("%s %.2f" % (n, np.mean([r["e"] for r in rows if r["goc"] == angle and r["pp"] == n
                                                        and r["cum"] == c and r["e"] is not None])) for n in METHODS))
