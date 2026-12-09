"""Hiệu chuẩn OPPO Reno5 từ ảnh bàn cờ 9x6 góc trong.
Chạy ba bộ: lượt 1 (anh/), lượt 2 (ảnh bàn cờ trong ../anh_moi_reno5/anh), gộp cả hai.
"""
import json
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
PATTERN = (9, 6)
cv2.setNumThreads(4)
FOLDERS = {"luot1": HERE / "anh", "luot2": HERE.parent / "anh_moi_reno5" / "anh"}


def detect(f):
    gray = cv2.imdecode(np.fromfile(str(f), np.uint8), cv2.IMREAD_GRAYSCALE | cv2.IMREAD_IGNORE_ORIENTATION)
    # Tìm trên ảnh thu nhỏ 1/3 (ảnh gốc làm hết bộ nhớ), rồi tinh chỉnh trên ảnh gốc
    small = cv2.resize(gray, None, fx=1 / 3, fy=1 / 3, interpolation=cv2.INTER_AREA)
    ok, c = cv2.findChessboardCornersSB(small, PATTERN)
    if not ok:
        return gray.shape[::-1], None
    c = ((c.reshape(-1, 1, 2) + 0.5) * 3 - 0.5).astype(np.float32)
    c = cv2.cornerSubPix(gray, c, (9, 9), (-1, -1),
                         (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_MAX_ITER, 50, 0.001))
    return gray.shape[::-1], c.reshape(-1, 2).astype(np.float32)


sets, size = {}, None
for key, folder in FOLDERS.items():
    cache = HERE / f"goc_{key}.npz"
    if cache.exists():
        z = np.load(cache)
        sets[key], size = list(z["corners"]), tuple(int(v) for v in z["size"])
    else:
        found = []
        for f in sorted(folder.glob("*.jpg")):
            if key == "luot2" and f.name < "IMG202612071834":  # ảnh chụp hồ, không phải bàn cờ
                continue
            size, c = detect(f)
            if c is None:
                print("khong thay ban co:", f.name, flush=True)
            else:
                found.append(c)
        sets[key] = found
        np.savez(cache, corners=np.array(found), size=np.array(size))
    print(key, len(sets[key]), "anh co ban co", flush=True)
sets["gop"] = sets["luot1"] + sets["luot2"]

obj = np.zeros((PATTERN[0] * PATTERN[1], 3), np.float32)
obj[:, :2] = np.mgrid[0:PATTERN[0], 0:PATTERN[1]].T.reshape(-1, 2)
MODELS = {"k1k2": cv2.CALIB_FIX_K3 | cv2.CALIB_ZERO_TANGENT_DIST,
          "k1k2p1p2": cv2.CALIB_FIX_K3,
          "k1k2_tam_giua": cv2.CALIB_FIX_K3 | cv2.CALIB_ZERO_TANGENT_DIST | cv2.CALIB_FIX_PRINCIPAL_POINT}
CRIT = (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_MAX_ITER, 30, 1e-6)


def calibrate(corners, flags):
    K0 = np.array([[3500.0, 0, (size[0] - 1) / 2], [0, 3500.0, (size[1] - 1) / 2], [0, 0, 1]])
    return cv2.calibrateCamera([obj] * len(corners), corners, size, K0, np.zeros(5),
                               flags=flags | cv2.CALIB_USE_INTRINSIC_GUESS, criteria=CRIT)


result = {"may": "OPPO Reno5", "kich_thuoc": size, "bo": {}}
for key, corners in sets.items():
    result["bo"][key] = {"so_anh": len(corners), "mo_hinh": {}}
    for name, flags in MODELS.items():
        rms, K, dist, rvecs, tvecs = calibrate(corners, flags)
        d = dist.ravel()
        entry = {"rms_px": rms, "fx": K[0, 0], "fy": K[1, 1], "cx": K[0, 2], "cy": K[1, 2],
                 "k1": float(d[0]), "k2": float(d[1]), "p1": float(d[2]), "p2": float(d[3])}
        result["bo"][key]["mo_hinh"][name] = entry
        print("%-6s %-14s rms %.3f | fx %.1f fy %.1f cx %.1f cy %.1f | k1 %.4f k2 %.4f" % (
            key, name, rms, K[0, 0], K[1, 1], K[0, 2], K[1, 2], d[0], d[1]), flush=True)
        if name == "k1k2":
            tilts = [np.degrees(np.arccos(min(1.0, abs(cv2.Rodrigues(r)[0][2, 2])))) for r in rvecs]
            pts = np.concatenate(corners)
            hull = cv2.contourArea(cv2.convexHull(pts)) / (size[0] * size[1])
            dist_sq = [float(np.linalg.norm(t)) for t in tvecs]
            rng = np.random.default_rng(42)
            boot = []
            for _ in range(40):
                _, Kb, _, _, _ = calibrate([corners[i] for i in rng.integers(0, len(corners), len(corners))], flags)
                boot.append([Kb[0, 0], Kb[1, 1], Kb[0, 2], Kb[1, 2]])
            std = np.std(boot, axis=0, ddof=1)
            result["bo"][key].update(do_nghieng_do=[float(np.min(tilts)), float(np.median(tilts)), float(np.max(tilts))],
                                     phu_khung=float(hull), khoang_cach_trung_vi_o_co=float(np.median(dist_sq)),
                                     std_bootstrap_fx_fy_cx_cy=[float(v) for v in std])
            print("       nghieng %.0f/%.0f/%.0f do | phu %.0f%% khung | bootstrap std fx %.1f fy %.1f cx %.1f cy %.1f | cach %.1f o" % (
                *result["bo"][key]["do_nghieng_do"], 100 * hull, *std, np.median(dist_sq)), flush=True)
    (HERE / "ket_qua_hieu_chuan.json").write_text(json.dumps(result, indent=1), encoding="utf-8")
