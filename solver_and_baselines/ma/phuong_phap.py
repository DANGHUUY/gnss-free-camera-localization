# -*- coding: utf-8 -*-
"""Cac phuong phap cua test 1-4 (QUY_TAC_DONG_BANG.md muc 2). Viet 02/12/2026, TRUOC khi chay.

Moi ham chi nhan dau vao `d` KHONG co GT (xem bo_gt()):
  d = {landmarks: [{id, pixel_uv, gps, enu_m}], focal_px, image_size_wh, H}
Quy uoc camera (OpenCV): Xcam = R @ Xenu + t; x phai, y xuong, z ra truoc. Tam anh = (W/2, H/2),
giong ideal_z() cua chay_tat_ca.py. Toa do the gioi = ENU (m), Z huong len, CO do cao moc (enu_m[2]).
"""
import math, importlib.util, sys
from itertools import combinations
from pathlib import Path
import numpy as np
import cv2
from scipy.optimize import least_squares

ROLL_MAX = 0.35            # rad, cung gioi han cua bo giai bai
K_RING = (0.5, 1.0, 2.0, 4.0, 8.0)
N_DIR = 24
JAC_PNP_H = "giai_tich"    # "giai_tich" (mac dinh, dung cho lan chay cuoi) hoac "2-point" (sai phan huu han, chi de doi chieu)


def bo_gt(d):
    """Tra ve ban sao dau vao khong co bat ky truong GT nao."""
    return dict(landmarks=d["landmarks"], focal_px=d["focal_px"], image_size_wh=d["image_size_wh"], H=d["H"])


def _arr(d):
    X = np.array([m["enu_m"] for m in d["landmarks"]], float)
    uv = np.array([m["pixel_uv"] for m in d["landmarks"]], float)
    f = float(d["focal_px"])
    W, Hh = d["image_size_wh"]
    K = np.array([[f, 0, W / 2.0], [0, f, Hh / 2.0], [0, 0, 1.0]])
    return X, uv, f, K


# ------------------------------------------------------------------ W1: bo giai cua bai (W1_solver, ban va A)
_MOD = None


def nap_bo_giai(path):
    global _MOD
    if _MOD is None:
        spec = importlib.util.spec_from_file_location("v7_pro_core", str(path))
        m = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = m
        spec.loader.exec_module(m)
        _MOD = m
    return _MOD


def w1(d, z):
    """Goi solve_camera_position_gauss_newton y nhu solve() trong chay_tat_ca.py."""
    mod = _MOD
    lms = [mod.LandmarkData(id=m["id"], description="", pixel_uv=tuple(m["pixel_uv"]), gps=tuple(m["gps"]),
                            enu=np.array(m["enu_m"], float), depth_m=float(q)) for m, q in zip(d["landmarks"], z)]
    o = mod.solve_camera_position_gauss_newton(lms, d["focal_px"], tuple(d["image_size_wh"]), d["H"])
    return dict(xy=[float(o[0][0]), float(o[0][1])], roll_deg=float(o[-1]["estimated_roll_deg"]),
                objective=float(o[-1]["objective"]), removed=o[-1]["outlier_removed_id"])


# ------------------------------------------------------------------ P3P-R
def chon_bo_ba(uv):
    """Chi so 3 moc co dien tich tam giac pixel lon nhat (N=3 -> (0,1,2)). Hoa: lay bo dau tien theo thu tu."""
    best, ba = None, -1.0
    for c in combinations(range(len(uv)), 3):
        a, b, e = uv[list(c)]
        s = 0.5 * abs((b[0] - a[0]) * (e[1] - a[1]) - (b[1] - a[1]) * (e[0] - a[0]))
        if s > ba:
            best, ba = c, s
    return list(best)


def _loc_nghiem(sols, X, H):
    """Buoc (a) truoc camera, (b) camera thang, (c) do cao gan H nhat. Tra ve (chon, n0, na, nb)."""
    a = [s for s in sols if np.all((X @ s["R"].T + s["t"])[:, 2] > 0)]
    b = [s for s in a if -s["R"][1, 2] > 0]          # truc "len" cua anh (-y_cam) co thanh phan Z the gioi > 0
    chon = min(b, key=lambda s: abs(s["C"][2] - H)) if b else None
    return chon, len(sols), len(a), len(b)


