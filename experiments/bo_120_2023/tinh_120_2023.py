"""Mọi bộ ba cây (tệp 120 bộ) theo tọa độ ghim 2023. Chỉ chạy bộ giải, dùng độ sâu đã lưu ngày 03/12.

Chạy: py -3.9 -B tinh_120_2023.py   (từ bất kỳ đâu)
Bộ có cây chưa ghim 2023 (D9 tree_4, C3 tree_3) bị bỏ, đếm và in ra.
"""
import ctypes
import json
import math
import os
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PROC = HERE.parent
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x00004000)
sys.path.insert(0, str(PROC / "anh_moi_reno5"))
import mo_w1 as m  # noqa: E402

v = m.v
v.init_worker()
trees, cams, _ = v.load_2023_catalog()
# Cây ghim bổ sung 08/12 (D9 cây 4 = D9_D; C3 cây 3 = C3_3). Cây C3 1, 2, 4 giữ ghim cũ.
for key, pins in json.loads((HERE / "ghim_bo_sung.json").read_text(encoding="utf-8")).items():
    name = {"D9_4": "D9_D", "C3_3": "C3_3"}[key]
    mean = tuple(float(x) for x in np.mean(pins, axis=0))
    spread = [v.enu(p[0], p[1], mean[0], mean[1])[:2] for p in pins]
    u_pin = float(np.hypot(*np.std(spread, axis=0, ddof=1)))
    trees[name] = {"gps_2023": mean, "gps_raw_mean": mean, "u_pin_m": u_pin, "sigma_tree_m": u_pin,
                   "label": "[MEASURED u_pin]", "year_adjusted": False}
    print("ghim bo sung %s: %.7f, %.7f  n=%d  u_pin %.2f m" % (name, mean[0], mean[1], len(pins), u_pin))
SRC = Path(os.environ["USERPROFILE"]) / "Downloads" / "dau_vao_P3P_R_120_bo_20261203.json"
OLD = PROC.parents[3] / "tmp" / "do_sai_so_do_sau" / "p3p_120" / "doi_chieu_ngoai" / "ket_qua_w1_120.json"
data = json.loads(SRC.read_text(encoding="utf-8"))["bo"]["P3P_R_120"]
old = {r["key"]: r for r in json.loads(OLD.read_text(encoding="utf-8"))}
NAMES = ("W1_day_du", "W1_de_xuat", "W1_hang", "W1_bo_do_sau", "PnP_H0")


def err(xy, target):
    return math.hypot(xy[0] - target[0], xy[1] - target[1])


def solve_all(item, z_full, z_late):
    d = v.pp.bo_gt(item["ref"])
    t = item["target_xy"]
    out = {"W1_day_du": err(v.pp.w1(d, z_full)["xy"], t), "W1_de_xuat": err(v.pp.w1(d, z_late)["xy"], t),
           "W1_hang": err(v.pp.w1(d, [1.0] * 3)["xy"], t), "W1_bo_do_sau": err(m.solve(d, z_late, 0.0, False)[0], t),
           "PnP_H0": err(v.pp.pnp_h(d, roll_tu_do=False)["xy"], t)}
    return out


def prepare_c3(raw):
    """Như v.prepare_items_2023 cho cụm C3, nhưng nhận cả cây 3 (hàm gốc chỉ biết cây 1, 2, 4)."""
    ref = json.loads(json.dumps(raw["ref"]))
    ids = []
    for lm in ref["landmarks"]:
        name = "C3_" + lm["id"].split("_")[1]
        lat, lon = trees[name]["gps_2023"]
        assert np.linalg.norm(v.enu(lat, lon, lm["gps"][0], lm["gps"][1])[:2]) < 3.0, name
        lm["gps"] = [lat, lon, lm["gps"][2]]
        ids.append(name)
    lat0, lon0, alt0 = ref["landmarks"][0]["gps"]
    for lm in ref["landmarks"]:
        lm["enu_m"] = v.enu(lm["gps"][0], lm["gps"][1], lat0, lon0, lm["gps"][2], alt0).tolist()
    target = v.enu(cams["C3"][0], cams["C3"][1], lat0, lon0)[:2].tolist()
    ref["gt_xy"] = target
    return {"stem": raw["stem"], "ref": ref, "cluster": "C3", "target_xy": target, "physical_ids": ids}


