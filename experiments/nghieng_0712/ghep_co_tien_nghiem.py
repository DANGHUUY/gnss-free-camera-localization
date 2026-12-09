"""Ghép cây khi biết thêm vị trí sơ bộ (bán kính R): độ sâu còn giúp không?
Dùng lại các giả thuyết đã giải ngày 05/12 (nhãn xanh). Lọc theo khoảng cách tới vị trí tham chiếu = tiên nghiệm lý tưởng.
"""
import json
import math
from pathlib import Path

import numpy as np

R = Path(r"<PROJECT_ROOT>"
         r"\tmp\do_sai_so_do_sau\chay_lai_nhan_xanh_0512")
rd = lambda p: json.loads(p.read_text(encoding="utf-8"))
inputs = rd(R / "dau_vao_xanh.json")["bo"]
hyps = {a["key"]: a for a in rd(R / "kq_ghep.json")["kq"]}
# Ảnh không đổi nhãn dùng giả thuyết cũ (giống tong_hop.py)
H14 = R.parent / "huong_1_4"
for prefix, path in (("A|", H14 / "ket_qua_h2_co_h3" / "gia_thuyet.json"), ("B|", H14 / "colab_bo_b" / "ket_qua" / "kq.json")):
    for a in rd(path)["kq"]:
        hyps.setdefault(prefix + a["key"], a)
for bo, prefix in (("S3", "A|"), ("S4B", "B|")):
    items = inputs[bo]
    for radius in (None, 50.0, 30.0, 15.0):
        right = {"hinh hoc": 0, "p24_late": 0, "hang_so": 0}
        count = []
        for e in items:
            key = prefix + e["key"]
            ref = e["ref"]
            f = float(ref["focal_px"])
            w, h = ref["image_size_wh"]
            cand = [g for g in hyps[key]["gia_thuyet"] if radius is None or g["sai_m"] <= radius]
            count.append(len(cand))
            for name in right:
                if name == "hinh hoc":
                    score = lambda g: g["e_px"] ** 2
                else:
                    z = e["nguon"][name]["z"]
                    rz = np.array([z[i] * math.sqrt(1 + ((m["pixel_uv"][0] - w / 2) / f) ** 2
                                                    + ((m["pixel_uv"][1] - h / 2) / f) ** 2)
                                   for i, m in enumerate(ref["landmarks"])])
                    score = lambda g, rz=rz: g["e_px"] ** 2 + (float(np.std(np.log(np.array(g["r_du"]) / rz))) / 0.10) ** 2
                right[name] += bool(cand) and bool(min(cand, key=score)["dung"])
        print("bo %s | biet vi tri trong %-9s | so gia thuyet TV %3.0f | dung/15: %s" % (
            prefix[0], "khong biet" if radius is None else "%.0f m" % radius, np.median(count), right))
