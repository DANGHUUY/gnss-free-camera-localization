# -*- coding: utf-8 -*-
"""Tinh lai sai so ngang khi doi CHI moc tham chieu (cho dung camera D6, D9), khong chay lai Depth Pro.
Cac bo giai chi nhan pp.bo_gt(d) (khong GT), nen uoc luong khong doi; chi doi gt_xy.
Chay: py -3.9 -B tinh_lai.py   (xuat ket_qua.txt va ket_qua.json canh tep nay)"""
import sys, json, math, statistics as st
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
PKG = HERE.parent / "goi_pnp_p3p"
sys.path.insert(0, str(PKG / "ma"))
import phuong_phap as pp
pp.nap_bo_giai(PKG / "V7_Pro" / "app" / "google_colab_v3.py")

# ---- WGS84 -> ENU (giong core.wgs84_to_enu, chi can xy) ----
A = 6378137.0
F = 1 / 298.257223563
E2 = F * (2 - F)


def ecef(lat, lon, h=0.0):
    la, lo = math.radians(lat), math.radians(lon)
    n = A / math.sqrt(1 - E2 * math.sin(la) ** 2)
    return np.array([(n + h) * math.cos(la) * math.cos(lo), (n + h) * math.cos(la) * math.sin(lo),
                     (n * (1 - E2) + h) * math.sin(la)])


def enu(pt, ref):
    la, lo = math.radians(ref[0]), math.radians(ref[1])
    R = np.array([[-math.sin(lo), math.cos(lo), 0],
                  [-math.sin(la) * math.cos(lo), -math.sin(la) * math.sin(lo), math.cos(la)],
                  [math.cos(la) * math.cos(lo), math.cos(la) * math.sin(lo), math.sin(la)]])
    return (R @ (ecef(*pt[:2]) - ecef(*ref[:2])))[:2]


CAM = json.loads((HERE / "camera_tham_chieu.json").read_text(encoding="utf-8"))
# moi nhom: cac gia tri cu (de nhan dien) va gia tri moi
NHOM = {k: dict(cu=[tuple(c) for c in v["cu_da_dung"]], moi=(v["moi"]["lat"], v["moi"]["lon"])) for k, v in CAM["camera"].items()}
DUNG = 0.05  # m: nhan dien camera cu neu khop gt_xy trong 5 cm


def nhan_dien(lm0_gps, gt):
    for ten, v in NHOM.items():
        for c in v["cu"]:
            if np.hypot(*(enu(c, lm0_gps) - np.asarray(gt))) < DUNG:
                return ten
    return None


def sai_so(r, gt):
    return None if r["xy"] is None else math.hypot(r["xy"][0] - gt[0], r["xy"][1] - gt[1])


items_all = json.loads((PKG / "dau_vao" / "dau_vao.json").read_text(encoding="utf-8"))["bo"]
out = {}
dong = []
for BO in ("S3", "S2", "S4A", "S4B"):
    res = {}      # (ten, nhom) -> list of (e_cu, e_moi, stem)
    bo_qua = []
    for it in items_all[BO]:
        ref = it["ref"]
        d = pp.bo_gt(ref)
        nhom = nhan_dien(ref["landmarks"][0]["gps"], ref["gt_xy"])
        if nhom is None:
            nhom = "khac"
            moi = None
        else:
            moi = enu(NHOM[nhom]["moi"], ref["landmarks"][0]["gps"])
        gt_cu = ref["gt_xy"]
        gt_moi = gt_cu if moi is None else moi

        def them(ten, r, gcu, gmoi):
            res.setdefault((ten, nhom), []).append((sai_so(r, gcu), sai_so(r, gmoi), it["stem"]))
        them("PnP-H0", pp.pnp_h(d, False), gt_cu, gt_moi)
        them("P3P-R", pp.p3p_r(d), gt_cu, gt_moi)
        for v, p in it["nguon"].items():
            if "z" not in p:
                continue
            r = dict(ref)
            r.update({k: p[k] for k in ("landmarks", "focal_px", "H") if k in p})
            lm0 = r["landmarks"][0]["gps"]
            g_cu = p.get("gt_xy", gt_cu)
            if moi is None:
                g_moi = g_cu
            else:
                g_moi = enu(NHOM[nhom]["moi"], lm0)
                if np.hypot(*(enu(NHOM[nhom]["cu"][0], lm0) - np.asarray(g_cu))) > 1e9:
                    pass
            them("W1 " + v, pp.w1(pp.bo_gt(r), p["z"]), g_cu, g_moi)
    out[BO] = res

lines = []
P = lines.append
P("Tinh lai sai so ngang (m) khi doi chi moc tham chieu camera; uoc luong KHONG doi.")
P("Camera moi: " + json.dumps({k: v["moi"] for k, v in CAM["camera"].items()}, ensure_ascii=False))
P("")
js = {}
for BO, res in out.items():
    P("=== Bo %s ===" % BO)
    nhoms = sorted({k[1] for k in res})
    P("so anh theo nhom: " + ", ".join("%s=%d" % (n, len([x for x in res[(next(t for t in res if t[1] == n)[0], n)]])) for n in nhoms))
    tens = []
    for (t, n) in res:
        if t not in tens:
            tens.append(t)
    P("%-26s %-6s %3s %8s %8s %8s %8s" % ("phuong phap", "nhom", "n", "TB cu", "TB moi", "TV cu", "TV moi"))
    for t in tens:
        for n in nhoms + ["D6+D9", "TATCA"]:
            if n == "D6+D9":
                a = res.get((t, "D6"), []) + res.get((t, "D9"), [])
            elif n == "TATCA":
                a = [x for nn in nhoms for x in res.get((t, nn), [])]
            else:
                a = res.get((t, n), [])
            a = [x for x in a if x[0] is not None]
            if not a:
                continue
            cu = [x[0] for x in a]; mo = [x[1] for x in a]
            P("%-26s %-6s %3d %8.3f %8.3f %8.3f %8.3f" % (t, n, len(a), st.mean(cu), st.mean(mo), st.median(cu), st.median(mo)))
            js.setdefault(BO, {}).setdefault(t, {})[n] = dict(n=len(a), tb_cu=st.mean(cu), tb_moi=st.mean(mo), tv_cu=st.median(cu), tv_moi=st.median(mo))
    P("")
(HERE / "ket_qua.txt").write_text("\n".join(lines), encoding="utf-8")
(HERE / "ket_qua.json").write_text(json.dumps(js, ensure_ascii=False, indent=1), encoding="utf-8")
print("\n".join(lines))
