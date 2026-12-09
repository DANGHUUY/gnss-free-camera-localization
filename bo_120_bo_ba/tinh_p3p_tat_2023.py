"""So P3P/PnP và tắt thành phần bộ giải, 15 ảnh bộ ba theo ảnh, tọa độ ghim 2023. Chỉ chạy bộ giải."""
import ctypes
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PROC = HERE.parent
ROOT = PROC.parents[3]
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x00004000)
sys.path.insert(0, str(PROC / "anh_moi_reno5"))
import mo_w1 as m  # noqa: E402

v = m.v
v.init_worker()
pp = v.pp
sys.path.append(str(ROOT / "tmp" / "do_sai_so_do_sau" / "iphone11_0612" / "colab"))
import pnp_roll_mem as rs  # noqa: E402

trees, cams, _ = v.load_2023_catalog()
raw = json.loads((PROC / "goi_pnp_p3p" / "dau_vao" / "dau_vao.json").read_text(encoding="utf-8"))["bo"]["S3"]
items = v.prepare_items_2023(raw, trees, cams)


def err(res, t):
    if res is None or res.get("xy") is None:
        return float("nan")
    return float(np.hypot(res["xy"][0] - t[0], res["xy"][1] - t[1]))


table = {}
for it in items:
    d, t = pp.bo_gt(it["ref"]), it["target_xy"]
    z = it["nguon"]["p24_late"]["z"]
    rows = {"W1_de_xuat": pp.w1(d, z), "W1_hang": pp.w1(d, [1.0] * 3), "PnP_H0": pp.pnp_h(d, roll_tu_do=False),
            "PnP_roll_quy_doi": rs.pnp_rs(d, 0.008 * float(d["focal_px"])), "PnP_roll_tu_do": pp.pnp_h(d, roll_tu_do=True),
            "P3P": pp.p3p_r(d)}
    for k, r in rows.items():
        table.setdefault(k, []).append(err(r, t))

rng = np.random.default_rng(20261208)
picks = rng.integers(0, 15, (10000, 15))
base = np.array(table["W1_de_xuat"])
print("== So voi P3P/PnP: TB / TV / Max (m) | <=5 m | de xuat - phuong phap [95%]")
for k, e in table.items():
    e = np.array(e)
    ok = ~np.isnan(e)
    line = "%-17s %.2f / %.2f / %.2f | %d/%d" % (k, e[ok].mean(), np.median(e[ok]), e[ok].max(), int((e[ok] <= 5).sum()), len(e))
    if k != "W1_de_xuat" and ok.all():
        diff = base - e
        lo, hi = np.percentile(diff[picks].mean(axis=1), [2.5, 97.5])
        line += " | %+.2f [%+.2f; %+.2f]" % (diff.mean(), lo, hi)
    if not ok.all():
        line += " | that bai %d anh" % int((~ok).sum())
    print(line)

spec = importlib.util.spec_from_file_location("bat_tat", str(ROOT / "tmp" / "do_sai_so_do_sau" / "muc3_muc4" / "bo_giai_bat_tat.py"))
bt = importlib.util.module_from_spec(spec)
sys.modules["bat_tat"] = bt
spec.loader.exec_module(bt)
goc = pp._MOD
print("\n== Tat thanh phan (TB m; so anh nghiem dich > 1 m so voi du hai thanh phan)")
abl = {}
for src in ("p24_late", "day_du", "hang_so"):
    full = None
    for name, half, rings in (("du", True, True), ("tat_nua_mat_phang", False, True), ("tat_vong_them", True, False), ("tat_ca_hai", False, False)):
        pp._MOD = bt
        bt.ENABLE_HALF_PLANE, bt.ENABLE_EXTRA_RINGS = half, rings
        xy = [pp.w1(pp.bo_gt(it["ref"]), it["nguon"][src]["z"])["xy"] for it in items]
        e = np.array([np.hypot(p[0] - it["target_xy"][0], p[1] - it["target_xy"][1]) for p, it in zip(xy, items)])
        if full is None:
            full, e_full = np.array(xy), e
        moved = int((np.linalg.norm(np.array(xy) - full, axis=1) > 1).sum())
        diff = e - e_full
        lo, hi = np.percentile(diff[picks].mean(axis=1), [2.5, 97.5])
        abl[(src, name)] = e.mean()
        print("  %-9s %-18s %6.2f  (%d)  %+.2f [%+.2f; %+.2f]  anh: %s" % (
            src, name, e.mean(), moved, diff.mean(), lo, hi,
            ", ".join("%s %.1f->%.1f" % (items[i]["stem"], e_full[i], e[i]) for i in np.where(np.abs(diff) > 1)[0])))
pp._MOD = goc
print("kiem: ban bat tat du hai thanh phan %.2f; bo giai goc %.2f" % (abl[("p24_late", "du")], base.mean()))
