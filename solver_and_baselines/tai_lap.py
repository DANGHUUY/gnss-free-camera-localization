# -*- coding: utf-8 -*-
"""Tai lap tren bo S3 (Bang 3, theo anh, 3 moc) tu dau_vao.json: W1 (4 loai do sau), PnP-H0, P3P-R. Chay: py -3.9 -B tai_lap.py"""
import sys, json, math, statistics as st
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "ma"))
import phuong_phap as pp
pp.nap_bo_giai(HERE / "W1_solver" / "app" / "google_colab_v3.py")
BO = sys.argv[1] if len(sys.argv) > 1 else "S3"
items = json.loads((HERE / "dau_vao" / "dau_vao.json").read_text(encoding="utf-8"))["bo"][BO]
kq = {}
def them(ten, r, gt):
    e = None if r["xy"] is None else math.hypot(r["xy"][0] - gt[0], r["xy"][1] - gt[1])
    kq.setdefault(ten, []).append(e)
for it in items:
    ref = it["ref"]; d = pp.bo_gt(ref); gt = ref["gt_xy"]
    them("PnP-H0", pp.pnp_h(d, False), gt)
    them("P3P-R", pp.p3p_r(d), gt)
    for v, p in it["nguon"].items():
        if "z" not in p:
            continue
        r = dict(ref); r.update({k: p[k] for k in ("landmarks", "focal_px", "H") if k in p})
        them("W1 " + v, pp.w1(pp.bo_gt(r), p["z"]), p.get("gt_xy", gt))
print("Bo", BO, "- sai so ngang (m)")
for ten, a in kq.items():
    ok = [x for x in a if x is not None]
    print("%-28s n=%2d/%2d  TB=%.4f  TV=%.4f" % (ten, len(ok), len(a), st.mean(ok), st.median(ok)))
