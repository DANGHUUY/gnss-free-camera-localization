# -*- coding: utf-8 -*-
"""Bo S3 (15 anh, 3 cum vi tri: D6, D9, khac): (1) lech 24 muon so voi FP32 (khong phu thuoc moc tham chieu),
(2) do nhay cua bo giai voi nhieu 4% do sau va tuong quan, (3) sai so theo cum voi camera MOI.
Chay: py -3.9 -B cum_vi_tri.py  -> cum_vi_tri.txt"""
import sys, json, math, statistics as st
from pathlib import Path
import numpy as np
from scipy.stats import spearmanr

HERE = Path(__file__).resolve().parent
PKG = HERE.parent / "goi_pnp_p3p"
sys.path.insert(0, str(PKG / "ma"))
import phuong_phap as pp
pp.nap_bo_giai(PKG / "V7_Pro" / "app" / "google_colab_v3.py")

A, F = 6378137.0, 1 / 298.257223563
E2 = F * (2 - F)


def ecef(lat, lon):
    la, lo = math.radians(lat), math.radians(lon)
    n = A / math.sqrt(1 - E2 * math.sin(la) ** 2)
    return np.array([n * math.cos(la) * math.cos(lo), n * math.cos(la) * math.sin(lo), n * (1 - E2) * math.sin(la)])


def enu(pt, ref):
    la, lo = math.radians(ref[0]), math.radians(ref[1])
    R = np.array([[-math.sin(lo), math.cos(lo), 0],
                  [-math.sin(la) * math.cos(lo), -math.sin(la) * math.sin(lo), math.cos(la)],
                  [math.cos(la) * math.cos(lo), math.cos(la) * math.sin(lo), math.sin(la)]])
    return (R @ (ecef(*pt[:2]) - ecef(*ref[:2])))[:2]


CAM = json.loads((HERE / "camera_tham_chieu.json").read_text(encoding="utf-8"))["camera"]
items = json.loads((PKG / "dau_vao" / "dau_vao.json").read_text(encoding="utf-8"))["bo"]["S3"]
rng = np.random.default_rng(0)
L = []
P = L.append


def nhom_va_gt(ref):
    lm0 = ref["landmarks"][0]["gps"]
    for k, v in CAM.items():
        for c in v["cu_da_dung"]:
            if np.hypot(*(enu(c, lm0) - np.asarray(ref["gt_xy"]))) < 0.05:
                return k, enu((v["moi"]["lat"], v["moi"]["lon"]), lm0)
    return "khac", np.asarray(ref["gt_xy"])


def w1_xy(ref, p, z):
    r = dict(ref); r.update({k: p[k] for k in ("landmarks", "focal_px", "H") if k in p})
    return np.array(pp.w1(pp.bo_gt(r), list(z))["xy"])


rows = []
for it in items:
    ref = it["ref"]; n = it["nguon"]
    nh, gt = nhom_va_gt(ref)
    pf, pl = n["day_du"], n["p24_late"]
    xf, xl = w1_xy(ref, pf, pf["z"]), w1_xy(ref, pl, pl["z"])
    d = pp.bo_gt(ref)
    xp = np.array(pp.pnp_h(d, False)["xy"])
    z = np.array(pf["z"])
    xs = np.array([w1_xy(ref, pf, z * np.exp(rng.normal(0, 0.04, len(z)))) for _ in range(100)])
    rows.append(dict(stem=it["stem"], nhom=nh, dp=float(np.linalg.norm(xf - xl)),
                     amp=float(np.sqrt(xs.var(0).sum())),
                     tile=float(np.max(np.abs((np.array(pl["z"]) / sum(pl["z"])) / (z / z.sum()) - 1)) * 100),
                     e_full=float(np.linalg.norm(xf - gt)), e_24=float(np.linalg.norm(xl - gt)), e_pnp=float(np.linalg.norm(xp - gt))))

P("Bo S3, 15 anh, camera tham chieu MOI. Don vi m (tile: %).")
P("%-20s %-5s %6s %7s %6s %7s %7s %7s" % ("anh", "cum", "dp", "do_nhay", "tile", "e_FP32", "e_24", "e_PnPH0"))
for r in rows:
    P("%-20s %-5s %6.2f %7.2f %6.1f %7.2f %7.2f %7.2f" % (r["stem"], r["nhom"], r["dp"], r["amp"], r["tile"], r["e_full"], r["e_24"], r["e_pnp"]))
P("")
P("%-6s %2s | %-22s | %-22s | %-24s | %s" % ("cum", "n", "dp TB/TV/max", "e_FP32 TB/TV", "e_24 TB/TV", "e_PnP-H0 TB/TV ; hieu e_24 - e_PnP TB (min..max)"))
tb_cum = {}
for c in ("D6", "D9", "khac"):
    a = [r for r in rows if r["nhom"] == c]
    dp = [r["dp"] for r in a]; ef = [r["e_full"] for r in a]; e2 = [r["e_24"] for r in a]; ep = [r["e_pnp"] for r in a]
    df = [x - y for x, y in zip(e2, ep)]
    tb_cum[c] = (st.mean(ef), st.mean(e2), st.mean(ep), st.mean(df))
    P("%-6s %2d | %5.2f/%5.2f/%5.2f | %6.2f/%6.2f | %6.2f/%6.2f | %6.2f/%6.2f ; %+.2f (%+.2f..%+.2f)" % (
        c, len(a), st.mean(dp), st.median(dp), max(dp), st.mean(ef), st.median(ef), st.mean(e2), st.median(e2),
        st.mean(ep), st.median(ep), st.mean(df), min(df), max(df)))
P("")
P("Trung binh cua 3 trung binh cum (moi cum 1 phan tu): e_FP32 %.2f, e_24 %.2f, e_PnP-H0 %.2f, hieu e_24 - e_PnP %+.2f" % tuple(
    st.mean(tb_cum[c][i] for c in tb_cum) for i in range(4)))
P("Bo mot cum (hieu e_24 - e_PnP-H0, TB tren anh con lai):")
for bo in ("D6", "D9", "khac"):
    a = [r["e_24"] - r["e_pnp"] for r in rows if r["nhom"] != bo]
    P("  bo %-5s: %+.2f (n=%d)" % (bo, st.mean(a), len(a)))
P("")
dp = [r["dp"] for r in rows]
for ten, k in (("do nhay (nhieu 4% do sau)", "amp"), ("lech ti le do sau toi da", "tile")):
    rho, p = spearmanr([r[k] for r in rows], dp)
    P("Spearman dp vs %s: rho=%.2f p=%.4f (15 anh chi ~8 bo moc khac nhau: p lac quan)" % (ten, rho, p))
(HERE / "cum_vi_tri.txt").write_text("\n".join(L), encoding="utf-8")
print("\n".join(L))
