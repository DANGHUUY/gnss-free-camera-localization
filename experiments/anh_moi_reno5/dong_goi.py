"""Dựng gói COLAB_8_ANH.zip từ gói Pi và 8 ảnh Reno5 mới; soát nhanh bằng PnP-H0 (không cần độ sâu)."""
import copy
import hashlib
import json
import shutil
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PROC = HERE.parent
PI = PROC / "DO_PI_24"
OUT = PROC / "COLAB_8_ANH"
sys.path.insert(0, str(PROC / "bang_bat_dinh_gum"))
import run_gum_monte_carlo_v2 as v  # noqa: E402

FOCAL, HEIGHT = 3490.0, 13.65
trees, cams, _ = v.load_2023_catalog()
raw = json.loads((PROC / "do_chieu_0712" / "so_do_tho.json").read_text(encoding="utf-8"))["ghim_camera_2023"]
marks = json.loads((HERE / "diem_goc_cay.json").read_text(encoding="utf-8"))
camera = {}
for key, info in raw.items():
    pts = np.array([[21 + a / 3600, 105 + 50 / 60 + b / 3600] for a, b in info["lat_lon_giay"]])
    camera[key] = pts.mean(axis=0)

for sub in ("configs", "images"):
    (OUT / sub).mkdir(parents=True, exist_ok=True)
shutil.copytree(PI / "ml-depth-pro", OUT / "ml-depth-pro", dirs_exist_ok=True,
                ignore=shutil.ignore_patterns("__pycache__"))
shutil.copy2(PI / "google_colab_v3.py", OUT)
shutil.copy2(HERE / "chay_colab.py", OUT)

# Thêm bản FP32 đầy đủ để đối chiếu
code = (PI / "do_pi.py").read_text(encoding="utf-8")
anchor = "MAC_DINH = ["
extra = ('VARIANTS["day_du"] = (P24, None)\n'
         'OPTS["day_du"] = {"fp32": True, "image": list(range(24)), "policy": {"mode": "all"}, "khoi_dong": False}\n')
assert code.count(anchor) == 1
(OUT / "do_pi.py").write_text(code.replace(anchor, extra + anchor), encoding="utf-8")
compile((OUT / "do_pi.py").read_text(encoding="utf-8"), "do_pi.py", "exec")

manifest = json.loads((PI / "input_manifest.json").read_text(encoding="utf-8"))
manifest["inputs"], refs = [], {}
for stem, m in marks.items():
    name = f"IMG20261207{stem}"
    shutil.copy2(HERE / "anh" / f"{name}.jpg", OUT / "images")
    lat, lon = camera[m["nhom"]]
    cfg = {"image": f"../images/{name}.jpg", "camera_height_m": HEIGHT, "camera_focal_px": FOCAL,
           "landmarks": [{"id": f"tree_{t}", "pixel": [float(p[0]), float(p[1])],
                          "gps": [trees[n]["gps_2023"][0], trees[n]["gps_2023"][1], 0.0]}
                         for t, n, p in zip(("B", "C", "1"), ("D9_B", "D9_C", "D6_1"), m["pixel_B_C_1"])],
           "ground_truth_gps": {"latitude": float(lat), "longitude": float(lon), "height": HEIGHT,
                                "description": "Trung bình 5 lần ghim bản đồ 2023, đo 07/12/2026."}}
    (OUT / "configs" / f"{name}.json").write_text(json.dumps(cfg, indent=1, ensure_ascii=False), encoding="utf-8")
    manifest["inputs"].append({"key": name, "image": f"{name}.jpg",
                               "image_sha256": hashlib.sha256((OUT / "images" / f"{name}.jpg").read_bytes()).hexdigest()})
(OUT / "input_manifest.json").write_text(json.dumps(manifest, indent=1), encoding="utf-8")
print("zip:", shutil.make_archive(str(OUT), "zip", OUT))

# Soát đầu vào bằng PnP-H0: nhầm cây hoặc nhầm điểm thì sai số sẽ rất lớn
v.init_worker()
pp = v.pp
dv = json.loads((PROC / "goi_pnp_p3p" / "dau_vao" / "dau_vao.json").read_text(encoding="utf-8"))
template = v.prepare_items_2023(dv["bo"]["S3"], trees, cams)[0]["ref"]
print("khoa trong ref:", sorted(template), "| moc:", sorted(template["landmarks"][0]))
