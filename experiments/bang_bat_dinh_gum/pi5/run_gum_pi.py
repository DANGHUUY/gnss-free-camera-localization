# -*- coding: utf-8 -*-
"""Ngân sách bất định GUM Supplement 1 (v2) cho bộ S3 (W1 p24_late, PnP-H0).

Chạy: py -3.9 -B run_gum_monte_carlo_v2.py --M 2000 --workers 7
Chỉ kiểm thu danh định 2023 (không chạy Monte Carlo):
    py -3.9 -B run_gum_monte_carlo_v2.py --check-only
Chỉ kiểm tra pilot:
    py -3.9 -B run_gum_monte_carlo_v2.py --pilot --pilot-M 1 --workers 2

Bản v2 dùng tọa độ ghim lặp ảnh vệ tinh năm 2023 và độ lặp ghim u_pin đo thực tế
theo từng cây vật lý; không sửa bản cũ run_gum_monte_carlo.py và không viết lại
toán của bộ giải (import phuong_phap như bản cũ).
"""
from __future__ import annotations

import argparse
import ast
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

# Mỗi tiến trình chạy một bộ giải; khóa luồng nội bộ BLAS/OpenMP về 1 để giới hạn
# số tiến trình thực sự kiểm soát được tải CPU.
for _thread_env in (
    "OMP_NUM_THREADS",
    "MKL_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ[_thread_env] = "1"

import numpy as np

HERE = Path(__file__).resolve().parent
PROCESSING = HERE.parent.parent  # ban chay voi do sau Pi 5 nam sau them mot cap
PKG = PROCESSING / "goi_pnp_p3p"
SOLVER_DIR = PKG / "ma"
sys.path.insert(0, str(SOLVER_DIR))
import phuong_phap as pp  # noqa: E402

DATA_PATH = HERE / "dau_vao_pi.json"  # z cua p24_late lay tu Pi 5 ngay 07/12/2026
D6_PINS_PATH = HERE / "ghim_lap_D6.json"
D9_PINS_PATH = HERE / "ghim_lap_D9.json"
C3_PINS_PATH = HERE / "ghim_lap_C3_2023.json"
V1_CSV_PATH = HERE / "gum_per_image.csv"

# Đường dẫn tùy chọn tới helper xoay 2D gốc (nếu chạy trong cây thư mục đầy đủ).
_REPO_CANDIDATE = PROCESSING.parents[3] if len(PROCESSING.parents) > 3 else None
TMP_CAMERA_SCRIPT = (
    _REPO_CANDIDATE / "tmp" / "do_sai_so_do_sau" / "camera_nghieng" / "chay_colab.py"
    if _REPO_CANDIDATE is not None
    else None
)

# Hằng số ellipsoid WGS84 (khớp 100% ENU trong dau_vao.json).
WGS84_A = 6378137.0
WGS84_F = 1.0 / 298.257223563
WGS84_E2 = WGS84_F * (2.0 - WGS84_F)

METHODS = ("W1_p24_late", "PnP-H0")
CLUSTERS = ("D6", "D9", "C3")
SOURCES = ("u_H", "u_tilt", "u_pixel", "u_focal", "u_landmark", "u_comp")
SIGMA_H_CASES = {
    "A_MEASURED_0.15m": (0.15, "[MEASURED]"),
    "B_ASSUMED_1.0m": (1.0, "[ASSUMED]"),
}

TILT_SIGMA_DEG = 2.0  # [ASSUMED] chỉ dùng ROLL (phép xoay 2D quanh tâm ảnh)
PIXEL_SIGMA_PX = 8.0  # [ASSUMED] độc lập từng mốc, từng trục (u, v)
FOCAL_SIGMA_PX = 25.0  # [ASSUMED]
YEAR_SHIFT_D6_67_EN_M = (0.19, 1.88)  # [MEASURED] vector hiệu chỉnh 2021 -> 2023 cho D6 cây 6, 7 (+E, +N)
YEAR_SHIFT_SIGMA_D6_67_M = 0.8  # [ASSUMED] độ bất định do hiệu chỉnh năm 2021 -> 2023 cho D6 cây 6, 7
U_MAP_SENS_M = 1.5  # [ASSUMED] chỉ dùng làm cột độ nhạy u_map = 1,5 m, không đưa vào mặc định
COMP_FALLBACK = 0.041  # [ASSUMED] chỉ để đối chiếu ảnh IMG20261023121101, không dùng làm mặc định
ROLL_MAX_RAD = 0.35

# Tọa độ camera tham chiếu 2023 [MEASURED] (C3 lấy trung bình trường cam trong ghim_lap_C3_2023.json).
CAM_REF_FIXED = {
    "D6": (21.0042301, 105.8429867),
    "D9": (21.003906, 105.843735),
}

# Độ lặp tọa độ camera tham chiếu u_cam_ref (σE, σN, m) [MEASURED], tách riêng khỏi u_c.
CAM_REF_SIGMA_FALLBACK = {
    "D6": (0.14, 0.57),
    "D9": (0.30, 0.60),
    "C3": (0.97, 0.68),
}

# Giá trị kiểm thu danh định 2023 từ bang3_toa_do_2023.txt (sai số ngang 15 ảnh, m).
ACCEPTANCE_TARGETS_2023 = {
    "PnP-H0": {"mean": 4.69, "median": 3.46},
    "W1_p24_late": {"mean": 4.44, "median": 3.92},  # Pi 5 qnnpack
    "W1_day_du": {"mean": 5.23, "median": 4.31},
}
ACCEPTANCE_TOL_M = 0.05

# Bảng đối chiếu u_pin (độ lặp ghim, m) [MEASURED] để kiểm tra nhất quán khi nạp JSON.
EXPECTED_UPIN_REF = {
    "D6_1": 0.65,
    "D6_2": 0.71,
    "D6_3": 0.47,
    "D6_4": 0.34,
    "D6_5": 0.32,
    "D6_6": 0.68,
    "D6_7": 0.68,
    "D9_A": 0.71,
    "D9_B": 0.31,
    "D9_C": 0.40,
    "C3_1": 0.24,
    "C3_2": 0.36,
    "C3_4": 0.48,
}


def ecef(lat: float, lon: float, alt: float = 0.0) -> np.ndarray:
    """Chuyển WGS84 (lat, lon, alt) sang ECEF (m)."""
    la, lo = math.radians(lat), math.radians(lon)
    sl, cl = math.sin(la), math.cos(la)
    n_rad = WGS84_A / math.sqrt(1.0 - WGS84_E2 * sl * sl)
    return np.array(
        [
            (n_rad + alt) * cl * math.cos(lo),
            (n_rad + alt) * cl * math.sin(lo),
            (n_rad * (1.0 - WGS84_E2) + alt) * sl,
        ],
        dtype=float,
    )


def enu(
    lat: float,
    lon: float,
    lat0: float,
    lon0: float,
    alt: float = 0.0,
    alt0: float = 0.0,
) -> np.ndarray:
    """Chuyển WGS84 (lat, lon, alt) sang ENU cục bộ (m) gốc tại (lat0, lon0, alt0)."""
    d = ecef(lat, lon, alt) - ecef(lat0, lon0, alt0)
    la, lo = math.radians(lat0), math.radians(lon0)
    sl, cl, so, co = math.sin(la), math.cos(la), math.sin(lo), math.cos(lo)
    rot = np.array(
        [
            [-so, co, 0.0],
            [-sl * co, -sl * so, cl],
            [cl * co, cl * so, sl],
        ],
        dtype=float,
    )
    return rot @ d


def offset_latlon(lat: float, lon: float, d_east_m: float, d_north_m: float) -> tuple[float, float]:
    """Dịch chuyển một điểm WGS84 theo vector cục bộ (+Đông, +Bắc, m)."""
    la = math.radians(lat)
    sl, cl = math.sin(la), math.cos(la)
    denom = 1.0 - WGS84_E2 * sl * sl
    n_rad = WGS84_A / math.sqrt(denom)
    m_rad = WGS84_A * (1.0 - WGS84_E2) / (denom ** 1.5)
    dlat = math.degrees(d_north_m / m_rad)
    dlon = math.degrees(d_east_m / (n_rad * cl))
    return lat + dlat, lon + dlon


def _try_extract_xoay_helper():
    """Nếu tìm thấy chay_colab.py trong repo đầy đủ thì trích xuất hàm xoay() qua AST."""
    if TMP_CAMERA_SCRIPT is None or not TMP_CAMERA_SCRIPT.exists():
        return None
    try:
        tree = ast.parse(TMP_CAMERA_SCRIPT.read_text(encoding="utf-8"))
        nodes = [
            n
            for n in tree.body
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == "xoay"
        ]
        if not nodes:
            return None
        module = ast.Module(body=nodes, type_ignores=[])
        ns = {"math": math, "np": np, "pp": pp, "copy": copy}
        exec(compile(module, str(TMP_CAMERA_SCRIPT), "exec"), ns)
        return ns["xoay"]
    except Exception:
        return None


_EXTERNAL_XOAY = _try_extract_xoay_helper()


def xoay_roll(ref: dict, roll_deg: float) -> dict:
    """Mô phỏng nghiêng ROLL bằng phép xoay 2D pixel quanh tâm ảnh (W/2, H/2).

    Nếu có helper `xoay` từ chay_colab.py thì gọi lại; nếu không (chạy độc lập từ
    gói zip) thì dùng trực tiếp phép xoay 2D quanh tâm ảnh. Bản v2 chỉ lấy mẫu ROLL
    (không cộng thêm pitch giả lập như bản v1).
    """
    if _EXTERNAL_XOAY is not None:
        return copy.deepcopy(_EXTERNAL_XOAY(ref, roll_deg))
    d = copy.deepcopy(pp.bo_gt(ref))
    w, h = d["image_size_wh"]
    cx, cy = w / 2.0, h / 2.0
    th = math.radians(roll_deg)
    c, s = math.cos(th), math.sin(th)
    for m in d["landmarks"]:
        u, v = float(m["pixel_uv"][0]), float(m["pixel_uv"][1])
        du, dv = u - cx, v - cy
        m["pixel_uv"] = [cx + du * c - dv * s, cy + du * s + dv * c]
    return d


def compute_raw_pin_stats(pins: list[list[float]]) -> dict:
    """Tính trung bình (lat, lon) và độ lặp ghim (sE, sN, u_pin, ddof=1) từ ghim thô."""
    arr = np.asarray(pins, dtype=float)
    mean_lat = float(arr[:, 0].mean())
    mean_lon = float(arr[:, 1].mean())
    pts_en = np.array([enu(la, lo, mean_lat, mean_lon)[:2] for la, lo in arr], dtype=float)
    ddof = 1 if len(arr) > 1 else 0
    s_e = float(np.std(pts_en[:, 0], ddof=ddof))
    s_n = float(np.std(pts_en[:, 1], ddof=ddof))
    u_pin = math.hypot(s_e, s_n)
    return {
        "n": len(arr),
        "mean": (mean_lat, mean_lon),
        "sE": s_e,
        "sN": s_n,
        "u_pin": u_pin,
    }


def load_2023_catalog() -> tuple[dict, dict, dict]:
    """Nạp danh mục cây vật lý 2023, tọa độ camera 2023 và độ lặp u_cam_ref."""
    d6_data = json.loads(D6_PINS_PATH.read_text(encoding="utf-8"))
    d9_data = json.loads(D9_PINS_PATH.read_text(encoding="utf-8"))
    c3_data = json.loads(C3_PINS_PATH.read_text(encoding="utf-8"))

    trees = {}
    # D6 cây 1-7 (cây 6, 7 cộng vector +0,19 m Đông, +1,88 m Bắc và +0,8 m bất định hiệu chỉnh năm).
    for k in range(1, 8):
        st = d6_data["stats"][str(k)]
        lat_raw, lon_raw = float(st["mean"][0]), float(st["mean"][1])
        u_pin = float(st["u_pin"])
        if k in (6, 7):
            lat_2023, lon_2023 = offset_latlon(lat_raw, lon_raw, *YEAR_SHIFT_D6_67_EN_M)
            sigma_tree = math.hypot(u_pin, YEAR_SHIFT_SIGMA_D6_67_M)
            label = "[MIXED: MEASURED u_pin + ASSUMED 0.8 m hiệu chỉnh năm 2021->2023]"
        else:
            lat_2023, lon_2023 = lat_raw, lon_raw
            sigma_tree = u_pin
            label = "[MEASURED u_pin]"
        trees[f"D6_{k}"] = {
            "gps_2023": (lat_2023, lon_2023),
            "gps_raw_mean": (lat_raw, lon_raw),
            "u_pin_m": u_pin,
            "sigma_tree_m": sigma_tree,
            "label": label,
            "year_adjusted": k in (6, 7),
        }

    # D9: D9_A, D9_B, D9_C_2023
    for src_key, tree_name in (("D9_A", "D9_A"), ("D9_B", "D9_B"), ("D9_C_2023", "D9_C")):
        st = d9_data[src_key]
        lat_2023, lon_2023 = float(st["mean"][0]), float(st["mean"][1])
        u_pin = float(st["u_pin"])
        trees[tree_name] = {
            "gps_2023": (lat_2023, lon_2023),
            "gps_raw_mean": (lat_2023, lon_2023),
            "u_pin_m": u_pin,
            "sigma_tree_m": u_pin,
            "label": "[MEASURED u_pin]",
            "year_adjusted": False,
        }

    # C3: t1, t2, t4 (ghim thô, tự tính trung bình và độ lặp ddof=1)
    for raw_key, tree_name in (("t1", "C3_1"), ("t2", "C3_2"), ("t4", "C3_4")):
        st = compute_raw_pin_stats(c3_data[raw_key])
        trees[tree_name] = {
            "gps_2023": st["mean"],
            "gps_raw_mean": st["mean"],
            "u_pin_m": st["u_pin"],
            "sigma_tree_m": st["u_pin"],
            "label": "[MEASURED u_pin]",
            "year_adjusted": False,
        }

    # Camera tham chiếu 2023 và độ lặp u_cam_ref [MEASURED]
    cam_c3_stats = compute_raw_pin_stats(c3_data["cam"])
    cam_coords = {
        "D6": CAM_REF_FIXED["D6"],
        "D9": CAM_REF_FIXED["D9"],
        "C3": cam_c3_stats["mean"],
    }
    cam_sigmas = {
        "D6": CAM_REF_SIGMA_FALLBACK["D6"],
        "D9": CAM_REF_SIGMA_FALLBACK["D9"],
        # Dùng giá trị tính từ ghim thô C3 (0.9663, 0.6839 m — khớp 0.97, 0.68 m).
        "C3": (cam_c3_stats["sE"], cam_c3_stats["sN"]),
    }
    return trees, cam_coords, cam_sigmas


def prepare_items_2023(raw_s3: list[dict], trees: dict, cam_coords: dict) -> list[dict]:
    """Ánh xạ 15 ảnh S3 sang tọa độ ghim 2023 theo vị trí vật lý và tính lại ENU."""
    c3_id_map = {"tree_1": "C3_1", "tree_2": "C3_2", "tree_4": "C3_4"}
    items = []
    for raw_it in raw_s3:
        it = copy.deepcopy(raw_it)
        ref = it["ref"]
        lms = ref["landmarks"]

        # Nhận diện cụm C3 trước bằng vị trí địa lý gần cụm C3 (< 10 m) và id tree_1/2/4.
        is_c3 = True
        for m in lms:
            if m["id"] not in c3_id_map:
                is_c3 = False
                break
            t_lat, t_lon = trees[c3_id_map[m["id"]]]["gps_2023"]
            dist_c3 = float(np.linalg.norm(enu(t_lat, t_lon, m["gps"][0], m["gps"][1])[:2]))
            if dist_c3 >= 3.0:
                is_c3 = False
                break

        physical_ids = []
        match_dists_m = []
        landmark_sigmas = []
        landmark_upins = []
        landmark_labels = []

        for m in lms:
            lat_old, lon_old, alt_old = float(m["gps"][0]), float(m["gps"][1]), float(m["gps"][2])
            if is_c3:
                best_name = c3_id_map[m["id"]]
                t_info = trees[best_name]
                dist_2023 = float(np.linalg.norm(enu(t_info["gps_2023"][0], t_info["gps_2023"][1], lat_old, lon_old)[:2]))
            else:
                # Gom cây theo vị trí vật lý gần nhất (so với tọa độ 2023).
                candidates = []
                for name, t_info in trees.items():
                    if name.startswith("C3_"):
                        continue
                    d_2023 = float(np.linalg.norm(enu(t_info["gps_2023"][0], t_info["gps_2023"][1], lat_old, lon_old)[:2]))
                    d_raw = float(np.linalg.norm(enu(t_info["gps_raw_mean"][0], t_info["gps_raw_mean"][1], lat_old, lon_old)[:2]))
                    candidates.append((d_2023, d_raw, name))
                candidates.sort(key=lambda x: x[0])
                dist_2023, dist_raw, best_name = candidates[0]
                t_info = trees[best_name]
                # Ngưỡng chuẩn < 3,0 m; riêng D6_6/D6_7 có dịch chuyển hiệu chỉnh năm 2021->2023
                # và sai lệch ghim gốc ở D6_7 nên cho phép tới 6,0 m (đồng thời kiểm tra cách cây thứ 2 > 5 m).
                limit_m = 6.0 if t_info["year_adjusted"] else 3.0
                if dist_2023 >= limit_m:
                    raise RuntimeError(
                        f"Không khớp được cây vật lý cho {it['stem']} ({m['id']}): "
                        f"gần nhất {best_name} cách {dist_2023:.2f} m (ngưỡng {limit_m:.1f} m)."
                    )
                if len(candidates) > 1 and candidates[1][0] - dist_2023 < 3.0:
                    raise RuntimeError(
                        f"Mơ hồ vị trí vật lý cho {it['stem']} ({m['id']}): "
                        f"{best_name} ({dist_2023:.2f} m) quá gần {candidates[1][2]} ({candidates[1][0]:.2f} m)."
                    )

            new_lat, new_lon = t_info["gps_2023"]
            m["gps"] = [new_lat, new_lon, alt_old]
            m["physical_id"] = best_name
            physical_ids.append(best_name)
            match_dists_m.append(dist_2023)
            landmark_sigmas.append(t_info["sigma_tree_m"])
            landmark_upins.append(t_info["u_pin_m"])
            landmark_labels.append(t_info["label"])

        if is_c3:
            cluster = "C3"
        elif any(name.startswith("D9_") for name in physical_ids):
            cluster = "D9"
        else:
            cluster = "D6"

        # Tính lại ENU gốc tại mốc đầu tiên (giống quy ước dau_vao.json) và target_xy của camera 2023.
        lat0, lon0, alt0 = ref["landmarks"][0]["gps"]
        for m in ref["landmarks"]:
            m["enu_m"] = enu(m["gps"][0], m["gps"][1], lat0, lon0, m["gps"][2], alt0).tolist()
        cam_lat, cam_lon = cam_coords[cluster]
        target_xy = enu(cam_lat, cam_lon, lat0, lon0)[:2]
        ref["gt_xy"] = target_xy.tolist()

        it["cluster"] = cluster
        it["target_xy"] = target_xy.tolist()
        it["physical_ids"] = physical_ids
        it["match_dists_m"] = match_dists_m
        it["landmark_sigmas_m"] = landmark_sigmas
        it["landmark_upins_m"] = landmark_upins
        it["landmark_labels"] = landmark_labels
        items.append(it)
    return items


def init_worker():
    """Nạp phần cài đặt W1 riêng trong mỗi process (cần cho spawn trên Windows)."""
    pp.nap_bo_giai(PKG / "V7_Pro" / "app" / "google_colab_v3.py")


def verify_nominal_2023(items: list[dict], trees: dict, cam_sigmas: dict) -> bool:
    """Kiểm thu sai số ngang danh định 15 ảnh trước khi chạy Monte Carlo.

    So sánh với bang3_toa_do_2023.txt:
      - PnP-H0:      TB 4,69 / TV 3,46 m
      - W1 p24_late: TB 5,26 / TV 3,07 m
      - W1 day_du:   TB 5,23 / TV 4,31 m (W1 FP32)
    Trả về True nếu mọi chỉ số lệch <= 0,05 m; ngược lại in cảnh báo và trả về False.
    """
    print("=" * 78, flush=True)
    print("KIỂM THU DANH ĐỊNH TỌA ĐỘ 2023 (TRƯỚC KHI CHẠY MONTE CARLO)", flush=True)
    print("=" * 78, flush=True)

    # 1. Đối chiếu u_pin đọc từ JSON với giá trị kỳ vọng.
    print("Đối chiếu độ lặp ghim u_pin (m) [MEASURED]:", flush=True)
    for name in sorted(trees.keys()):
        t_info = trees[name]
        exp = EXPECTED_UPIN_REF.get(name)
        extra = f", σ_tree={t_info['sigma_tree_m']:.4f} m (+0,8 m năm)" if t_info["year_adjusted"] else ""
        diff_note = f" (đối chiếu {exp:.2f})" if exp is not None else ""
        print(f"  {name:5s}: u_pin={t_info['u_pin_m']:.4f} m{diff_note}{extra}", flush=True)

    print("Độ lặp tọa độ camera tham chiếu u_cam_ref [MEASURED] (tách riêng khỏi u_c):", flush=True)
    for cl in CLUSTERS:
        se, sn = cam_sigmas[cl]
        print(f"  {cl:2s}: σE={se:.4f} m, σN={sn:.4f} m -> u_cam_ref={math.hypot(se, sn):.4f} m", flush=True)

    # 2. Chạy giải danh định 15 ảnh.
    errs = {"PnP-H0": [], "W1_p24_late": [], "W1_day_du": []}
    by_cluster = {m: {c: [] for c in CLUSTERS} for m in errs}
    print("\nSai số ngang danh định từng ảnh (m):", flush=True)
    for it in items:
        d = pp.bo_gt(it["ref"])
        target = np.asarray(it["target_xy"], dtype=float)
        r_pnp = pp.pnp_h(d, roll_tu_do=False)
        r_24 = pp.w1(d, it["nguon"]["p24_late"]["z"])
        r_32 = pp.w1(d, it["nguon"]["day_du"]["z"])
        e_pnp = float(np.linalg.norm(np.asarray(r_pnp["xy"], float) - target))
        e_24 = float(np.linalg.norm(np.asarray(r_24["xy"], float) - target))
        e_32 = float(np.linalg.norm(np.asarray(r_32["xy"], float) - target))
        errs["PnP-H0"].append(e_pnp)
        errs["W1_p24_late"].append(e_24)
        errs["W1_day_du"].append(e_32)
        by_cluster["PnP-H0"][it["cluster"]].append(e_pnp)
        by_cluster["W1_p24_late"][it["cluster"]].append(e_24)
        by_cluster["W1_day_du"][it["cluster"]].append(e_32)
        note_dist = " [LƯU Ý: khoảng cách ánh xạ >3 m do hiệu chỉnh 2021->2023]" if max(it["match_dists_m"]) > 3.0 else ""
        print(
            f"  {it['stem']:18s} {it['cluster']:2s} {','.join(it['physical_ids']):16s} "
            f"PnP-H0={e_pnp:5.2f}  W1_FP32={e_32:5.2f}  W1_24={e_24:5.2f}{note_dist}",
            flush=True,
        )

    print("\nTổng hợp kiểm thu 15 ảnh so với bang3_toa_do_2023.txt (ngưỡng lệch <= 0,05 m):", flush=True)
    ok = True
    for key, label in (
        ("PnP-H0", "PnP-H0"),
        ("W1_p24_late", "W1 24 muộn"),
        ("W1_day_du", "W1 FP32 (day_du)"),
    ):
        mean_v = statistics.mean(errs[key])
        med_v = statistics.median(errs[key])
        ref_mean = ACCEPTANCE_TARGETS_2023[key]["mean"]
        ref_med = ACCEPTANCE_TARGETS_2023[key]["median"]
        d_mean = abs(mean_v - ref_mean)
        d_med = abs(med_v - ref_med)
        status = "ĐẠT" if (d_mean <= ACCEPTANCE_TOL_M and d_med <= ACCEPTANCE_TOL_M) else "KHÔNG ĐẠT"
        if status != "ĐẠT":
            ok = False
        cl_str = " | ".join(
            f"{c} n={len(by_cluster[key][c])} TB {statistics.mean(by_cluster[key][c]):.2f} TV {statistics.median(by_cluster[key][c]):.2f}"
            for c in CLUSTERS
        )
        print(
            f"  {label:18s}: TB={mean_v:.4f} (chuẩn {ref_mean:.2f}, |Δ|={d_mean:.4f}) | "
            f"TV={med_v:.4f} (chuẩn {ref_med:.2f}, |Δ|={d_med:.4f}) -> {status}",
            flush=True,
        )
        print(f"    Theo cụm: {cl_str}", flush=True)

    if not ok:
        print(
            "\nCẢNH BÁO KIỂM THU: Sai số ngang danh định 15 ảnh lệch quá 0,05 m so với bang3_toa_do_2023.txt! "
            "Dừng chương trình trước khi chạy Monte Carlo.",
            flush=True,
        )
    else:
        print("\nKiểm thu danh định 2023 ĐẠT ngưỡng 0,05 m trên cả 3 cấu hình.", flush=True)
    print("=" * 78, flush=True)
    return ok


def perturb_input(
    ref: dict,
    z: list[float],
    comp_sigma,
    source: str,
    rng: np.random.Generator,
    sigma_tree_vec,
    sigma_h: float = 0.15,
    landmark_sigma_mode: str = "per_axis",
):
    """Tạo một mẫu nhiễu đầu vào cho từng nguồn OAT hoặc đồng thời (ALL)."""
    d = copy.deepcopy(pp.bo_gt(ref))
    sampled_h = float(ref["H"] + rng.normal(0.0, sigma_h)) if source in ("u_H", "ALL") else float(ref["H"])
    d["H"] = sampled_h

    if source in ("u_tilt", "ALL"):
        # Bản v2: chỉ lấy mẫu ROLL (1 bậc tự do, σ = 2° [ASSUMED]) qua phép xoay 2D quanh tâm ảnh.
        roll_deg = float(rng.normal(0.0, TILT_SIGMA_DEG))
        d = xoay_roll(ref, roll_deg)
        d["H"] = sampled_h

    if source in ("u_pixel", "ALL"):
        uv = np.asarray([m["pixel_uv"] for m in d["landmarks"]], dtype=float)
        uv += rng.normal(0.0, PIXEL_SIGMA_PX, uv.shape)
        for m, q in zip(d["landmarks"], uv):
            m["pixel_uv"] = q.tolist()

    if source in ("u_focal", "ALL"):
        d["focal_px"] = max(1e-3, float(d["focal_px"] + rng.normal(0.0, FOCAL_SIGMA_PX)))

    if source in ("u_landmark", "ALL"):
        sig_arr = np.asarray(sigma_tree_vec, dtype=float)
        if sig_arr.ndim == 0:
            sig_arr = np.full(len(d["landmarks"]), float(sig_arr), dtype=float)
        if landmark_sigma_mode == "2d_rms":
            # Bảo toàn độ lệch chuẩn RMS ngang 2D: sqrt(var(E) + var(N)) = sigma_tree_i.
            sig_axis = sig_arr / math.sqrt(2.0)
        else:
            # Quy ước giống bản v1: áp trực tiếp sigma_tree_i cho mỗi trục E và N độc lập.
            sig_axis = sig_arr
        delta = rng.normal(0.0, sig_axis[:, None], (len(d["landmarks"]), 2))
        for m, q in zip(d["landmarks"], delta):
            m["enu_m"] = (np.asarray(m["enu_m"], dtype=float) + np.array([q[0], q[1], 0.0])).tolist()

    zz = np.asarray(z, dtype=float).copy()
    if source in ("u_comp", "ALL") and comp_sigma is not None:
        sig = np.asarray(comp_sigma, dtype=float)
        # Nhân tử lognormal giữ E[multiplier] = 1 cho từng mốc.
        zz *= np.exp(rng.normal(0.0, sig, len(zz)) - 0.5 * sig * sig)
    return d, zz


def solve(
    method: str,
    ref: dict,
    z: list[float],
    comp_sigma,
    source: str = "nominal",
    rng=None,
    sigma_tree_vec=None,
    sigma_h: float = 0.15,
    warm_start=None,
    landmark_sigma_mode: str = "per_axis",
) -> np.ndarray:
    if source == "nominal":
        d, zz = pp.bo_gt(ref), list(map(float, z))
    else:
        d, zz = perturb_input(
            ref,
            z,
            comp_sigma,
            source,
            rng,
            sigma_tree_vec,
            sigma_h=sigma_h,
            landmark_sigma_mode=landmark_sigma_mode,
        )
    if method == "W1_p24_late":
        ans = pp.w1(d, zz)
    else:
        if warm_start is None:
            ans = pp.pnp_h(d, roll_tu_do=False)
        else:
            original = pp.diem_xuat_phat
            pp.diem_xuat_phat = lambda X, H: [list(warm_start)]
            try:
                ans = pp.pnp_h(d, roll_tu_do=False)
            finally:
                pp.diem_xuat_phat = original
    if ans.get("xy") is None or not np.all(np.isfinite(ans["xy"])):
        raise RuntimeError("Bộ giải không trả về tọa độ xy hợp lệ.")
    return np.asarray(ans["xy"], dtype=float)


def empirical_comp_sigma(item: dict) -> np.ndarray:
    z32 = np.asarray(item["nguon"]["day_du"]["z"], dtype=float)
    z24 = np.asarray(item["nguon"]["p24_late"]["z"], dtype=float)
    s32, s24 = z32 / z32.sum(), z24 / z24.sum()
    return np.abs(s24 / s32 - 1.0)


def summarize_delta(samples: list[np.ndarray], nominal: np.ndarray) -> tuple[float, np.ndarray]:
    q = np.asarray(samples, dtype=float)
    mean = q.mean(axis=0)
    return (
        float(np.sqrt(np.var(q[:, 0], ddof=0) + np.var(q[:, 1], ddof=0))),
        mean - np.asarray(nominal, dtype=float),
    )


def run_image_job(job: tuple) -> dict:
    item, method, hcase, M, seed, cam_sigmas, warm_ok, landmark_sigma_mode = job
    job_started = time.perf_counter()
    ref = item["ref"]
    z = item["nguon"]["p24_late"]["z"]
    compsig = empirical_comp_sigma(item) if method == "W1_p24_late" else None
    cluster = item["cluster"]
    target = np.asarray(item["target_xy"], dtype=float)
    sigma_tree_vec = list(item["landmark_sigmas_m"])
    sigma_tree_sens_umap = [math.hypot(s, U_MAP_SENS_M) for s in sigma_tree_vec]
    rng = np.random.default_rng(seed)
    sigma_h, h_label = SIGMA_H_CASES[hcase]

    warm_start = None
    if method == "PnP-H0":
        nominal_answer = pp.pnp_h(pp.bo_gt(ref), roll_tu_do=False)
        nominal = np.asarray(nominal_answer["xy"], dtype=float)
        warm_start = (
            float(nominal[0]),
            float(nominal[1]),
            math.radians(float(nominal_answer["yaw_deg"])),
            math.radians(float(nominal_answer["pitch_deg"])),
        )
    else:
        nominal = solve(method, ref, z, compsig)
    nominal_error = float(np.linalg.norm(nominal - target))

    oat = {}
    active_sources = SOURCES if method == "W1_p24_late" else tuple(s for s in SOURCES if s != "u_comp")
    for src in active_sources:
        vals = []
        for _ in range(M):
            vals.append(
                solve(
                    method,
                    ref,
                    z,
                    compsig,
                    src,
                    np.random.default_rng(rng.integers(0, 2**63 - 1)),
                    sigma_tree_vec=sigma_tree_vec,
                    sigma_h=sigma_h if src == "u_H" else 0.0,
                    warm_start=warm_start if warm_ok else None,
                    landmark_sigma_mode=landmark_sigma_mode,
                )
            )
        oat[src] = summarize_delta(vals, nominal)

    joint = []
    for _ in range(M):
        joint.append(
            solve(
                method,
                ref,
                z,
                compsig,
                "ALL",
                np.random.default_rng(rng.integers(0, 2**63 - 1)),
                sigma_tree_vec=sigma_tree_vec,
                sigma_h=sigma_h,
                warm_start=warm_start if warm_ok else None,
                landmark_sigma_mode=landmark_sigma_mode,
            )
        )
    uc, bias_joint = summarize_delta(joint, nominal)

    varsum = sum(v[0] * v[0] for v in oat.values())
    shares = {
        "share_" + k: (100.0 * v[0] * v[0] / varsum if varsum else 0.0)
        for k, v in oat.items()
    }

    # Cột độ nhạy duy nhất cho u_map = 1,5 m [ASSUMED]: chỉ lặp lại OAT u_landmark.
    srng = np.random.default_rng(seed + 9001)
    sens_vals = [
        solve(
            method,
            ref,
            z,
            compsig,
            "u_landmark",
            np.random.default_rng(srng.integers(0, 2**63 - 1)),
            sigma_tree_vec=sigma_tree_sens_umap,
            warm_start=warm_start if warm_ok else None,
            landmark_sigma_mode=landmark_sigma_mode,
        )
        for _ in range(M)
    ]
    u_lm_umap, bias_lm_umap = summarize_delta(sens_vals, nominal)

    se, sn = cam_sigmas[cluster]
    u_cam = math.hypot(se, sn)

    has_year_adj = any(pid in ("D6_6", "D6_7") for pid in item["physical_ids"])
    lm_label = (
        "[MIXED: MEASURED u_pin từng cây + ASSUMED 0.8 m hiệu chỉnh năm cho D6_6/D6_7]"
        if has_year_adj
        else "[MEASURED u_pin từng cây]"
    )

    out = {
        "stem": item["stem"],
        "cluster": cluster,
        "physical_ids": ",".join(item["physical_ids"]),
        "method": method,
        "H_case": hcase,
        "sigma_H_m": sigma_h,
        "H_label": h_label,
        "tilt_mode": "ROLL_ONLY_2D",
        "tilt_sigma_deg": TILT_SIGMA_DEG,
        "tilt_label": "[ASSUMED]",
        "pixel_sigma_px": PIXEL_SIGMA_PX,
        "pixel_label": "[ASSUMED]",
        "focal_sigma_px": FOCAL_SIGMA_PX,
        "focal_label": "[ASSUMED]",
        "landmark_sigma_mode": landmark_sigma_mode,
        "sigma_tree_per_marker_m": json.dumps([round(x, 4) for x in sigma_tree_vec]),
        "u_pin_per_marker_m": json.dumps([round(x, 4) for x in item["landmark_upins_m"]]),
        "sigma_tree_label": lm_label,
        "u_map_default_m": 0.0,
        "u_map_sens_m": U_MAP_SENS_M,
        "u_map_sens_label": "[ASSUMED; chỉ cột độ nhạy]",
        "nominal_E_m": nominal[0],
        "nominal_N_m": nominal[1],
        "target_E_m": float(target[0]),
        "target_N_m": float(target[1]),
        "error_nominal_m": nominal_error,
        "u_c_m": uc,
        "bias_joint_E_m": float(bias_joint[0]),
        "bias_joint_N_m": float(bias_joint[1]),
        "U_k2_m": 2.0 * uc,
        "u_cam_ref_E_m": se,
        "u_cam_ref_N_m": sn,
        "u_cam_ref_m": u_cam,
        "u_cam_ref_label": "[MEASURED độ lặp camera tham chiếu]",
        "u_total_eval_m": math.sqrt(uc * uc + u_cam * u_cam),
        "u_comp_marker_sigma_relative": (
            json.dumps(compsig.tolist(), ensure_ascii=False)
            if compsig is not None
            else "NA (PnP-H0 không dùng z)"
        ),
        "u_comp_label": "[MEASURED]" if compsig is not None else "NA",
        "pnp_warm_start_validated": bool(warm_ok) if method == "PnP-H0" else "NA",
    }
    out.update({"u_" + k[2:] + "_m": v[0] for k, v in oat.items()})
    out.update({"bias_" + k[2:] + "_E_m": float(v[1][0]) for k, v in oat.items()})
    out.update({"bias_" + k[2:] + "_N_m": float(v[1][1]) for k, v in oat.items()})
    if "u_comp" not in oat:
        out["u_comp_m"] = "NA (PnP-H0 không dùng z)"
    out.update(shares)
    out["u_landmark_umap_1.5m_m"] = u_lm_umap
    out["bias_landmark_umap_1.5m_E_m"] = float(bias_lm_umap[0])
    out["bias_landmark_umap_1.5m_N_m"] = float(bias_lm_umap[1])
    out["_elapsed_s"] = time.perf_counter() - job_started
    return out


def validate_pnp_warm(arg: tuple) -> dict:
    """So sánh warm-start PnP-H0 với lưới 120 điểm khởi tạo trên một mẫu biên."""
    item, landmark_sigma_mode = arg
    ref, z = item["ref"], item["nguon"]["p24_late"]["z"]
    t = time.perf_counter()
    base = pp.pnp_h(pp.bo_gt(ref), roll_tu_do=False)
    nominal_s = time.perf_counter() - t
    warm = (
        float(base["xy"][0]),
        float(base["xy"][1]),
        math.radians(float(base["yaw_deg"])),
        math.radians(float(base["pitch_deg"])),
    )
    d, _ = perturb_input(
        ref,
        z,
        None,
        "ALL",
        np.random.default_rng(42000 + sum(map(ord, item["stem"]))),
        sigma_tree_vec=item["landmark_sigmas_m"],
        sigma_h=1.0,
        landmark_sigma_mode=landmark_sigma_mode,
    )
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
    return {
        "stem": item["stem"],
        "cluster": item["cluster"],
        "distance_m": distance,
        "warm_xy": quick.get("xy"),
        "full_xy": full.get("xy"),
        "nominal_full_s": nominal_s,
        "edge_full_s": full_s,
        "edge_warm_s": warm_s,
    }


def run_scan(item: dict, method: str, kind: str, value: float):
    ref, target = item["ref"], np.asarray(item["target_xy"], dtype=float)
    z = item["nguon"]["p24_late"]["z"]
    d = copy.deepcopy(pp.bo_gt(ref))
    if kind == "H":
        d["H"] = float(ref["H"] + value)
    else:
        d = xoay_roll(ref, value)
    ans = pp.w1(d, z) if method == "W1_p24_late" else pp.pnp_h(d, roll_tu_do=False)
    if ans.get("xy") is None:
        return None
    return float(np.linalg.norm(np.asarray(ans["xy"], dtype=float) - target))


def quantile_summary(vals: list[float]) -> tuple[float, float, float]:
    a = np.asarray(vals, dtype=float)
    return float(np.median(a)), float(np.quantile(a, 0.75) - np.quantile(a, 0.25)), float(np.max(a))


def write_csv(path: Path, rows: list[dict]):
    if not rows:
        return
    fieldnames = list(dict.fromkeys(key for row in rows for key in row))
    with path.open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="raise")
        w.writeheader()
        w.writerows(rows)


