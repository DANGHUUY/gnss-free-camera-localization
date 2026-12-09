"""P3P và hai biến thể PnP trên cả 120 bộ ba, tọa độ ghim 2023. Dùng cùng khâu chuẩn bị với tinh_120_2023.py.

Chạy: py -3.9 -B tinh_p3p_120.py
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
# lấy phần chuẩn bị (bản đồ cây, prepare_c3, đọc dữ liệu), không chạy lại phần tính của tệp gốc
source = (HERE / "tinh_120_2023.py").read_text(encoding="utf-8")
exec(compile(source.split("rows, skipped = [], []")[0], "chuan_bi", "exec"))

sys.path.append(str(PROC.parents[3] / "tmp" / "do_sai_so_do_sau" / "iphone11_0612" / "colab"))
import pnp_roll_mem as rs  # noqa: E402

base = {r["key"]: r for r in json.loads((HERE / "ket_qua_120_2023.json").read_text(encoding="utf-8"))["rows"]}


def e_of(res, t):
    if res is None or res.get("xy") is None:
        return float("nan")
    return math.hypot(res["xy"][0] - t[0], res["xy"][1] - t[1])


rows = []
for it in data:
    o = old[it["key"]]
    want = "D6" if o["anh"].startswith("d6") else "C3" if o["anh"] in ("IMG_3924.HEIC", "IMG_3925.HEIC") else "D9"
    raw = {"stem": it["key"], "ref": it["ref"]}
    item = prepare_c3(raw) if want == "C3" else v.prepare_items_2023([raw], trees, cams)[0]
    d, t = v.pp.bo_gt(item["ref"]), item["target_xy"]
    r = {"key": it["key"], "anh": o["anh"],
         "PnP_roll_quy_doi": e_of(rs.pnp_rs(d, 0.008 * float(d["focal_px"])), t),
         "PnP_roll_tu_do": e_of(v.pp.pnp_h(d, roll_tu_do=True), t),
         "P3P": e_of(v.pp.p3p_r(d), t),
         "PnP_H0": e_of(v.pp.pnp_h(d, roll_tu_do=False), t)}
    assert abs(r["PnP_H0"] - base[it["key"]]["PnP_H0"]) < 0.01, it["key"]
    r["W1_de_xuat"] = base[it["key"]]["W1_de_xuat"]
    r["W1_hang"] = base[it["key"]]["W1_hang"]
    rows.append(r)

images = sorted({r["anh"] for r in rows})
rng = np.random.default_rng(20261208)
picks = rng.integers(0, len(images), (10000, len(images)))
print("%d bo, %d anh. Trung binh theo anh truoc: TB / TV (m) | de xuat - phuong phap [95%%] | so bo that bai" % (len(rows), len(images)))
for name in ("W1_de_xuat", "W1_hang", "PnP_H0", "PnP_roll_quy_doi", "PnP_roll_tu_do", "P3P"):
    per, diff = [], []
    for a in images:
        sub = [r for r in rows if r["anh"] == a and not math.isnan(r[name])]
        assert sub, (name, a)
        per.append(np.mean([r[name] for r in sub]))
        diff.append(np.mean([r["W1_de_xuat"] - r[name] for r in sub]))
    diff = np.array(diff)
    lo, hi = np.percentile(diff[picks].mean(axis=1), [2.5, 97.5])
    print("  %-17s %6.2f / %5.2f | %+7.2f [%+7.2f; %+6.2f] | %d" % (
        name, np.mean(per), np.median(per), diff.mean(), lo, hi, sum(math.isnan(r[name]) for r in rows)))
(HERE / "ket_qua_p3p_120.json").write_text(json.dumps(rows, indent=1), encoding="utf-8")
