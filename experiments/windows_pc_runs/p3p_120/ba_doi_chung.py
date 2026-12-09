# -*- coding: utf-8 -*-
"""Ba doi chung P3P (theo bang nguoi dung gui): (1) loc truoc camera + camera thang, KHONG nhap H; (2) P3P-R co H; (3) P3P goc giu moi nghiem. THAM DO."""
import sys, json, math, statistics as st
from pathlib import Path
import numpy as np, cv2
HERE = Path(__file__).resolve().parent; C = HERE.parent / "chon_bo_cay"
sys.path.insert(0, str(C)); import c_danh_gia as cd
pp, MOD, G = cd.pp, cd.MOD, cd.G
def nghiem(X, uv, f, wh):
    K = np.array([[f, 0, wh[0] / 2], [0, f, wh[1] / 2], [0, 0, 1.0]])
    _, rs, ts = cv2.solveP3P(np.ascontiguousarray(X).reshape(3, 1, 3), np.ascontiguousarray(uv).reshape(3, 1, 2), K, None, flags=cv2.SOLVEPNP_P3P)
    out = []
    for rv, tv in zip(rs, ts):
        R = cv2.Rodrigues(rv)[0]; t = np.asarray(tv, float).ravel(); Cc = -R.T @ t
        if np.all(np.isfinite(Cc)):
            out.append(dict(C=Cc, ok=bool(np.all((X @ R.T + t)[:, 2] > 0) and -R[1, 2] > 0)))
    return out
def mot(sols, gxy, H):
    e = lambda s: float(np.linalg.norm(s["C"][:2] - gxy))
    loc = [s for s in sols if s["ok"]]
    r = dict(n=len(sols), n_loc=len(loc))
    if sols:
        a = [e(s) for s in sols]; r.update(goc_tot=min(a), goc_xau=max(a), goc_ngau=float(np.mean(a)))
    if loc:
        a = [e(s) for s in loc]; r.update(loc_tot=min(a), loc_ngau=float(np.mean(a)))
        if len(loc) == 1: r["loc_duy_nhat"] = a[0]
        b = min(loc, key=lambda s: abs(s["C"][2] - H)); r.update(P3P_R=e(b), sai_H_R=float(abs(b["C"][2] - H)), sai_H_loc=[float(abs(s["C"][2] - H)) for s in loc])
    return r
def bang(ten, rows):
    L = ["", "## " + ten + " (%d bo)" % len(rows), "",
         "So nghiem P3P goc moi bo: " + str({k: sum(r["n"] == k for r in rows) for k in range(5)}),
         "So nghiem con lai sau loc (truoc camera + camera thang): " + str({k: sum(r["n_loc"] == k for r in rows) for k in range(5)}), "",
         "| doi chung | n bo co ket qua | TB (m) | TV (m) | so bo > 50 m |", "|---|---:|---:|---:|---:|"]
    for nm, k in (("(3) P3P goc: chon ngau nhien 1 nghiem (ky vong)", "goc_ngau"), ("(3) P3P goc: nghiem TOT NHAT theo dap an (can duoi)", "goc_tot"),
                  ("(3) P3P goc: nghiem xau nhat", "goc_xau"), ("(1) loc, khong H: chi cac bo con DUY NHAT 1 nghiem", "loc_duy_nhat"),
                  ("(1) loc, khong H: chon ngau nhien trong nghiem con lai (ky vong)", "loc_ngau"), ("(1) loc, khong H: nghiem tot nhat theo dap an (can duoi)", "loc_tot"),
                  ("(2) P3P-R: loc + do cao gan H nhat", "P3P_R")):
        v = [r[k] for r in rows if k in r]
        L.append("| %s | %d | %.2f | %.2f | %d |" % (nm, len(v), st.mean(v), st.median(v), sum(x > 50 for x in v)))
    return L
# 120 bo
dv = json.loads((C / "dau_vao_chon.json").read_text(encoding="utf-8")); R120 = []
for n, a in sorted(dv["anh"].items()):
    c = json.loads((G / a["config"]).read_text(encoding="utf-8"))["ground_truth_gps"]; gt = (float(c["latitude"]), float(c["longitude"]))
    byid = {m["id"]: m for m in a["moc"]}
    for rec in a["bo3"]:
        ids = rec["ids"]; ref = tuple(byid[ids[0]]["gps"])
        gxy = MOD.wgs84_to_enu((gt[0], gt[1], 0.0), ref)[:2]
        X = np.array([MOD.wgs84_to_enu(tuple(byid[i]["gps"]), ref) for i in ids], float)
        uv = np.array([byid[i]["pixel_uv"] for i in ids], float)
        R120.append(mot(nghiem(X, uv, float(a["f_px"]), a["kich_thuoc_wh"]), gxy, a["H_m"]))
L = ["# Ba doi chung P3P (03/12/2026, tham do)"] + bang("120 bo 3 cay (moi to hop cua 15 anh)", R120)
bo = json.loads((G / "tmp/doi_chung_cung_tien_nghiem/dau_vao/dau_vao.json").read_text(encoding="utf-8"))["bo"]
for S, ten in (("S4A", "15 anh, bo A (theo anh)"), ("S4B", "15 anh, bo B (toi uu, chon theo dap an)")):
    rows = []
    for it in bo[S]:
        d = it["ref"]; idx = pp.chon_bo_ba(np.array([m["pixel_uv"] for m in d["landmarks"]], float))
        X = np.array([d["landmarks"][i]["enu_m"] for i in idx], float); uv = np.array([d["landmarks"][i]["pixel_uv"] for i in idx], float)
        rows.append(mot(nghiem(X, uv, float(d["focal_px"]), d["image_size_wh"]), np.array(d["gt_xy"]), d["H"]))
    L += bang(ten, rows)
(HERE / "ba_doi_chung.md").write_text("\n".join(L), encoding="utf-8")
print("\n".join(L))
hs = [r["sai_H_R"] for r in R120 if "sai_H_R" in r]
print("\nP3P-R tren 120 bo: sai do cao cua nghiem duoc chon, trung vi %.2f m, so bo sai H > 3 m: %d/%d" % (np.median(hs), sum(h > 3 for h in hs), len(hs)))