def md_budget_v2(rows: list[dict], M: int, cam_sigmas: dict, landmark_sigma_mode: str) -> str:
    columns = [
        ("u_H", "u_H_m"),
        ("u_tilt (roll)", "u_tilt_m"),
        ("u_pixel", "u_pixel_m"),
        ("u_focal", "u_focal_m"),
        ("u_landmark", "u_landmark_m"),
        ("u_landmark (+u_map 1,5 m)", "u_landmark_umap_1.5m_m"),
        ("u_comp", "u_comp_m"),
    ]
    labels = {
        "u_H": "[MEASURED] A / [ASSUMED] B",
        "u_tilt (roll)": "[ASSUMED] roll 2°",
        "u_pixel": "[ASSUMED] 8 px",
        "u_focal": "[ASSUMED] 25 px",
        "u_landmark": "[MEASURED u_pin từng cây; D6_6/D6_7 + ASSUMED 0,8 m năm]",
        "u_landmark (+u_map 1,5 m)": "[MIXED: độ nhạy thêm ASSUMED u_map=1,5 m]",
        "u_comp": "[MEASURED] từng mốc",
        "u_c": "[MIXED: MEASURED + ASSUMED]",
        "U (k=2)": "[MIXED: MEASURED + ASSUMED]",
        "u_cam_ref": "[MEASURED] độ lặp camera tham chiếu",
        "u_total_eval": "[MIXED + MEASURED u_cam_ref]",
    }
    lines = [
        "# Ngân sách bất định GUM Supplement 1 — Bản v2 (tọa độ 2023 và độ lặp ghim đo thực tế)",
        "",
        f"Mỗi ước lượng dùng M={M} mẫu. Mỗi `u` là độ không đảm bảo chuẩn theo RMS ngang "
        "`sqrt(var(E) + var(N))`, tính quanh trung bình Monte Carlo. Bias E/N so với nghiệm danh định "
        "được ghi riêng trong `gum_per_image_v2.csv`.",
        f"Chế độ nhiễu landmark: `{landmark_sigma_mode}` (xem ghi chú). "
        "Tỷ phần phương sai OAT = `u_j² / Σu_k²` cho từng ảnh (không tính cột độ nhạy `u_map`).",
        "",
    ]
    for method in METHODS:
        for case in SIGMA_H_CASES:
            sub = [r for r in rows if r["method"] == method and r["H_case"] == case]
            lines += [
                f"## {method}, {case}",
                "",
                "Thống kê trên 15 ảnh: trung vị / IQR / lớn nhất (m).",
                "",
                "| Đại lượng | Nhãn | Trung vị | IQR | Max |",
                "|---|---|---:|---:|---:|",
            ]
            fields = columns + [
                ("u_c", "u_c_m"),
                ("U (k=2)", "U_k2_m"),
                ("u_cam_ref", "u_cam_ref_m"),
                ("u_total_eval", "u_total_eval_m"),
            ]
            for key, field in fields:
                if key == "u_comp" and method != "W1_p24_late":
                    continue
                vals = [float(r[field]) for r in sub]
                med, iqr, mx = quantile_summary(vals)
                lines.append(f"| {key} | {labels[key]} | {med:.4f} | {iqr:.4f} | {mx:.4f} |")

            lines += [
                "",
                "Theo 3 cụm D6, D9, C3 (trung vị / IQR / max, m):",
                "",
                "| Cụm | n | u_H | u_tilt (roll) | u_pixel | u_focal | u_landmark | u_lm (+u_map 1,5m) | u_comp | u_c | U (k=2) | u_cam_ref | u_total_eval |",
                "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
            ]
            for c in CLUSTERS:
                rr = [r for r in sub if r["cluster"] == c]

                def fmt(field_name):
                    if not rr:
                        return "—"
                    a = [float(x[field_name]) for x in rr]
                    return f"{np.median(a):.3f} / {np.quantile(a, 0.75) - np.quantile(a, 0.25):.3f} / {max(a):.3f}"

                comp = fmt("u_comp_m") if method == "W1_p24_late" else "—"
                row_vals = [
                    fmt("u_H_m"),
                    fmt("u_tilt_m"),
                    fmt("u_pixel_m"),
                    fmt("u_focal_m"),
                    fmt("u_landmark_m"),
                    fmt("u_landmark_umap_1.5m_m"),
                    comp,
                    fmt("u_c_m"),
                    fmt("U_k2_m"),
                    fmt("u_cam_ref_m"),
                    fmt("u_total_eval_m"),
                ]
                lines.append(f"| {c} | {len(rr)} | " + " | ".join(row_vals) + " |")

            lines += [
                "",
                "Đóng góp phương sai OAT theo ảnh (trung vị / IQR / max, %):",
                "",
                "| Cụm | u_H | u_tilt (roll) | u_pixel | u_focal | u_landmark | u_comp |",
                "|---|---:|---:|---:|---:|---:|---:|",
            ]
            for c in CLUSTERS:
                rr = [r for r in sub if r["cluster"] == c]

                def fmt_share(field_name):
                    if not rr:
                        return "—"
                    vals = [
                        float(x[field_name])
                        for x in rr
                        if field_name in x and not str(x[field_name]).startswith("NA")
                    ]
                    if not vals:
                        return "—"
                    return f"{np.median(vals):.1f} / {np.quantile(vals, 0.75) - np.quantile(vals, 0.25):.1f} / {max(vals):.1f}"

                comp_share = fmt_share("share_u_comp") if method == "W1_p24_late" else "—"
                fields_share = [fmt_share("share_" + src) for src in SOURCES if src != "u_comp"] + [comp_share]
                lines.append(f"| {c} | " + " | ".join(fields_share) + " |")
            lines.append("")

    d6_se, d6_sn = cam_sigmas["D6"]
    d9_se, d9_sn = cam_sigmas["D9"]
    c3_se, c3_sn = cam_sigmas["C3"]
    lines += [
        "## Ghi chú tham số và giới hạn",
        "",
        "- `u_H`: Case A σ = 0,15 m [MEASURED]; Case B σ = 1,0 m [ASSUMED].",
        "- `u_tilt`: chỉ lấy mẫu ROLL với σ = 2,0° [ASSUMED] bằng phép xoay 2D quanh tâm ảnh (không cộng pitch giả lập như bản v1).",
        "- `u_pixel`: σ = 8,0 px [ASSUMED] độc lập từng mốc và từng trục; `u_focal`: σ = 25,0 px [ASSUMED].",
        "- `u_landmark`: dùng độ lặp ghim `u_pin` [MEASURED] theo từng cây vật lý (không gộp sai số tuyệt đối bản đồ vào mặc định); riêng D6 cây 6 và 7 tổ hợp căn bậc hai tổng bình phương với 0,8 m [ASSUMED] do hiệu chỉnh năm 2021→2023. `u_map = 1,5 m` [ASSUMED] chỉ xuất ở cột độ nhạy riêng.",
        "- `u_comp`: [MEASURED] theo từng mốc từ tỷ lệ `z/sum(z)` giữa `p24_late` và `day_du` (lognormal độc lập giữ kỳ vọng bằng 1; chỉ áp dụng cho W1).",
        f"- `u_cam_ref` [MEASURED] (độ lặp tọa độ camera tham chiếu, tách riêng khỏi `u_c`): "
        f"D6 σE={d6_se:.2f}, σN={d6_sn:.2f} m; D9 σE={d9_se:.2f}, σN={d9_sn:.2f} m; C3 σE={c3_se:.2f}, σN={c3_sn:.2f} m. "
        "`u_total_eval = sqrt(u_c² + u_cam_ref²)`.",
        "- Giới hạn: chưa mô hình hóa nhiễu nội tại của Depth Pro, sai số tuyệt đối của ảnh vệ tinh so với trắc địa thực địa (chỉ đo độ lặp ghim), và độ nghiêng công trình trên ảnh vệ tinh.",
        "",
    ]
    return "\n".join(lines)


