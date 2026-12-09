# -*- coding: utf-8 -*-
"""Ngân sách bất định GUM Supplement 1 cho bộ S3 (W1 p24_late, PnP-H0).

Chạy py -3.9 -B run_gum_monte_carlo.py --M 2000. Không chạy ở thời điểm tạo mã.
Các hàm từ cum_vi_tri.py và chay_colab.py được trích chọn có chủ đích để tránh
mọi tác dụng phụ khi import hai script gốc.
"""
from __future__ import annotations

import argparse
import copy
import csv
import json
import math
import multiprocessing as mp
import os
import statistics
import sys
import time
from pathlib import Path

# Each process runs one solver at a time; constrain numerical libraries to one
# internal thread so the process cap also bounds actual CPU concurrency.
for _thread_env in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[_thread_env] = "1"

import numpy as np

HERE = Path(__file__).resolve().parent
PROCESSING = HERE.parent
REPO = PROCESSING.parents[3]
TMP_CAMERA = REPO / "tmp" / "do_sai_so_do_sau" / "camera_nghieng"
PKG = PROCESSING / "goi_pnp_p3p"
SOLVER_DIR = PKG / "ma"
sys.path.insert(0, str(SOLVER_DIR))
import phuong_phap as pp  # noqa: E402

DATA_PATH = PKG / "dau_vao" / "dau_vao.json"
CAMERA_PATH = PROCESSING / "camera_tham_chieu_0612" / "camera_tham_chieu.json"
METHODS = ("W1_p24_late", "PnP-H0")
SOURCES = ("u_H", "u_tilt", "u_pixel", "u_focal", "u_landmark", "u_comp")
SIGMA_H_CASES = {"A_MEASURED_0.15m": (0.15, "[MEASURED]"), "B_ASSUMED_1.0m": (1.0, "[ASSUMED]")}
TILT_SIGMA_DEG = 2.0  # [ASSUMED] camera nghiêng, roll va pitch
PIXEL_SIGMA_PX = 8.0  # [ASSUMED] doc lap tung moc/tung truc
FOCAL_SIGMA_PX = 25.0  # [ASSUMED]
U_PIN_M = 0.8  # [PLACEHOLDER, CHUA DO]
U_MAP_M = 1.5  # [ASSUMED]
SIGMA_TREE_DEFAULT = math.sqrt(U_PIN_M ** 2 + U_MAP_M ** 2)
SIGMA_TREE_SENS = (0.5, 1.0, 2.0)
COMP_FALLBACK = 0.041  # [ASSUMED] chi de so sanh, khong dung lam mac dinh
ROLL_MAX_RAD = 0.35


def _extract_helpers(path, names):
    """Compile selected function AST nodes, avoiding imports and script side effects."""
    import ast
    tree = ast.parse(Path(path).read_text(encoding="utf-8"))
    nodes = [n for n in tree.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name in names]
    found = {n.name for n in nodes}
    if found != set(names):
        raise RuntimeError("Khong tim thay helper AST: " + ", ".join(sorted(set(names) - found)))
    module = ast.Module(body=nodes, type_ignores=[])
    ns = {"math": math, "np": np, "pp": pp, "copy": copy}
    exec(compile(module, str(path), "exec"), ns)
    return {name: ns[name] for name in names}


# AST reuse chính xác các helper được yêu cầu, không thực thi phần top-level của script.
_cam_helpers = _extract_helpers(PROCESSING / "camera_tham_chieu_0612" / "cum_vi_tri.py", ("ecef", "enu"))
ecef, enu = _cam_helpers["ecef"], _cam_helpers["enu"]
ecef.__globals__.update({"A": 6378137.0, "F": 1 / 298.257223563,
                         "E2": (1 / 298.257223563) * (2 - 1 / 298.257223563)})
_cluster_helper_ns = _extract_helpers(PROCESSING / "camera_tham_chieu_0612" / "cum_vi_tri.py", ("nhom_va_gt",))
_tilt_helper = _extract_helpers(TMP_CAMERA / "chay_colab.py", ("xoay",))["xoay"]


def init_worker():
    """Nạp phần cài đặt W1 riêng trong mỗi process (cần cho spawn trên Windows)."""
    pp.nap_bo_giai(PKG / "V7_Pro" / "app" / "google_colab_v3.py")


