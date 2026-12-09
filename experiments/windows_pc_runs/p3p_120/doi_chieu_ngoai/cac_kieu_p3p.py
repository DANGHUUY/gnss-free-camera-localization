# -*- coding: utf-8 -*-
"""Tren tep 120 bo (chi doc nhu du lieu): P3P chon theo chieu lai, P3P-R, nghiem tot nhat THEO DAP AN; thu tim 104 bo cua anh bao cao.
Chay: py -3.9 -I -B cac_kieu_p3p.py <tep.json>"""
import sys, json, math, statistics as st
from itertools import combinations
from pathlib import Path
import numpy as np, cv2
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
PKG = ROOT / "bài báo" / "paper-workspace" / "output" / "processing" / "goi_pnp_p3p"
sys.path.insert(0, str(PKG / "ma"))
import phuong_phap as pp
pp.nap_bo_giai(PKG / "V7_Pro" / "app" / "google_colab_v3.py")
rows = []
for it in json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))["bo"]["P3P_R_120"]:
    ref = it["ref"]; gt = np.array(ref["gt_xy"], float); d = pp.bo_gt(ref)
    X = np.array([l["enu_m"] for l in ref["landmarks"]], float); uv = np.array([l["pixel_uv"] for l in ref["landmarks"]], float)
    f = ref["focal_px"]; W, H = ref["image_size_wh"]
    K = np.array([[f, 0, W / 2], [0, f, H / 2], [0, 0, 1.0]])
    _, rs, ts = cv2.solveP3P(X.reshape(3, 1, 3), uv.reshape(3, 1, 2), K, None, flags=cv2.SOLVEPNP_P3P)
    sols = []
    for rv, tv in zip(rs, ts):
        R = cv2.Rodrigues(rv)[0]; C = -R.T @ np.asarray(tv, float).ravel()
        if np.all(np.isfinite(C)):
            pj = cv2.projectPoints(X, rv, tv, K, None)[0].reshape(-1, 2)
            sols.append((float(np.sqrt(np.mean(np.sum((pj - uv) ** 2, 1)))), float(np.linalg.norm(C[:2] - gt))))
    p = pp.p3p_r(d)
    rows.append(dict(stem=it["stem"],
                     chieu_lai=min(sols)[1] if sols else None,
                     loc=None if p["xy"] is None else float(np.linalg.norm(np.array(p["xy"]) - gt)),
                     tot_nhat=min(s[1] for s in sols) if sols else None))
def tom(ten, k, rr):
    v = [r[k] for r in rr if r[k] is not None]
    print("%-44s n=%3d TB=%6.2f TV=%6.2f" % (ten, len(v), st.mean(v), st.median(v)))
tom("P3P chon nghiem khop anh nhat", "chieu_lai", rows)
tom("P3P-R (loc nghiem vo ly)", "loc", rows)
tom("nghiem tot nhat THEO DAP AN (moi bo co nghiem)", "tot_nhat", rows)
co = [r for r in rows if r["loc"] is not None]
tom("  tren cac bo P3P-R co nghiem: P3P-R", "loc", co); tom("  tren cac bo do: tot nhat theo dap an", "tot_nhat", co)
dem = {}
for r in rows: dem[r["stem"]] = dem.get(r["stem"], 0) + 1
print("so bo moi anh:", dem)
stems = list(dem); khop = []
for k in range(1, len(stems)):
    for bo in combinations(stems, k):
        if sum(dem[s] for s in bo) != 16: continue
        con = [r for r in rows if r["stem"] not in bo]
        v = [r["loc"] for r in con if r["loc"] is not None]
        khop.append((abs(st.mean(v) - 19.28), bo, st.mean(v), len(v), st.mean([r["chieu_lai"] for r in con if r["chieu_lai"] is not None])))
khop.sort()
print("thu bo bot ca anh de con 104 bo: %d cach; gan 19,28 nhat:" % len(khop))
for z in khop[:3]: print("   bo %s -> P3P-R TB=%.2f (n=%d), chieu lai TB=%.2f" % (z[1], z[2], z[3], z[4]))
