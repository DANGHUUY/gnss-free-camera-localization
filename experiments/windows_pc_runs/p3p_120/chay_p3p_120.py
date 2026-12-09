# -*- coding: utf-8 -*-
"""THAM DO (sau khi xem anh cua nguoi dung): tren 120 bo 3 cay cua chon_bo_cay, so P3P chon theo chieu lai, P3P-R, PnP-H0, W1 (hang / 24 muon / day du)."""
import sys, json, math, statistics as st
from pathlib import Path
import numpy as np, cv2
HERE = Path(__file__).resolve().parent; C = HERE.parent / "chon_bo_cay"
sys.path.insert(0, str(C)); import c_danh_gia as cd
pp, MOD, G = cd.pp, cd.MOD, cd.G
dv = json.loads((C / "dau_vao_chon.json").read_text(encoding="utf-8"))
S = json.loads((C / "sai_so_moi_bo.json").read_text(encoding="utf-8"))["sai"]
rows = []
for n, a in sorted(dv["anh"].items()):
    c = json.loads((G / a["config"]).read_text(encoding="utf-8"))["ground_truth_gps"]; gt = (float(c["latitude"]), float(c["longitude"]))
    byid = {m["id"]: m for m in a["moc"]}
    for rec in a["bo3"]:
        ids = rec["ids"]; ref = tuple(byid[ids[0]]["gps"])
        gxy = MOD.wgs84_to_enu((gt[0], gt[1], 0.0), ref)[:2]
        X = np.array([MOD.wgs84_to_enu(tuple(byid[i]["gps"]), ref) for i in ids], float)
        uv = np.array([byid[i]["pixel_uv"] for i in ids], float)
        f = float(a["f_px"]); W, Hh = a["kich_thuoc_wh"]
        K = np.array([[f, 0, W / 2], [0, f, Hh / 2], [0, 0, 1.0]])
        _, rs, ts = cv2.solveP3P(X.reshape(3, 1, 3), uv.reshape(3, 1, 2), K, None, flags=cv2.SOLVEPNP_P3P)
        sols = []
        for rv, tv in zip(rs, ts):
            R = cv2.Rodrigues(rv)[0]; t = np.asarray(tv, float).ravel(); Cc = -R.T @ t
            if not np.all(np.isfinite(Cc)): continue
            pj = cv2.projectPoints(X, rv, tv, K, None)[0].reshape(-1, 2)
            sols.append(dict(C=Cc, rp=float(np.sqrt(np.mean(np.sum((pj - uv) ** 2, 1)))), up=bool(-R[1, 2] > 0), tr=bool(np.all((X @ R.T + t)[:, 2] > 0))))
        er = lambda s: float(np.linalg.norm(s["C"][:2] - gxy))
        r = dict(anh=n, bo="+".join(ids), n_nghiem=len(sols))
        if sols:
            b = min(sols, key=lambda s: s["rp"]); r["P3P_chieu_lai"] = er(b); r["rp_chon_nguoc"] = not b["up"]
            r["rp_max"] = max(s["rp"] for s in sols)
        front = [s for s in sols if s["tr"]]
        if front:
            r["P3P_chieu_lai_truoc_cam"] = er(min(front, key=lambda s: s["rp"]))
        up = [s for s in front if s["up"]]
        if up: r["P3P_R"] = er(min(up, key=lambda s: abs(s["C"][2] - a["H_m"])))
        old = S[n]["+".join(ids)]
        r["PnP_H0"] = old["PnP-H0"]; r["W1_day_du"] = old["W1_day_du"]; r["W1_p24"] = old["W1_p24_late"]
        r["W1_hang"] = cd.giai(a, ids, [1.0, 1.0, 1.0], gt)[0]
        rows.append(r)
keys = ["P3P_chieu_lai", "P3P_chieu_lai_truoc_cam", "P3P_R", "PnP_H0", "W1_hang", "W1_p24", "W1_day_du"]
com = [r for r in rows if all(r.get(k) is not None for k in keys)]
print("so bo", len(rows), "| bo co du moi phuong phap", len(com))
for k in keys:
    v = [r[k] for r in com]; print("%-26s TB=%8.2f TV=%7.2f  so bo >50m: %d" % (k, st.mean(v), st.median(v), sum(x > 50 for x in v)))
rp = [r["rp_max"] for r in rows if "rp_max" in r]
print("sai so chieu lai LON NHAT giua cac nghiem cua mot bo (px): trung vi %.2e, phan vi 95 %.2e, so bo > 1px: %d/%d" % (np.median(rp), np.percentile(rp, 95), sum(x > 1 for x in rp), len(rp)))
print("chon theo chieu lai ra camera lon nguoc: %d/%d" % (sum(r.get("rp_chon_nguoc", False) for r in rows), len(rows)))
print("so nghiem moi bo:", {k: sum(r["n_nghiem"] == k for r in rows) for k in range(5)})
(HERE / "ket_qua.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