def xoay(ref, roll_deg, pitch_deg):
    """Dùng lại helper 2D chay_colab.py; pitch dùng cùng proxy quay trong mặt phẳng ảnh."""
    return _tilt_helper(ref, roll_deg + pitch_deg)


def identify_cluster(ref, camera):
    """Call AST-extracted nhom_va_gt from cum_vi_tri.py with its CAM global."""
    helper = _cluster_helper_ns["nhom_va_gt"]
    ns = helper.__globals__
    ns["CAM"] = camera
    ns["enu"] = enu
    return helper(ref)


def perturb_input(ref, z, comp_sigma, source, rng, sigma_tree=SIGMA_TREE_DEFAULT,
                  sigma_h=0.15, tilt=(0.0, 0.0)):
    # bo_gt() removes GT fields but only shallow-copies nested landmark dicts;
    # deep copy prevents each draw from mutating the shared source data.
    d = copy.deepcopy(pp.bo_gt(ref))
    sampled_h = float(ref["H"] + rng.normal(0, sigma_h)) if source in ("u_H", "ALL") else float(ref["H"])
    d["H"] = sampled_h
    if source in ("u_tilt", "ALL"):
        roll, pitch = rng.normal(0, TILT_SIGMA_DEG, 2)
        d = xoay(ref, roll, pitch)
        d["H"] = sampled_h
    if source in ("u_pixel", "ALL"):
        uv = np.asarray([m["pixel_uv"] for m in d["landmarks"]])
        uv += rng.normal(0, PIXEL_SIGMA_PX, uv.shape)
        for m, q in zip(d["landmarks"], uv):
            m["pixel_uv"] = q.tolist()
    if source in ("u_focal", "ALL"):
        d["focal_px"] = max(1e-3, float(d["focal_px"] + rng.normal(0, FOCAL_SIGMA_PX)))
    if source in ("u_landmark", "ALL"):
        delta = rng.normal(0, sigma_tree, (len(d["landmarks"]), 2))
        for m, q in zip(d["landmarks"], delta):
            m["enu_m"] = (np.asarray(m["enu_m"], float) + np.array([q[0], q[1], 0.0])).tolist()
    zz = np.asarray(z, float).copy()
    if source in ("u_comp", "ALL") and comp_sigma is not None:
        sig = np.asarray(comp_sigma, float)
        # Lognormal multiplier with E[multiplier]=1 for each marker.
        zz *= np.exp(rng.normal(0.0, sig, len(zz)) - 0.5 * sig * sig)
    return d, zz


def solve(method, ref, z, comp_sigma, source="nominal", rng=None, sigma_tree=SIGMA_TREE_DEFAULT,
          sigma_h=0.15, tilt=(0.0, 0.0), warm_start=None):
    if source == "nominal":
        d, zz = pp.bo_gt(ref), list(map(float, z))
    else:
        d, zz = perturb_input(ref, z, comp_sigma, source, rng, sigma_tree, sigma_h, tilt)
    if method == "W1_p24_late":
        # Giữ nguyên objective W1 và giới hạn roll mềm ±0,35 rad của bộ giải.
        ans = pp.w1(d, zz)
    else:
        if warm_start is None:
            ans = pp.pnp_h(d, roll_tu_do=False)
        else:
            # Same pnp_h objective/Jacobian/bounds; replace only its 120-start
            # generator with the converged full-grid nominal pose.
            original = pp.diem_xuat_phat
            pp.diem_xuat_phat = lambda X, H: [list(warm_start)]
            try:
                ans = pp.pnp_h(d, roll_tu_do=False)
            finally:
                pp.diem_xuat_phat = original
    if ans.get("xy") is None or not np.all(np.isfinite(ans["xy"])):
        raise RuntimeError("bo giai khong tra ve xy hop le")
    return np.asarray(ans["xy"], float)


def empirical_comp_sigma(item):
    z32 = np.asarray(item["nguon"]["day_du"]["z"], float)
    z24 = np.asarray(item["nguon"]["p24_late"]["z"], float)
    s32, s24 = z32 / z32.sum(), z24 / z24.sum()
    return np.abs(s24 / s32 - 1.0)


def summarize_delta(samples, nominal):
    q = np.asarray(samples, float)
    mean = q.mean(axis=0)
    return (float(np.sqrt(np.var(q[:, 0], ddof=0) + np.var(q[:, 1], ddof=0))),
            mean - np.asarray(nominal, float))


