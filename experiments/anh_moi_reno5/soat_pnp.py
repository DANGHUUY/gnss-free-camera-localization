"""Soát đầu vào 8 ảnh mới bằng PnP-H0 (chỉ cần điểm ảnh, tọa độ cây, độ cao)."""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PROC = HERE.parent
sys.path.insert(0, str(PROC / "bang_bat_dinh_gum"))
import run_gum_monte_carlo_v2 as v  # noqa: E402

v.init_worker()
pp = v.pp
for f in sorted((PROC / "COLAB_8_ANH" / "configs").glob("*.json")):
    c = json.loads(f.read_text(encoding="utf-8"))
    o = c["landmarks"][0]["gps"]

    def local(lat, lon):
        return [float(x) for x in v.enu(lat, lon, o[0], o[1])[:2]]

    gt = c["ground_truth_gps"]
    ref = {"H": c["camera_height_m"], "height_fixed_m": c["camera_height_m"], "focal_px": c["camera_focal_px"],
           "image_size_wh": [4624, 3468], "gt_xy": local(gt["latitude"], gt["longitude"]),
           "landmarks": [{"id": m["id"], "physical_id": m["id"], "gps": m["gps"], "pixel_uv": m["pixel"],
                          "enu_m": local(*m["gps"][:2]) + [0.0]} for m in c["landmarks"]]}
    xy = np.asarray(pp.pnp_h(pp.bo_gt(ref), roll_tu_do=False)["xy"], float)
    d = xy - np.asarray(ref["gt_xy"], float)
    print("%s  sai so %.2f m  (dong %+.2f, bac %+.2f)" % (f.stem, np.linalg.norm(d), d[0], d[1]))