def p3p_r(d, alg="P3P"):
    X, uv, f, K = _arr(d)
    idx = chon_bo_ba(uv)
    X3, uv3 = X[idx], uv[idx]
    flag = cv2.SOLVEPNP_P3P if alg == "P3P" else cv2.SOLVEPNP_AP3P
    sols = []
    try:
        n, rs, ts = cv2.solveP3P(np.ascontiguousarray(X3).reshape(3, 1, 3), np.ascontiguousarray(uv3).reshape(3, 1, 2),
                                 K, None, flags=flag)
        for rv, tv in zip(rs, ts):
            R = cv2.Rodrigues(rv)[0]
            t = np.asarray(tv, float).ravel()
            C = -R.T @ t
            if np.all(np.isfinite(C)):
                sols.append(dict(R=R, t=t, C=C))
    except cv2.error:
        pass
    chon, n0, na, nb = _loc_nghiem(sols, X3, d["H"])
    return dict(xy=None if chon is None else [float(chon["C"][0]), float(chon["C"][1])],
                Cz=None if chon is None else float(chon["C"][2]),
                n_nghiem=n0, n_sau_a=na, n_sau_b=nb, bo_ba=idx,
                moi_nghiem_xy=[[float(s["C"][0]), float(s["C"][1]), float(s["C"][2])] for s in sols])


# ------------------------------------------------------------------ PnP-N (chi S2, N>=4)
def pnp_n(d):
    X, uv, f, K = _arr(d)
    try:
        ok, rv, tv = cv2.solvePnP(np.ascontiguousarray(X).reshape(-1, 1, 3), np.ascontiguousarray(uv).reshape(-1, 1, 2),
                                  K, None, flags=cv2.SOLVEPNP_SQPNP)
    except cv2.error:
        ok = False
    if not ok:
        return dict(xy=None, n_sau_a=0, n_sau_b=0)
    R = cv2.Rodrigues(rv)[0]
    t = np.asarray(tv, float).ravel()
    s = dict(R=R, t=t, C=-R.T @ t)
    fa = bool(np.all((X @ R.T + t)[:, 2] > 0))
    fb = fa and (-R[1, 2] > 0)
    return dict(xy=[float(s["C"][0]), float(s["C"][1])] if fb else None, Cz=float(s["C"][2]),
                n_sau_a=int(fa), n_sau_b=int(fb))


# ------------------------------------------------------------------ PnP-H0 / PnP-Hr
def R_tu_goc(yaw, pitch, roll):
    """Hang cua R = truc camera (x phai, y xuong, z truoc) trong ENU. yaw tu truc E, pitch duong = ngoc len."""
    zf = np.array([math.cos(pitch) * math.cos(yaw), math.cos(pitch) * math.sin(yaw), math.sin(pitch)])
    x0 = np.array([math.sin(yaw), -math.cos(yaw), 0.0])
    y0 = np.cross(zf, x0)
    xc = math.cos(roll) * x0 + math.sin(roll) * y0
    yc = -math.sin(roll) * x0 + math.cos(roll) * y0
    return np.array([xc, yc, zf])


def diem_xuat_phat(X, H):
    """Luoi co dinh (quy tac muc 2): 5 ban kinh x 24 huong quanh trong tam moc."""
    cen = X[:, :2].mean(0)
    zc = float(X[:, 2].mean())
    span = max(float(np.linalg.norm(X[i, :2] - X[j, :2])) for i, j in combinations(range(len(X)), 2))
    out = []
    for k in K_RING:
        for th in np.arange(N_DIR) * (2 * math.pi / N_DIR):
            p = cen + k * span * np.array([math.cos(th), math.sin(th)])
            dist = k * span
            yaw = math.atan2(cen[1] - p[1], cen[0] - p[0])
            pitch = math.atan2(zc - H, dist)
            out.append([p[0], p[1], yaw, pitch])
    return out


def _truc(yaw, pitch, roll):
    """Nhu R_tu_goc nhung tra ca dao ham theo (yaw, pitch, roll); y0 = zf x x0 viet giai tich."""
    cs, ss, ct, st, cr, sr = math.cos(yaw), math.sin(yaw), math.cos(pitch), math.sin(pitch), math.cos(roll), math.sin(roll)
    zf = np.array([ct * cs, ct * ss, st])
    x0 = np.array([ss, -cs, 0.0])
    y0 = np.array([st * cs, st * ss, -ct])
    xc = cr * x0 + sr * y0
    yc = -sr * x0 + cr * y0
    dx0_y, dy0_y, dzf_y = np.array([cs, ss, 0.0]), np.array([-st * ss, st * cs, 0.0]), np.array([-ct * ss, ct * cs, 0.0])
    dy0_p, dzf_p = np.array([ct * cs, ct * ss, st]), np.array([-st * cs, -st * ss, ct])
    d_yaw = (cr * dx0_y + sr * dy0_y, -sr * dx0_y + cr * dy0_y, dzf_y)
    d_pit = (sr * dy0_p, cr * dy0_p, dzf_p)
    d_rol = (yc, -xc, np.zeros(3))
    return (xc, yc, zf), (d_yaw, d_pit, d_rol)


