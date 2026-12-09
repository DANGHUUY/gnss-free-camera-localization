"""Đối chiếu số đo thước và ghim camera mới với tọa độ cây ghim năm 2023."""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "bang_bat_dinh_gum"))
import run_gum_monte_carlo_v2 as v  # noqa: E402

data = json.loads((HERE / "so_do_tho.json").read_text(encoding="utf-8"))
trees, cams, _ = v.load_2023_catalog()
ref = cams["D6"]


def xy(lat, lon):
    return np.array(v.enu(lat, lon, ref[0], ref[1])[:2], float)


def tree(name):
    return xy(*trees[name]["gps_2023"][:2])


print("Thuoc so voi ghim (D6). 'tho' = trung binh 2 lan; 'tru' = tho - phan quan goc")
for seg in data["doan_thuoc"]:
    name = "6-7" if seg["doan"].startswith("khong") else seg["doan"]
    a, b = name.split("-")
    pin = float(np.linalg.norm(tree("D6_" + a) - tree("D6_" + b)))
    raw = float(np.mean(seg["lan"]))
    cut = raw - (seg["vong_quanh_goc_m"] or 0.0)
    circ = data["chu_vi_than_m"]
    centre = cut + (circ.get(a, 0.0) + circ.get(b, 0.0)) / (2 * np.pi)  # tâm đến tâm
    missing = " (thieu chu vi cay 7)" if "7" in (a, b) else ""
    print("%s: tho %.2f  tru %.2f  tam-tam %.2f  ghim %.2f  lech %+.2f  hai lan lech %.2f%s" % (
        name, raw, cut, centre, pin, centre - pin, abs(seg["lan"][0] - seg["lan"][1]), missing))

for key, info in data["ghim_camera_2023"].items():
    pts = np.array([[21 + lat / 3600, 105 + 50 / 60 + lon / 3600] for lat, lon in info["lat_lon_giay"]])
    mean = pts.mean(axis=0)
    local = np.array([xy(*p) for p in pts])
    spread = np.sqrt(((local - local.mean(axis=0)) ** 2).sum(axis=1).mean())
    print("\n%s: %.7f, %.7f | do tan 5 lan ghim (RMS) %.2f m" % (key, mean[0], mean[1], spread))
    for t in ("D9_B", "D9_C", "D6_1"):
        d = tree(t) - xy(*mean)
        print("   %s: cach %.1f m, huong %.0f do" % (t, np.linalg.norm(d), np.degrees(np.arctan2(d[0], d[1])) % 360))
for c, p in cams.items():
    print("camera cu", c, "cach vi_tri_1: %.0f m" % np.linalg.norm(
        xy(*p[:2]) - xy(21 + 14.224 / 3600, 105 + 50 / 60 + 37.73 / 3600)))