def write_comparison_v1_v2(rows_v2: list[dict], v1_csv_path: Path, out_path: Path):
    """Tạo so_sanh_v1_v2.md: so u_c, % phương sai u_landmark (v1 vs v2) và so u_c với sai số quan sát."""
    lines = [
        "# So sánh ngân sách bất định v1 và v2 & đối chiếu sai số quan sát",
        "",
    ]
    v1_rows = []
    if v1_csv_path.exists():
        with v1_csv_path.open("r", newline="", encoding="utf-8-sig") as f:
            v1_rows = [
                r
                for r in csv.DictReader(f)
                if r.get("stem") and r.get("method") and r.get("H_case") and r.get("u_c_m")
            ]

    if not v1_rows:
        lines += [
            f"Lưu ý: không tìm thấy tệp `{v1_csv_path.name}` của bản v1 cùng thư mục, "
            "nên bảng đối chiếu trực tiếp trước/sau (v1 vs v2) được bỏ trống.",
            "",
        ]
    else:
        v1_map = {(r["stem"], r["method"], r["H_case"]): r for r in v1_rows}
        lines += [
            "## 1. So sánh v1 (σ_tree giả định 1,70 m) và v2 (u_pin đo thực tế từng cây)",
            "",
            "Thống kê trên 15 ảnh (trung vị / IQR / max):",
            "",
            "| Phương pháp | Case H | u_c v1 (m) | u_c v2 (m) | Δ trung vị u_c (m) | % Var u_landmark v1 | % Var u_landmark v2 | Δ trung vị % Var |",
            "|---|---|---:|---:|---:|---:|---:|---:|",
        ]
        for method in METHODS:
            for case in SIGMA_H_CASES:
                sub2 = [r for r in rows_v2 if r["method"] == method and r["H_case"] == case]
                pairs = [
                    (v1_map[(r["stem"], method, case)], r)
                    for r in sub2
                    if (r["stem"], method, case) in v1_map
                ]
                if not pairs:
                    continue
                uc1 = [float(a["u_c_m"]) for a, _ in pairs]
                uc2 = [float(b["u_c_m"]) for _, b in pairs]
                sh1 = [float(a["share_u_landmark"]) for a, _ in pairs]
                sh2 = [float(b["share_u_landmark"]) for _, b in pairs]
                m1, i1, x1 = quantile_summary(uc1)
                m2, i2, x2 = quantile_summary(uc2)
                sm1, si1, sx1 = quantile_summary(sh1)
                sm2, si2, sx2 = quantile_summary(sh2)
                lines.append(
                    f"| {method} | {case} | {m1:.3f} / {i1:.3f} / {x1:.3f} | "
                    f"{m2:.3f} / {i2:.3f} / {x2:.3f} | {m2 - m1:+.3f} | "
                    f"{sm1:.1f} / {si1:.1f} / {sx1:.1f} | "
                    f"{sm2:.1f} / {si2:.1f} / {sx2:.1f} | {sm2 - sm1:+.1f} |"
                )

        lines += [
            "",
            "Theo 3 cụm D6, D9, C3 (trung vị u_c và trung vị % phương sai OAT u_landmark):",
            "",
            "| Phương pháp | Case H | Cụm | n | u_c v1 (m) | u_c v2 (m) | % Var u_lm v1 | % Var u_lm v2 |",
            "|---|---|---|---:|---:|---:|---:|---:|",
        ]
        for method in METHODS:
            for case in SIGMA_H_CASES:
                for cl in CLUSTERS:
                    sub2 = [
                        r
                        for r in rows_v2
                        if r["method"] == method and r["H_case"] == case and r["cluster"] == cl
                    ]
                    pairs = [
                        (v1_map[(r["stem"], method, case)], r)
                        for r in sub2
                        if (r["stem"], method, case) in v1_map
                    ]
                    if not pairs:
                        continue
                    m1 = float(np.median([float(a["u_c_m"]) for a, _ in pairs]))
                    m2 = float(np.median([float(b["u_c_m"]) for _, b in pairs]))
                    s1 = float(np.median([float(a["share_u_landmark"]) for a, _ in pairs]))
                    s2 = float(np.median([float(b["share_u_landmark"]) for _, b in pairs]))
                    lines.append(
                        f"| {method} | {case} | {cl} | {len(pairs)} | {m1:.3f} | {m2:.3f} | {s1:.1f}% | {s2:.1f}% |"
                    )
        lines.append("")

    # Phần 2: So sánh u_c và u_total_eval với sai số quan sát (bản v2, tọa độ 2023).
    lines += [
        "## 2. Đối chiếu u_c và u_total_eval (v2) với sai số ngang quan sát (tọa độ 2023)",
        "",
        "| Phương pháp | Case H | Trung vị e_obs (m) | Trung vị u_c (m) | Trung vị u_total_eval (m) | Trung vị e_obs/u_c | Trung vị e_obs/u_total_eval | Số ảnh e_obs ≤ 2·u_c | Số ảnh e_obs ≤ 2·u_total_eval |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for method in METHODS:
        for case in SIGMA_H_CASES:
            sub = [r for r in rows_v2 if r["method"] == method and r["H_case"] == case]
            if not sub:
                continue
            e_obs = np.array([float(r["error_nominal_m"]) for r in sub], dtype=float)
            uc = np.array([float(r["u_c_m"]) for r in sub], dtype=float)
            ut = np.array([float(r["u_total_eval_m"]) for r in sub], dtype=float)
            r_uc = e_obs / np.maximum(uc, 1e-12)
            r_ut = e_obs / np.maximum(ut, 1e-12)
            n_in_uc = int(np.sum(e_obs <= 2.0 * uc))
            n_in_ut = int(np.sum(e_obs <= 2.0 * ut))
            lines.append(
                f"| {method} | {case} | {np.median(e_obs):.3f} | {np.median(uc):.3f} | "
                f"{np.median(ut):.3f} | {np.median(r_uc):.2f} | {np.median(r_ut):.2f} | "
                f"{n_in_uc}/{len(sub)} | {n_in_ut}/{len(sub)} |"
            )

    lines += [
        "",
        "Chi tiết từng ảnh (Case A_MEASURED_0.15m):",
        "",
        "| Ảnh | Cụm | Phương pháp | e_obs (m) | u_c (m) | U (k=2) (m) | u_cam_ref (m) | u_total_eval (m) | e_obs / u_total_eval |",
        "|---|---|---|---:|---:|---:|---:|---:|---:|",
    ]
    for r in sorted(
        [x for x in rows_v2 if x["H_case"] == "A_MEASURED_0.15m"],
        key=lambda x: (x["cluster"], x["stem"], x["method"]),
    ):
        e = float(r["error_nominal_m"])
        uc = float(r["u_c_m"])
        ut = float(r["u_total_eval_m"])
        lines.append(
            f"| {r['stem']} | {r['cluster']} | {r['method']} | {e:.3f} | {uc:.3f} | "
            f"{2.0 * uc:.3f} | {float(r['u_cam_ref_m']):.3f} | {ut:.3f} | {e / max(ut, 1e-12):.2f} |"
        )
    lines.append("")
    out_path.write_text("\n".join(lines), encoding="utf-8")


def write_scans_v2(items: list[dict], path: Path):
    """Quét tất định độ cao H và góc ROLL (chỉ ROLL) trên tọa độ 2023."""
    lines = [
        "# Quét độ cao H và góc nghiêng ROLL — Bản v2 (tọa độ 2023)",
        "",
        "Sai số ngang so với camera tham chiếu 2023; mỗi ô là trung bình / trung vị (m) trên 15 ảnh. Hai bộ giải được báo riêng.",
        "",
    ]
    for method in METHODS:
        lines += [
            f"## {method}",
            "",
            "### (a) Lệch độ cao H",
            "",
            "| ΔH (m) | Trung bình (m) | Trung vị (m) |",
            "|---:|---:|---:|",
        ]
        for delta in (0.0, 0.25, -0.25, 0.5, -0.5, 1.0, -1.0, 2.0, -2.0):
            vals = [run_scan(it, method, "H", delta) for it in items]
            vals = [v for v in vals if v is not None]
            lines.append(f"| {delta:+.2f} | {statistics.mean(vals):.4f} | {statistics.median(vals):.4f} |")

        lines += [
            "",
            "### (b) Nghiêng ROLL (xoay 2D quanh tâm ảnh)",
            "",
            "| Trục | Góc (°) | Trung bình (m) | Trung vị (m) |",
            "|---|---:|---:|---:|",
        ]
        for deg in (0, 1, 2, 5):
            vals = [run_scan(it, method, "roll", float(deg)) for it in items]
            vals = [v for v in vals if v is not None]
            lines.append(f"| roll | {deg} | {statistics.mean(vals):.4f} | {statistics.median(vals):.4f} |")
        lines.append("")

    lines += [
        "Ghi chú: bản v2 chỉ quét ROLL bằng phép quay 2D quanh tâm ảnh (không quét pitch giả lập trùng phép quay 2D như bản v1). "
        "W1 giữ giới hạn roll mềm ±0,35 rad; PnP-H0 khóa roll = 0.",
        "",
    ]
    path.write_text("\n".join(lines), encoding="utf-8")


def write_readme_v2(path: Path, M: int, workers: int, seed: int, elapsed_s: float, landmark_sigma_mode: str):
    """Tạo README_v2.md ngắn bằng tiếng Việt sau khi hoàn tất chạy."""
    lines = [
        "# GUM Monte Carlo v2 — Hướng dẫn ngắn",
        "",
        "Script `run_gum_monte_carlo_v2.py` tái lập ngân sách bất định GUM Supplement 1 cho 15 ảnh bộ S3 "
        "(W1 `p24_late` và PnP-H0) dùng tọa độ ghim lặp năm 2023 và độ lặp ghim `u_pin` đo thực tế theo từng cây vật lý.",
        "",
        "## Lệnh chạy",
        "",
        "```powershell",
        f"py -3.9 -B run_gum_monte_carlo_v2.py --M {M} --workers {workers} --seed {seed}",
        "```",
        "",
        "Kiểm thu danh định 2023 trước khi chạy Monte Carlo:",
        "",
        "```powershell",
        "py -3.9 -B run_gum_monte_carlo_v2.py --check-only",
        "```",
        "",
        f"Lần chạy gần nhất: M={M}, workers={workers}, seed={seed}, chế độ landmark=`{landmark_sigma_mode}`, "
        f"thời gian phần Monte Carlo song song {elapsed_s / 3600:.2f} giờ ({elapsed_s / 60:.1f} phút).",
        "",
        "## Điểm khác biệt chính so với bản v1",
        "",
        "- Tọa độ danh định mốc và camera cập nhật theo ảnh vệ tinh 2023 (`ghim_lap_D6.json`, `ghim_lap_D9.json`, `ghim_lap_C3_2023.json`), "
        "gồm hiệu chỉnh vector +0,19 m Đông, +1,88 m Bắc cho D6 cây 6 và 7.",
        "- Kiểm thu danh định 15 ảnh tự động đối chiếu `bang3_toa_do_2023.txt` (ngưỡng lệch ≤ 0,05 m) trước khi chạy Monte Carlo.",
        "- `u_landmark` dùng độ lặp ghim `u_pin` [MEASURED] riêng từng cây (D6 cây 6, 7 tổ hợp thêm 0,8 m [ASSUMED] do hiệu chỉnh năm); "
        "`u_map = 1,5 m` [ASSUMED] chỉ xuất ở cột độ nhạy riêng, không đưa vào mặc định.",
        "- `u_tilt` chỉ lấy mẫu ROLL (σ = 2,0° [ASSUMED]), loại bỏ thành phần pitch trùng phép quay 2D ở bản v1.",
        "- `u_cam_ref` [MEASURED] đủ cả 3 cụm D6, D9, C3 (tách riêng khỏi `u_c`; `u_total_eval = sqrt(u_c² + u_cam_ref²)`).",
        "",
        "## Tệp đầu ra",
        "",
        "- `gum_per_image_v2.csv`: kết quả từng ảnh/phương pháp/case H, độ nhạy `u_map = 1,5 m`, bias E/N và tỷ phần phương sai OAT.",
        "- `gum_budget_table_v2.md`: bảng tổng hợp trung vị, IQR, max trên 15 ảnh và theo 3 cụm D6, D9, C3.",
        "- `so_sanh_v1_v2.md`: đối chiếu `u_c` và `% phương sai u_landmark` giữa v1 và v2; so `u_c` và `u_total_eval` với sai số quan sát.",
        "- `gum_quet_H_nghieng_v2.md`: quét tất định lệch H và góc ROLL.",
        "- `gum_pnp_warm_validation_v2.csv`: đối chiếu warm-start PnP-H0 với lưới 120 điểm khởi tạo.",
        "",
        "## Giới hạn",
        "",
        "Các số liệu ghim lặp phản ánh độ lặp khi chấm điểm trên ảnh vệ tinh, không phải sai số tuyệt đối so với tọa độ trắc địa mặt đất. "
        "Chưa mô hình hóa nhiễu nội tại của Depth Pro và độ nghiêng công trình trên ảnh vệ tinh.",
        "",
    ]
    path.write_text("\n".join(lines), encoding="utf-8")


def measure_pilot(items, target_M, workers, seed, cam_sigmas, landmark_sigma_mode, pilot_M=None):
    """Chạy batch pilot đại diện để kiểm tra warm-start PnP và ngoại suy thời gian chạy."""
    pilot_M = max(1, min(target_M, 2)) if pilot_M is None else max(1, min(pilot_M, 2))
    validation_items = items[:1] if target_M <= 2 else items
    tval = time.perf_counter()
    with mp.Pool(processes=min(workers, len(validation_items)), initializer=init_worker) as pool:
        validation = list(
            pool.map(validate_pnp_warm, [(it, landmark_sigma_mode) for it in validation_items])
        )
    validation_seconds = time.perf_counter() - tval
    warm_ok = all(r["distance_m"] <= 0.05 for r in validation)
    max_diff = max((r["distance_m"] for r in validation), default=0.0)
    print(
        f"Kiểm tra warm-start PnP trên {len(validation)} mẫu biên: max |xy_full−xy_warm|={max_diff:.4f} m; "
        f"{('đạt ngưỡng 0,05 m' if warm_ok else 'không đạt, dùng full-grid cho MC')}; mất {validation_seconds:.1f} s.",
        flush=True,
    )
    jobs = [
        (items[0], method, "A_MEASURED_0.15m", pilot_M, seed + 17 * i, cam_sigmas, warm_ok, landmark_sigma_mode)
        for i, method in enumerate(METHODS)
    ]
    t0 = time.perf_counter()
    with mp.Pool(processes=min(workers, len(jobs)), initializer=init_worker) as pool:
        pilot_rows = list(pool.map(run_image_job, jobs))
    elapsed = time.perf_counter() - t0
    rates = {}
    for row in pilot_rows:
        if row["method"] == "W1_p24_late":
            # 1 nominal + 6 OAT + 1 ALL + 1 sensitivity u_map = 1 + 8 * pilot_M
            rates["W1_p24_late"] = row["_elapsed_s"] / (1 + 8 * pilot_M)
    pnp_warm_rate = float(np.median([r["edge_warm_s"] for r in validation]))
    pnp_full_rate = float(np.median([r["edge_full_s"] for r in validation]))
    n_rows = len(items) * len(SIGMA_H_CASES)
    n_scans = len(items) * 13  # 9 mức H + 4 mức roll
    w1_mc = n_rows * (1 + 8 * target_M) + n_scans + (1 + 2 * target_M)
    # PnP: 5 OAT + 1 ALL + 1 sensitivity u_map = 7 * target_M
    pnp_mc = n_rows * pnp_full_rate + n_rows * 7 * target_M * (pnp_warm_rate if warm_ok else pnp_full_rate)
    pnp_work = pnp_mc + n_scans * pnp_full_rate + len(items) * (2 * pnp_full_rate + pnp_warm_rate)
    cpu_seconds = w1_mc * rates["W1_p24_late"] + pnp_work
    wall = cpu_seconds / workers
    print(
        f"Pilot đo thực tế: M={pilot_M}, thời gian 2 lượt đại diện {elapsed:.2f} s; "
        f"W1≈{rates['W1_p24_late']:.3f} s/lượt; PnP-H0 MC={'warm' if warm_ok else 'full-grid'}≈"
        f"{(pnp_warm_rate if warm_ok else pnp_full_rate):.3f} s/lượt; PnP full-grid≈{pnp_full_rate:.3f} s/lượt.",
        flush=True,
    )
    print(
        f"Ước tính trước chạy đầy đủ (gồm scans, kiểm tra 121101 và warm validation): "
        f"khoảng {cpu_seconds / 3600:.2f} giờ CPU, ~{wall / 3600:.2f} giờ trôi qua với {workers} workers.",
        flush=True,
    )
    return elapsed, pilot_rows, validation, warm_ok


def outlier_comp_check(item: dict, M: int, seed: int) -> list[dict]:
    """So sánh u_comp theo từng mốc [MEASURED] với mức đồng đều dự phòng 4,1% [ASSUMED]."""
    method, ref = "W1_p24_late", item["ref"]
    z = item["nguon"]["p24_late"]["z"]
    nominal = solve(method, ref, z, empirical_comp_sigma(item))
    results = []
    for label, sigmas in (
        ("marker_measured", empirical_comp_sigma(item)),
        ("uniform_4.1pct_ASSUMED", np.full(len(z), COMP_FALLBACK)),
    ):
        rng = np.random.default_rng(seed)
        vals = [solve(method, ref, z, sigmas, "u_comp", rng, sigma_tree_vec=item["landmark_sigmas_m"]) for _ in range(M)]
        u, bias = summarize_delta(vals, nominal)
        results.append(
            {
                "mode": label,
                "u_comp_m": u,
                "bias_E_m": float(bias[0]),
                "bias_N_m": float(bias[1]),
                "marker_sigma_relative": json.dumps(np.asarray(sigmas).tolist()),
            }
        )
    return results


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--M", type=int, default=2000, help="Số mẫu mỗi nguồn và tổng hợp, tối đa 10000")
    worker_cap = min(7, max(1, int((os.cpu_count() or 1) * 0.9)))
    ap.add_argument(
        "--workers",
        type=int,
        default=worker_cap,
        help=f"Số tiến trình (tối đa {worker_cap}, không quá 90%% logical CPUs)",
    )
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--pilot-M", type=int, default=2, help="M nhỏ cho batch pilot đo thời gian trước khi chạy")
    ap.add_argument("--pilot", action="store_true", help="Chỉ kiểm thu danh định và chạy pilot; không ghi đầu ra")
    ap.add_argument("--check-only", action="store_true", help="Chỉ chạy kiểm thu danh định 2023 rồi dừng")
    ap.add_argument(
        "--landmark-sigma-mode",
        choices=("per_axis", "2d_rms"),
        default="per_axis",
        help="Quy ước áp σ_tree lên (E, N): 'per_axis' (giống bản v1, mỗi trục N(0, σ)) "
        "hoặc '2d_rms' (mỗi trục N(0, σ/√2) để RMS 2D bằng đúng u_pin).",
    )
    args = ap.parse_args()

    if not (1 <= args.M <= 10000):
        ap.error("--M phải trong [1, 10000]")
    if not (1 <= args.pilot_M <= 10):
        ap.error("--pilot-M phải trong [1, 10]")
    if not (1 <= args.workers <= worker_cap):
        ap.error(f"--workers phải trong [1, {worker_cap}], giới hạn 90% logical CPUs")

    raw_s3 = json.loads(DATA_PATH.read_text(encoding="utf-8"))["bo"]["S3"]
    trees, cam_coords, cam_sigmas = load_2023_catalog()
    items = prepare_items_2023(raw_s3, trees, cam_coords)

    # Nạp bộ giải trên tiến trình chính để kiểm thu danh định (và dùng cho scan cuối).
    init_worker()
    if not verify_nominal_2023(items, trees, cam_sigmas):
        sys.exit(1)

    if args.check_only:
        print("Chế độ --check-only: đã hoàn tất kiểm thu danh định 2023.", flush=True)
        return

    print(
        f"Đầu vào S3 (tọa độ 2023): {len(items)} ảnh; M={args.M}; workers={args.workers}; "
        f"seed={args.seed}; landmark_sigma_mode={args.landmark_sigma_mode}; "
        f"u_map mặc định=0 m (độ nhạy {U_MAP_SENS_M:.1f} m).",
        flush=True,
    )

    _, _, validations, warm_ok = measure_pilot(
        items,
        args.M,
        args.workers,
        args.seed,
        cam_sigmas,
        args.landmark_sigma_mode,
        pilot_M=args.pilot_M if args.pilot else None,
    )
    if args.pilot:
        print("Pilot-only: đã dừng sau kiểm tra đại diện; không chạy Monte Carlo đầy đủ và không ghi đầu ra.", flush=True)
        return

    csv_path = HERE / "gum_per_image_v2.csv"
    rows = []
    if csv_path.exists():
        with csv_path.open("r", newline="", encoding="utf-8-sig") as f:
            rows = [
                r
                for r in csv.DictReader(f)
                if r.get("stem") and r.get("method") and r.get("H_case") and r.get("u_c_m")
            ]
    done = {(r["stem"], r["method"], r["H_case"]) for r in rows}

    main_jobs = []
    for item in items:
        for method in METHODS:
            for hcase in SIGMA_H_CASES:
                if (item["stem"], method, hcase) in done:
                    continue
                seed = (
                    args.seed
                    + sum(map(ord, item["stem"])) * 1009
                    + METHODS.index(method) * 101
                    + list(SIGMA_H_CASES).index(hcase) * 17
                )
                main_jobs.append(
                    (item, method, hcase, args.M, seed, cam_sigmas, warm_ok, args.landmark_sigma_mode)
                )

    print(f"Tiếp tục từ {len(done)} dòng đã ghi; còn {len(main_jobs)} job Monte Carlo.", flush=True)
    t0 = time.perf_counter()
    if main_jobs:
        with mp.Pool(processes=args.workers, initializer=init_worker) as pool:
            for row in pool.imap_unordered(run_image_job, main_jobs, chunksize=1):
                row.pop("_elapsed_s", None)
                rows.append(row)
                write_csv(csv_path, rows)
    elapsed = time.perf_counter() - t0

    rows.sort(key=lambda r: (r["stem"], r["method"], r["H_case"]))
    write_csv(csv_path, rows)

    budget_lines = md_budget_v2(rows, args.M, cam_sigmas, args.landmark_sigma_mode).splitlines()
    outlier = next(it for it in items if it["stem"] == "IMG20261023121101")
    checks = outlier_comp_check(outlier, args.M, args.seed + 121101)
    budget_lines += [
        "",
        "## Kiểm tra ảnh IMG20261023121101: u_comp theo từng mốc [MEASURED] và đồng đều 4,1% [ASSUMED]",
        "",
        "| Nhiễu | Nhãn | u_comp (m) | Bias E (m) | Bias N (m) | σ tương đối từng mốc |",
        "|---|---|---:|---:|---:|---|",
    ]
    for check in checks:
        label = "[MEASURED]" if check["mode"] == "marker_measured" else "[ASSUMED]"
        budget_lines.append(
            f"| {check['mode']} | {label} | {check['u_comp_m']:.4f} | "
            f"{check['bias_E_m']:.4f} | {check['bias_N_m']:.4f} | `{check['marker_sigma_relative']}` |"
        )
    budget_lines.append("")
    (HERE / "gum_budget_table_v2.md").write_text("\n".join(budget_lines), encoding="utf-8")

    write_comparison_v1_v2(rows, V1_CSV_PATH, HERE / "so_sanh_v1_v2.md")
    write_scans_v2(items, HERE / "gum_quet_H_nghieng_v2.md")
    write_csv(HERE / "gum_pnp_warm_validation_v2.csv", validations)
    write_readme_v2(HERE / "README_v2.md", args.M, args.workers, args.seed, elapsed, args.landmark_sigma_mode)

    print(
        f"Hoàn tất {len(rows)} dòng ảnh; thời gian Monte Carlo {elapsed / 3600:.2f} giờ; "
        "đã ghi gum_per_image_v2.csv, gum_budget_table_v2.md, so_sanh_v1_v2.md, "
        "gum_quet_H_nghieng_v2.md, gum_pnp_warm_validation_v2.csv và README_v2.md.",
        flush=True,
    )


if __name__ == "__main__":
    main()