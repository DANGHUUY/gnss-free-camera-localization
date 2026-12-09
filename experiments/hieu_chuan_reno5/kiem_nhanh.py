"""Kiểm nhanh tiêu cự theo từng bộ ảnh và từng mô hình méo, dùng góc ô cờ đã lưu."""
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
cv2.setNumThreads(4)
size = (4624, 3468)
sets = {k: list(np.load(HERE / f"goc_{k}.npz")["corners"]) for k in ("luot1", "luot2")}
sets["gop"] = sets["luot1"] + sets["luot2"]
obj = np.zeros((54, 3), np.float32)
obj[:, :2] = np.mgrid[0:9, 0:6].T.reshape(-1, 2)
MODELS = {"khong_meo": cv2.CALIB_FIX_K1 | cv2.CALIB_FIX_K2 | cv2.CALIB_FIX_K3 | cv2.CALIB_ZERO_TANGENT_DIST,
          "k1k2": cv2.CALIB_FIX_K3 | cv2.CALIB_ZERO_TANGENT_DIST,
          "5_he_so": 0}
for key in ("luot2", "gop"):
    for name, flags in MODELS.items():
        rms, K, d, _, _ = cv2.calibrateCamera([obj] * len(sets[key]), sets[key], size, None, None, flags=flags)
        print("%-6s %-10s rms %.3f fx %.1f fy %.1f cx %.1f cy %.1f" % (key, name, rms, K[0, 0], K[1, 1], K[0, 2], K[1, 2]),
              flush=True)