def run_image_job(job):
    item, method, hcase, M, seed, sigma_tree, warm_ok = job
    job_started = time.perf_counter()
    ref = item["ref"]
    z = item["nguon"]["p24_late"]["z"]
    compsig = empirical_comp_sigma(item) if method == "W1_p24_late" else None
    cluster = item["cluster"]
    target = item["target_xy"]
    rng = np.random.default_rng(seed)
    sigma_h, h_label = SIGMA_H_CASES[hcase]
    warm_start = None
    if method == "PnP-H0":
        nominal_answer = pp.pnp_h(pp.bo_gt(ref), roll_tu_do=False)
        nominal = np.asarray(nominal_answer["xy"], float)
        warm_start = (float(nominal[0]), float(nominal[1]),
                      math.radians(float(nominal_answer["yaw_deg"])),
                      math.radians(float(nominal_answer["pitch_deg"])))
    else:
        nominal = solve(method, ref, z, compsig)
    nominal_error = float(np.linalg.norm(nominal - target))
    oat = {}
    # Dung chung cac seed rieng theo nguon de ket qua tai lap doc lap voi scheduling.
    active_sources = SOURCES if method == "W1_p24_late" else tuple(s for s in SOURCES if s != "u_comp")
    for j, src in enumerate(active_sources):
        vals = []
        for _ in range(M):
            kwargs = dict(sigma_h=sigma_h if src == "u_H" else 0.0)
            vals.append(solve(method, ref, z, compsig, src,
                              np.random.default_rng(rng.integers(0, 2**63 - 1)),
                              sigma_tree=sigma_tree, warm_start=warm_start if warm_ok else None, **kwargs))
        oat[src] = summarize_delta(vals, nominal)
    joint = []
    for _ in range(M):
        joint.append(solve(method, ref, z, compsig, "ALL",
                           np.random.default_rng(rng.integers(0, 2**63 - 1)),
                           sigma_tree=sigma_tree, sigma_h=sigma_h,
                           warm_start=warm_start if warm_ok else None))
    uc, bias_joint = summarize_delta(joint, nominal)
    varsum = sum(v[0] * v[0] for v in oat.values())
    shares = {"share_" + k: (100.0 * v[0] * v[0] / varsum if varsum else 0.0) for k, v in oat.items()}
    # GPS sensitivity repeats only the u_landmark OAT, at alternate sigma_tree.
    sensitivity_values = {}
    for si, tree_sigma in enumerate(SIGMA_TREE_SENS):
        srng = np.random.default_rng(seed + 9001 + si)
        vals = [solve(method, ref, z, compsig, "u_landmark",
                      np.random.default_rng(srng.integers(0, 2**63 - 1)),
                      sigma_tree=tree_sigma, warm_start=warm_start if warm_ok else None)
                for _ in range(M)]
        sensitivity_values[f"u_landmark_sigma_tree_{tree_sigma:.1f}m"] = summarize_delta(vals, nominal)[0]
    cam_sigmas = {"D6": (0.14, 0.57), "D9": (0.3, 0.6), "khac": (0.0, 0.0)}
    se, sn = cam_sigmas.get(cluster, (0.0, 0.0))
    u_cam = math.hypot(se, sn)  # RMS ngang cua hai component dau vao tham chi chieu
    out = {"stem": item["stem"], "cluster": cluster, "method": method, "H_case": hcase,
           "sigma_H_m": sigma_h, "H_label": h_label, "sigma_tree_m": sigma_tree,
           "sigma_tree_label": "[ASSUMED composite; u_pin [PLACEHOLDER, CHƯA ĐO], u_map [ASSUMED]]",
           "u_pin_m": U_PIN_M, "u_pin_label": "[PLACEHOLDER, CHƯA ĐO]",
           "u_map_m": U_MAP_M, "u_map_label": "[ASSUMED]",
           "nominal_E_m": nominal[0], "nominal_N_m": nominal[1],
           "target_E_m": target[0], "target_N_m": target[1], "error_nominal_m": nominal_error,
           "u_c_m": uc, "bias_joint_E_m": bias_joint[0], "bias_joint_N_m": bias_joint[1],
           "U_k2_m": 2 * uc, "u_cam_ref_m": u_cam,
           "u_total_eval_m": math.sqrt(uc * uc + u_cam * u_cam),
           "u_comp_marker_sigma_relative": json.dumps(compsig.tolist(), ensure_ascii=False) if compsig is not None else "NA (PnP-H0 không dùng z)",
           "u_comp_fallback_4p1_percent_label": "[ASSUMED; chi de doi chieu]",
           "pnp_warm_start_validated": bool(warm_ok) if method == "PnP-H0" else "NA"}
    out.update({"u_" + k[2:] + "_m": v[0] for k, v in oat.items()})
    out.update({"bias_" + k[2:] + "_E_m": v[1][0] for k, v in oat.items()})
    out.update({"bias_" + k[2:] + "_N_m": v[1][1] for k, v in oat.items()})
    if "u_comp" not in oat:
        out["u_comp_m"] = "NA (PnP-H0 khong dung z)"
    out.update(shares)
    out.update(sensitivity_values)
    out["_elapsed_s"] = time.perf_counter() - job_started
    return out