def pnp_h(d, roll_tu_do):
    """Cuc tieu tong binh phuong sai so chieu lai (px), Z = H co dinh. Jacobian giai tich (xem README)."""
    X, uv, f, K = _arr(d)
    H = float(d["H"])
    cx, cy = K[0, 2], K[1, 2]
    n = len(X)

    def _abc(p):
        rl = p[4] if roll_tu_do else 0.0
        (xc, yc, zf), dR = _truc(p[2], p[3], rl)
        D = X - np.array([p[0], p[1], H])
        a, b, c = D @ xc, D @ yc, D @ zf
        c = np.where(np.abs(c) < 1e-9, 1e-9, c)
        return a, b, c, D, (xc, yc, zf), dR

    def resid(p):
        a, b, c = _abc(p)[:3]
        return np.concatenate([f * a / c + cx - uv[:, 0], f * b / c + cy - uv[:, 1]])

    def jac(p):
        a, b, c, D, (xc, yc, zf), dR = _abc(p)
        cols = []
        # x, y: dD = -e_x, -e_y
        for k in (0, 1):
            da, db, dc = -xc[k], -yc[k], -zf[k]
            cols.append(np.concatenate([f * (da * c - a * dc) / c ** 2 * np.ones(n), f * (db * c - b * dc) / c ** 2 * np.ones(n)]))
        for dxc, dyc, dzf in dR[:3 if roll_tu_do else 2]:
            da, db, dc = D @ dxc, D @ dyc, D @ dzf
            cols.append(np.concatenate([f * (da * c - a * dc) / c ** 2, f * (db * c - b * dc) / c ** 2]))
        return np.column_stack(cols)

    if roll_tu_do:
        lb = [-np.inf, -np.inf, -np.inf, -np.inf, -ROLL_MAX]
        ub = [np.inf, np.inf, np.inf, np.inf, ROLL_MAX]
    else:
        lb, ub = -np.inf, np.inf
    best = None
    n_hop_le = 0
    for s in diem_xuat_phat(X, H):
        p0 = np.array(s + [0.0] if roll_tu_do else s, float)
        try:
            r = least_squares(resid, p0, jac=JAC_PNP_H if JAC_PNP_H == "2-point" else jac, method="trf",
                              bounds=(lb, ub), loss="linear")
        except Exception:
            continue
        p = r.x
        if not np.all(np.isfinite(p)):
            continue
        R = R_tu_goc(p[2], p[3], p[4] if roll_tu_do else 0.0)
        Pc = (X - np.array([p[0], p[1], H])) @ R.T
        if not np.all(Pc[:, 2] > 0):
            continue
        n_hop_le += 1
        cost = float(np.sum(r.fun ** 2))
        if best is None or cost < best[0]:
            best = (cost, p.copy(), r.fun.copy())
    if best is None:
        return dict(xy=None, n_xuat_phat_hop_le=0)
    cost, p, fun = best
    return dict(xy=[float(p[0]), float(p[1])], rms_px=float(np.sqrt(np.mean(fun ** 2))),
                yaw_deg=math.degrees(p[2]), pitch_deg=math.degrees(p[3]),
                roll_deg=math.degrees(p[4]) if roll_tu_do else 0.0, n_xuat_phat_hop_le=n_hop_le)


# ------------------------------------------------------------------ Test 4: hinh hoc (khong dung GT, tru ty le chan de)
def hinh_hoc(d, gt_xy):
    X, uv, f, K = _arr(d)
    ray = np.column_stack(((uv[:, 0] - K[0, 2]) / f, (uv[:, 1] - K[1, 2]) / f, np.ones(len(uv))))
    ray /= np.linalg.norm(ray, axis=1)[:, None]
    ang = [math.degrees(math.acos(float(np.clip(ray[i] @ ray[j], -1, 1)))) for i, j in combinations(range(len(uv)), 2)]
    idx = chon_bo_ba(uv)
    P = uv[idx]
    tri = []
    for i in range(3):
        a, b, c = P[i], P[(i + 1) % 3], P[(i + 2) % 3]
        v1, v2 = b - a, c - a
        n = np.linalg.norm(v1) * np.linalg.norm(v2)
        tri.append(math.degrees(math.acos(float(np.clip(v1 @ v2 / n, -1, 1)))) if n > 0 else 0.0)
    span = max(float(np.linalg.norm(X[i, :2] - X[j, :2])) for i, j in combinations(range(len(X)), 2))
    g = np.asarray(gt_xy, float)
    mean_r = float(np.mean(np.linalg.norm(X[:, :2] - g, axis=1)))   # CHAN DOAN: dung GT
    return dict(goc_chan_max_deg=max(ang), goc_chan_min_deg=min(ang), goc_tam_giac_min_deg=min(tri),
                gan_thang_hang=bool(min(tri) < 5.0), ty_le_chan_de_CHAN_DOAN=span / mean_r,
                span_m=span, khoang_cach_tb_CHAN_DOAN_m=mean_r)