rows, skipped = [], []
for it in data:
    o = old[it["key"]]
    want = "D6" if o["anh"].startswith("d6") else "C3" if o["anh"] in ("IMG_3924.HEIC", "IMG_3925.HEIC") else "D9"
    raw = {"stem": it["key"], "ref": it["ref"]}
    try:
        item = prepare_c3(raw) if want == "C3" else v.prepare_items_2023([raw], trees, cams)[0]
    except RuntimeError:
        skipped.append((o["anh"], it["key"]))
        continue
    assert item["cluster"] == want, (it["key"], item["cluster"])
    r = solve_all(item, o["z"]["day_du"], o["z"]["p24_late"])
    r.update(key=it["key"], anh=o["anh"], cum=item["cluster"], cay=sorted(item["physical_ids"]))
    r["cu"] = {"W1_day_du": o["W1_day_du"], "W1_de_xuat": o["W1_p24_late"], "W1_hang": o["W1_hang"], "PnP_H0": o["PnP_H0"]}
    rows.append(r)

images = sorted({r["anh"] for r in rows})
print("tinh duoc %d bo / %d; bo qua %d bo; so anh %d" % (len(rows), len(data), len(skipped), len(images)))
print("so bo moi anh:", {a: sum(r["anh"] == a for r in rows) for a in images})


def tv(a):
    return "%.2f / %.2f" % (np.mean(a), np.median(a))


print("\n== Gop cac bo (TB / TV, m) | so bo > 20 m | cung cac bo nay theo toa do CU")
for n in NAMES:
    a = [r[n] for r in rows]
    prev = [r["cu"][n] for r in rows if n in r["cu"] and r["cu"][n] is not None]
    print("  %-13s %-14s | %2d | %s" % (n, tv(a), sum(x > 20 for x in a), tv(prev) if prev else "-"))

per = {n: np.array([np.mean([r[n] for r in rows if r["anh"] == a]) for a in images]) for n in NAMES}
print("\n== Trung binh theo anh truoc, roi tong hop %d anh (TB / TV, m)" % len(images))
for n in NAMES:
    print("  %-13s %s" % (n, tv(per[n])))

rng = np.random.default_rng(20261208)
picks = rng.integers(0, len(images), (10000, len(images)))
print("\n== Hieu theo cap (am = ve dau tot hon), TB theo anh, khoang 95% lay lai mau theo anh")
for a, b in (("W1_de_xuat", "W1_hang"), ("W1_de_xuat", "PnP_H0"), ("W1_de_xuat", "W1_bo_do_sau"), ("W1_day_du", "PnP_H0"),
             ("W1_day_du", "W1_hang")):
    d = per[a] - per[b]
    lo, hi = np.percentile(d[picks].mean(axis=1), [2.5, 97.5])
    print("  %-11s - %-13s %+6.2f [%+6.2f; %+6.2f]  thap hon o %d/%d anh" % (a, b, d.mean(), lo, hi, int((d < 0).sum()), len(d)))

print("\n== Theo cum (TB gop, m)")
for c in ("D6", "D9", "C3"):
    sub = [r for r in rows if r["cum"] == c]
    print("  %s n=%2d  " % (c, len(sub)) + "  ".join("%s %.2f" % (n, np.mean([r[n] for r in sub])) for n in NAMES))

# Kiem: 15 bo theo anh (S3) tinh bang cung ma phai khop so da chot, va khop cac bo trung cay trong tep 120 bo
raw = json.loads((PROC / "goi_pnp_p3p" / "dau_vao" / "dau_vao.json").read_text(encoding="utf-8"))["bo"]["S3"]
s3 = v.prepare_items_2023(raw, trees, cams)
a3 = [solve_all(it, it["nguon"]["day_du"]["z"], it["nguon"]["p24_late"]["z"]) for it in s3]
print("\n== KIEM 15 bo theo anh: " + "  ".join("%s %s" % (n, tv([r[n] for r in a3])) for n in NAMES))
diffs = []
for it, r3 in zip(s3, a3):
    stem = it["stem"].lower()
    for r in rows:
        if Path(r["anh"]).stem.lower() == stem.lower() and r["cay"] == sorted(it["physical_ids"]):
            diffs.append(abs(r["PnP_H0"] - r3["PnP_H0"]))
print("   khop voi tep 120 bo: %d bo, lech sai so PnP-H0 trung vi %.3f m, lon nhat %.3f m" % (
    len(diffs), np.median(diffs) if diffs else float("nan"), max(diffs) if diffs else float("nan")))

(HERE / "ket_qua_120_2023.json").write_text(json.dumps({"rows": rows, "bo_qua": skipped}, indent=1), encoding="utf-8")