def validate_pnp_warm(item):
    """Compare warm-start and exact 120-start solution on a deterministic edge sample."""
    ref, z = item["ref"], item["nguon"]["p24_late"]["z"]
    t = time.perf_counter()
    base = pp.pnp_h(pp.bo_gt(ref), roll_tu_do=False)
    nominal_s = time.perf_counter() - t
    warm = (float(base["xy"][0]), float(base["xy"][1]),
            math.radians(float(base["yaw_deg"])), math.radians(float(base["pitch_deg"])))
    d, _ = perturb_input(ref, z, None, "ALL", np.random.default_rng(42000 + sum(map(ord, item["stem"]))),
                         sigma_tree=SIGMA_TREE_DEFAULT, sigma_h=1.0)
    t = time.perf_counter()
    full = pp.pnp_h(d, roll_tu_do=False)
    full_s = time.perf_counter() - t
    original = pp.diem_xuat_phat
    pp.diem_xuat_phat = lambda X, H: [list(warm)]
    try:
        t = time.perf_counter()
        quick = pp.pnp_h(d, roll_tu_do=False)
        warm_s = time.perf_counter() - t
    finally:
        pp.diem_xuat_phat = original
    if full.get("xy") is None or quick.get("xy") is None:
        distance = float("inf")
    else:
        distance = float(np.linalg.norm(np.asarray(full["xy"]) - np.asarray(quick["xy"])))
    return {"stem": item["stem"], "distance_m": distance,
            "warm_xy": quick.get("xy"), "full_xy": full.get("xy"),
            "nominal_full_s": nominal_s, "edge_full_s": full_s, "edge_warm_s": warm_s}


def run_scan(item, method, kind, value):
    ref, target = item["ref"], item["target_xy"]
    z = item["nguon"]["p24_late"]["z"]
    compsig = empirical_comp_sigma(item) if method == "W1_p24_late" else None
    d = pp.bo_gt(ref)
    if kind == "H":
        d["H"] = float(ref["H"] + value)
    else:
        d = xoay(ref, value if kind == "roll" else 0.0, value if kind == "pitch" else 0.0)
    ans = pp.w1(d, z) if method == "W1_p24_late" else pp.pnp_h(d, roll_tu_do=False)
    if ans.get("xy") is None:
        return None
    return float(np.linalg.norm(np.asarray(ans["xy"]) - target))


def quantile_summary(vals):
    a = np.asarray(vals, float)
    return float(np.median(a)), float(np.quantile(a, .75) - np.quantile(a, .25)), float(np.max(a))


def write_csv(path, rows):
    if not rows:
        return
    # W1 has the u_comp contribution fields; PnP-H0 does not. Build a union
    # schema so mixed-method rows can be written without dropping either set.
    fieldnames = list(dict.fromkeys(key for row in rows for key in row))
    with path.open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="raise")
        w.writeheader(); w.writerows(rows)


def md_budget(rows, M):
    columns = [("u_H", "u_H_m", "H"), ("u_tilt", "u_tilt_m", "tilt"),
               ("u_pixel", "u_pixel_m", "pixel"), ("u_focal", "u_focal_m", "focal"),
               ("u_landmark", "u_landmark_m", "landmark"), ("u_comp", "u_comp_m", "comp")]
    labels = {"u_H": "[MEASURED] A / [ASSUMED] B", "u_tilt": "[ASSUMED]", "u_pixel": "[ASSUMED]",
              "u_focal": "[ASSUMED]",
              "u_landmark": "[ASSUMED composite; u_pin [PLACEHOLDER, CHƯA ĐO], u_map [ASSUMED]]",
              "u_comp": "[MEASURED]", "u_c": "[MIXED: MEASURED + ASSUMED]",
              "U (k=2)": "[MIXED: MEASURED + ASSUMED]",
              "u_total_eval": "[MIXED + measured camera reference]"}
    lines = ["# Ngân sách bất định GUM Supplement 1", "", f"Mỗi ước lượng dùng M={M} mẫu. Mỗi u là độ không đảm bảo chuẩn theo RMS ngang `sqrt(var(E)+var(N))`, tính quanh trung bình Monte Carlo. Bias E/N so với nghiệm danh định được ghi riêng trong CSV.",
             "Tỷ phần phương sai OAT = u_j²/Σu_k² cho từng ảnh. Tỷ phần chỉ mô tả ngân sách OAT.", ""]
    for method in METHODS:
        for case in SIGMA_H_CASES:
            sub = [r for r in rows if r["method"] == method and r["H_case"] == case]
            lines += [f"## {method}, {case}", "", "Thống kê trên 15 ảnh: trung vị / IQR / lớn nhất (m).", "", "| Đại lượng | Nhãn | Trung vị | IQR | Max |", "|---|---|---:|---:|---:|"]
            fields = columns + [("u_c", "u_c_m", "uc"), ("U (k=2)", "U_k2_m", "U"), ("u_cam_ref", "u_cam_ref_m", "cam"), ("u_total_eval", "u_total_eval_m", "ut")]
            for key, field, _ in fields:
                if key == "u_comp" and method != "W1_p24_late":
                    continue
                vals = [float(r[field]) for r in sub]
                med, iqr, mx = quantile_summary(vals)
                label = labels.get(key, "[MEASURED]" if key == "u_cam_ref" else "[MEASURED+reference]")
                lines.append(f"| {key} | {label} | {med:.4f} | {iqr:.4f} | {mx:.4f} |")
            lines += ["", "Theo cụm (trung vị / IQR / max, m):", "", "| Cụm | n | u_H | u_tilt | u_pixel | u_focal | u_landmark | u_comp | u_c | U | u_total_eval |", "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
            for c in ("D6", "D9", "khac"):
                rr = [r for r in sub if r["cluster"] == c]
                def fmt(field):
                    if not rr: return "—"
                    a = [float(x[field]) for x in rr]; return f"{np.median(a):.3f} / {np.quantile(a,.75)-np.quantile(a,.25):.3f} / {max(a):.3f}"
                comp = fmt("u_comp_m") if method == "W1_p24_late" else "— (PnP-H0 không dùng z)"
                lines.append("| %s | %d | %s |" % (c, len(rr), " | ".join([fmt(f) for f in ("u_H_m", "u_tilt_m", "u_pixel_m", "u_focal_m", "u_landmark_m")] + [comp] + [fmt(f) for f in ("u_c_m", "U_k2_m", "u_total_eval_m")])) )
            lines += ["", "Đóng góp phương sai OAT theo ảnh (trung vị / IQR / max, %):", "", "| Cụm | u_H | u_tilt | u_pixel | u_focal | u_landmark | u_comp |", "|---|---:|---:|---:|---:|---:|---:|"]
            for c in ("D6", "D9", "khac"):
                rr = [r for r in sub if r["cluster"] == c]
                def fmt_share(field):
                    if not rr: return "—"
                    vals = [float(x[field]) for x in rr if field in x and x[field] != "NA (PnP-H0 khong dung z)"]
                    if not vals: return "—"
                    return f"{np.median(vals):.1f} / {np.quantile(vals,.75)-np.quantile(vals,.25):.1f} / {max(vals):.1f}"
                comp_share = fmt_share("share_u_comp") if method == "W1_p24_late" else "—"
                fields_share = [fmt_share("share_" + src) for src in SOURCES if src != "u_comp"] + [comp_share]
                lines.append(f"| {c} | " + " | ".join(fields_share) + " |")
            lines.append("")
    lines += ["## Ghi chú", "", "- `u_comp` dùng [MEASURED] tỷ lệ lệch thực nghiệm theo từng mốc từ `z/sum(z)` của p24_late so với day_du; nhiễu độc lập từng mốc.",
              "- Độ nhạy landmark dùng σ_pin=0,8 m [PLACEHOLDER, CHƯA ĐO] và σ_map=1,5 m [ASSUMED]; tổ hợp σ_tree=√(0,8²+1,5²)=%.3f m là giả định tổng hợp. Bảng nhạy thêm σ_tree = 0,5 / 1,0 / 2,0 m [ASSUMED]." % SIGMA_TREE_DEFAULT,
              "- u_cam_ref riêng: D6 σE=0,14 m, σN=0,57 m; D9 σE=0,3 m, σN=0,6 m [MEASURED]. Cụm thứ ba chưa đo, tạm đặt 0. `u_total_eval = sqrt(u_c² + u_cam_ref²)`, không cộng u_cam_ref vào u_c.",
              "- 4,1% đều chỉ là tùy chọn dự phòng [ASSUMED], chỉ dùng ở kiểm tra IMG20261023121101.",
              "- Limitations: chưa mô hình hóa nhiễu của chính Depth Pro và nghiêng tòa nhà trên ảnh vệ tinh.", ""]
    return "\n".join(lines)


def write_scans(items, path):
    lines = ["# Quét độ cao và nghiêng", "", "Sai số ngang so với camera tham chiếu mới; mỗi ô là trung bình / trung vị (m), trên 15 ảnh. Hai bộ giải được báo riêng.", ""]
    for method in METHODS:
        lines += [f"## {method}", "", "### (a) Lệch H", "", "| ΔH (m) | Trung bình (m) | Trung vị (m) |", "|---:|---:|---:|"]
        for delta in (0, .25, -.25, .5, -.5, 1, -1, 2, -2):
            vals = [run_scan(it, method, "H", delta) for it in items]
            vals = [v for v in vals if v is not None]
            lines.append(f"| {delta:+.2f} | {statistics.mean(vals):.4f} | {statistics.median(vals):.4f} |")
        lines += ["", "### (b) Nghiêng quanh từng trục", "", "| Trục | Góc tuyệt đối (°) | Trung bình (m) | Trung vị (m) |", "|---|---:|---:|---:|"]
        for axis in ("roll", "pitch"):
            for deg in (0, 1, 2, 5):
                vals = [run_scan(it, method, axis, deg) for it in items]
                vals = [v for v in vals if v is not None]
                lines.append(f"| {axis} | {deg} | {statistics.mean(vals):.4f} | {statistics.median(vals):.4f} |")
        lines.append("")
    lines += ["Nghiêng giả lập roll/pitch đều dùng phép quay 2D quanh tâm ảnh trích từ `chay_colab.py`; pitch là proxy nghiêng ảnh theo đúng phép quay mặt phẳng, không phải mô hình phối cảnh camera. Mỗi trục được quét riêng. W1 giữ roll mềm ±0,35 rad; PnP-H0 khóa roll=0.", ""]
    path.write_text("\n".join(lines), encoding="utf-8")


def measure_pilot(items, target_M, workers, seed, pilot_M=None):
    """Timed small representative batch; extrapolate CPU work and wall time."""
    pilot_M = max(1, min(target_M, 2)) if pilot_M is None else max(1, min(pilot_M, 2))
    validation_items = items[:1] if target_M <= 2 else items
    tval = time.perf_counter()
    with mp.Pool(processes=min(workers, len(validation_items)), initializer=init_worker) as pool:
        validation = list(pool.map(validate_pnp_warm, validation_items))
    validation_seconds = time.perf_counter() - tval
    warm_ok = all(r["distance_m"] <= 0.05 for r in validation)
    max_diff = max((r["distance_m"] for r in validation), default=0.0)
    print(f"Kiểm tra warm-start PnP trên {len(validation)} mẫu biên: max |xy_full−xy_warm|={max_diff:.4f} m; {('đạt ngưỡng 0,05 m' if warm_ok else 'không đạt, dùng full-grid cho MC')}; mất {validation_seconds:.1f} s.", flush=True)
    jobs = [(items[0], method, "A_MEASURED_0.15m", pilot_M,
             seed + 17 * i, SIGMA_TREE_DEFAULT, warm_ok)
            for i, method in enumerate(METHODS)]
    t0 = time.perf_counter()
    with mp.Pool(processes=min(workers, len(jobs)), initializer=init_worker) as pool:
        pilot_rows = list(pool.map(run_image_job, jobs))
    elapsed = time.perf_counter() - t0
    # Per-method timed pilot rows allow separate rates for W1 full solves and
    # PnP warm-start solves. Deterministic scans remain full-grid.
    rates = {}
    for row in pilot_rows:
        method = row["method"]
        if method == "W1_p24_late":
            rates[method] = row["_elapsed_s"] / (1 + 10 * pilot_M)
    pnp_warm_rate = float(np.median([r["edge_warm_s"] for r in validation]))
    pnp_full_rate = float(np.median([r["edge_full_s"] for r in validation]))
    n = len(items) * len(SIGMA_H_CASES)
    w1_rows = len(items) * len(SIGMA_H_CASES)
    w1_scans = len(items) * 17
    pnp_scans = len(items) * 17
    w1_mc = w1_rows * (1 + 10 * target_M) + w1_scans + (1 + 2 * target_M)
    pnp_rows = len(items) * len(SIGMA_H_CASES)
    pnp_mc = pnp_rows * pnp_full_rate + pnp_rows * 9 * target_M * (pnp_warm_rate if warm_ok else pnp_full_rate)
    pnp_work = pnp_mc + pnp_scans * pnp_full_rate + len(items) * (2 * pnp_full_rate + pnp_warm_rate)
    cpu_seconds = w1_mc * rates["W1_p24_late"] + pnp_work
    wall = cpu_seconds / workers
    print(f"Pilot đo thực tế: M={pilot_M}, thời gian hai lượt đại diện {elapsed:.2f} s; W1≈{rates['W1_p24_late']:.3f} s/lượt; PnP-H0 MC={'warm' if warm_ok else 'full-grid'}≈{(pnp_warm_rate if warm_ok else pnp_full_rate):.3f} s/lượt; PnP full-grid≈{pnp_full_rate:.3f} s/lượt.", flush=True)
    print(f"Ước tính trước chạy đầy đủ (gồm scans, outlier và warm validation): khoảng {cpu_seconds/3600:.2f} giờ CPU, ~{wall/3600:.2f} giờ trôi qua với {workers} workers (ngoại suy pilot).", flush=True)
    return elapsed, pilot_rows, validation, warm_ok


def outlier_comp_check(item, M, seed):
    """So sánh u_comp theo marker thực nghiệm với mức đều dự phòng 4.1%."""
    method, ref = "W1_p24_late", item["ref"]
    z = item["nguon"]["p24_late"]["z"]
    nominal = solve(method, ref, z, empirical_comp_sigma(item))
    results = []
    for label, sigmas in (("marker_measured", empirical_comp_sigma(item)),
                          ("uniform_4.1pct_ASSUMED", np.full(len(z), COMP_FALLBACK))):
        rng = np.random.default_rng(seed)
        vals = [solve(method, ref, z, sigmas, "u_comp", rng) for _ in range(M)]
        u, bias = summarize_delta(vals, nominal)
        results.append({"mode": label, "u_comp_m": u, "bias_E_m": bias[0], "bias_N_m": bias[1],
                        "marker_sigma_relative": json.dumps(np.asarray(sigmas).tolist())})
    return results


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--M", type=int, default=2000, help="Số mẫu mỗi nguồn và tổng hợp, tối đa 10000")
    worker_cap = min(7, max(1, int((os.cpu_count() or 1) * 0.9)))
    ap.add_argument("--workers", type=int, default=worker_cap, help=f"Số tiến trình (tối đa {worker_cap}, không quá 90% logical CPUs)")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--pilot-M", type=int, default=2, help="M nhỏ cho batch pilot đo thời gian trước run")
    ap.add_argument("--pilot", action="store_true", help="Chỉ đo thử 1 ảnh, 1 method, 1 case; không ghi đầu ra chuẩn")
    args = ap.parse_args()
    if not (1 <= args.M <= 10000): ap.error("--M phải trong [1, 10000]")
    if not (1 <= args.pilot_M <= 10): ap.error("--pilot-M phải trong [1, 10]")
    if not (1 <= args.workers <= worker_cap): ap.error(f"--workers phải trong [1, {worker_cap}], giới hạn 90% logical CPUs")
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))["bo"]["S3"]
    camera = json.loads(CAMERA_PATH.read_text(encoding="utf-8"))["camera"]
    items = []
    for it in data:
        cluster, target = identify_cluster(it["ref"], camera)
        it = dict(it); it["cluster"] = cluster; it["target_xy"] = target.tolist(); items.append(it)
    print(f"Đầu vào S3: {len(items)} ảnh; M={args.M}; workers={args.workers}; seed={args.seed}; σ_tree mặc định={SIGMA_TREE_DEFAULT:.3f} m.", flush=True)
    _, pilot_rows, validations, warm_ok = measure_pilot(items, args.M, args.workers, args.seed,
                                                         pilot_M=args.pilot_M if args.pilot else None)
    if args.pilot:
        print("Pilot-only: đã dừng sau kiểm tra đại diện; không chạy Monte Carlo đầy đủ và không ghi bảng đầu ra.", flush=True)
        return
    init_worker()  # scan tuần tự phía parent process
    csv_path = HERE / "gum_per_image.csv"
    rows = []
    if csv_path.exists():
        # Resume only rows that were fully written by a prior interrupted run.
        # The CSV currently contains two complete PnP rows from the first pass.
        with csv_path.open("r", newline="", encoding="utf-8-sig") as f:
            rows = [r for r in csv.DictReader(f)
                    if r.get("stem") and r.get("method") and r.get("H_case") and r.get("u_c_m")]
    done = {(r["stem"], r["method"], r["H_case"]) for r in rows}
    main_jobs = []
    for item in items:
        for method in METHODS:
            for hcase in SIGMA_H_CASES:
                if (item["stem"], method, hcase) in done:
                    continue
                seed = args.seed + sum(map(ord, item["stem"])) * 1009 + METHODS.index(method) * 101 + list(SIGMA_H_CASES).index(hcase) * 17
                main_jobs.append((item, method, hcase, args.M, seed, SIGMA_TREE_DEFAULT, warm_ok))
    print(f"Tiếp tục từ {len(done)} dòng đã ghi; còn {len(main_jobs)} job Monte Carlo.", flush=True)
    t0 = time.perf_counter()
    with mp.Pool(processes=args.workers, initializer=init_worker) as pool:
        for row in pool.imap_unordered(run_image_job, main_jobs, chunksize=1):
            row.pop("_elapsed_s", None)
            rows.append(row)
            # Checkpoint each completed image/method/H case for safe resumption.
            write_csv(csv_path, rows)
    elapsed = time.perf_counter() - t0
    sensitivity_rows = []
    for row in rows:
        for sigma in SIGMA_TREE_SENS:
            sensitivity_rows.append({"stem": row["stem"], "cluster": row["cluster"], "method": row["method"],
                                     "H_case": row["H_case"], "sigma_tree_m": sigma,
                                     "u_landmark_m": row[f"u_landmark_sigma_tree_{sigma:.1f}m"], "label": "[ASSUMED]", "M": args.M})
    rows.sort(key=lambda r: (r["stem"], r["method"], r["H_case"]))
    write_csv(csv_path, rows)
    write_csv(HERE / "gum_tree_sensitivity.csv", sensitivity_rows)
    budget = md_budget(rows, args.M).splitlines()
    outlier = next(it for it in items if it["stem"] == "IMG20261023121101")
    checks = outlier_comp_check(outlier, args.M, args.seed + 121101)
    budget += ["", "## Kiểm tra ảnh IMG20261023121101: u_comp theo từng mốc và đồng đều 4,1%", "",
               "| Nhiễu | Nhãn | u_comp (m) | Bias E (m) | Bias N (m) | σ tương đối từng mốc |", "|---|---|---:|---:|---:|---|"]
    for check in checks:
        label = "[MEASURED]" if check["mode"] == "marker_measured" else "[ASSUMED]"
        budget.append(f"| {check['mode']} | {label} | {check['u_comp_m']:.4f} | {check['bias_E_m']:.4f} | {check['bias_N_m']:.4f} | `{check['marker_sigma_relative']}` |")
    budget += ["", "Độ nhạy riêng của u_landmark với σ_tree=0,5 / 1,0 / 2,0 m [ASSUMED] có cột trên từng ảnh trong `gum_per_image.csv` và bảng chi tiết `gum_tree_sensitivity.csv`; chỉ nguồn GPS được lặp lại trong phân tích độ nhạy.", ""]
    (HERE / "gum_budget_table.md").write_text("\n".join(budget), encoding="utf-8")
    write_scans(items, HERE / "gum_quet_H_nghieng.md")
    write_csv(HERE / "gum_pnp_warm_validation.csv", validations)
    print(f"Hoàn tất {len(rows)} dòng ảnh và {len(sensitivity_rows)} dòng độ nhạy; thời gian {elapsed/3600:.2f} giờ; đã ghi CSV và bảng Markdown.", flush=True)


if __name__ == "__main__":
    main()
