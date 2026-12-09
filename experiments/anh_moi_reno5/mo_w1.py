"""Mổ bộ giải W1 (chẩn đoán hậu nghiệm): khóa roll, đổi trọng số độ sâu, độ sâu lý tưởng, sai số dọc/ngang."""
import json
import math
import sys
import types
from pathlib import Path

import numpy as np

import cham_8_anh as c

HERE = Path(__file__).resolve().parent
PROC = HERE.parent
v = c.v
SRC = PROC / "goi_pnp_p3p" / "V7_Pro" / "app" / "google_colab_v3.py"


def load_patched():
    """Bản sao trong bộ nhớ của bộ giải, thêm hệ số DEPTH_LAMBDA. Không sửa tệp gốc."""
    code = SRC.read_text(encoding="utf-8")
    for old, new in (
        ("* math.sqrt(m_pairs / float(n))\n    inv_ref_sq", "* math.sqrt(m_pairs / float(n)) * DEPTH_LAMBDA\n    inv_ref_sq"),
        ("inv_var_dp = inv_sigma_dp * inv_sigma_dp\n", "inv_var_dp = inv_sigma_dp * inv_sigma_dp * DEPTH_LAMBDA\n"),
        ("costs = cost_dp + cost_c + cost_g\n", "costs = DEPTH_LAMBDA * cost_dp + cost_c + cost_g\n"),
    ):
        assert code.count(old) >= 1, old
        code = code.replace(old, new)
    mod = types.ModuleType("w1_patched")
    mod.__file__ = str(SRC)
    sys.modules[mod.__name__] = mod
    exec(compile(code, str(SRC), "exec"), mod.__dict__)
    mod.DEPTH_LAMBDA = 1.0
    return mod


mod = load_patched()


def solve(d, z, lam, lock_roll):
    mod.DEPTH_LAMBDA = lam
    lms = [mod.LandmarkData(id=m["id"], description="", pixel_uv=tuple(m["pixel_uv"]), gps=tuple(m["gps"]),
                            enu=np.array(m["enu_m"], float), depth_m=float(q)) for m, q in zip(d["landmarks"], z)]
    o = mod.solve_camera_position_gauss_newton(lms, d["focal_px"], tuple(d["image_size_wh"]), d["H"],
                                               imu_roll_deg=0.0 if lock_roll else None)
    return np.array(o[0][:2], float), o[-1]


def ideal_z(d, target):
    f, (w, h) = d["focal_px"], d["image_size_wh"]
    cam = np.array([target[0], target[1], d["H"]])
    return [float(np.linalg.norm(np.array(m["enu_m"]) - cam)
                  / math.sqrt(1 + ((m["pixel_uv"][0] - w / 2) / f) ** 2 + ((m["pixel_uv"][1] - h / 2) / f) ** 2))
            for m in d["landmarks"]]


def datasets():
    late = {r["key"]: r["z"] for r in c.load_depth(HERE / "ket_qua_colab" / "p24_late.zip")["rows"]}
    full = {r["key"]: r["z"] for r in c.load_depth(HERE / "ket_qua_colab" / "day_du.zip")["rows"]}
    new = [(it["stem"], it["ref"], np.asarray(it["target"], float),
            {"24muon": late[it["stem"]], "FP32": full[it["stem"]]}) for it in c.items_from_configs()]
    trees, cams, _ = v.load_2023_catalog()
    raw = json.loads((PROC / "goi_pnp_p3p" / "dau_vao" / "dau_vao.json").read_text(encoding="utf-8"))
    old = [(it["stem"], it["ref"], np.asarray(it["target_xy"], float),
            {"24muon": it["nguon"]["p24_late"]["z"], "FP32": it["nguon"]["day_du"]["z"]})
           for it in v.prepare_items_2023(raw["bo"]["S3"], trees, cams)]
    return {"8 moi": new, "15 cu": old}


out = {}
for name, rows in (datasets().items() if __name__ == "__main__" else ()):
    print("\n=== %s: sai so TB/TV (m)" % name)
    print("%-22s %-13s %-13s %-13s %-13s" % ("thiet lap", "24muon", "FP32", "hang", "ly tuong"))
    for label, lam, lock in (("goc (lambda 1)", 1.0, False), ("khoa roll 0", 1.0, True), ("lambda 0,5", 0.5, False),
                             ("lambda 0,25", 0.25, False), ("lambda 0 (chi hinh hoc)", 0.0, False),
                             ("lambda 4", 4.0, False)):
        cells = []
        for src in ("24muon", "FP32", "hang", "ly tuong"):
            errs, rad, lat, roll, removed = [], [], [], [], 0
            for stem, ref, target, zs in rows:
                d = v.pp.bo_gt(ref)
                z = [1.0] * 3 if src == "hang" else ideal_z(d, target) if src == "ly tuong" else zs[src]
                xy, info = solve(d, z, lam, lock)
                e = xy - target
                u = np.mean([m["enu_m"][:2] for m in d["landmarks"]], axis=0) - target
                u /= np.linalg.norm(u)
                errs.append(float(np.linalg.norm(e)))
                rad.append(float(e @ u))
                lat.append(float(u[0] * e[1] - u[1] * e[0]))
                roll.append(info["estimated_roll_deg"])
                removed += info["outlier_removed_id"] is not None
            cells.append("%.2f/%.2f" % (np.mean(errs), np.median(errs)))
            out["%s|%s|%s" % (name, label, src)] = dict(err=errs, doc=rad, ngang=lat, roll=roll, bo_moc=removed)
        print("%-22s " % label + " ".join("%-13s" % x for x in cells), flush=True)
    print("-- thiet lap goc: |doc| TB / |ngang| TB / |roll| TB / so moc bi loai")
    for src in ("24muon", "FP32", "hang", "ly tuong"):
        r = out["%s|goc (lambda 1)|%s" % (name, src)]
        print("   %-9s %.2f / %.2f / %.1f do / %d" % (src, np.mean(np.abs(r["doc"])), np.mean(np.abs(r["ngang"])),
                                                      np.mean(np.abs(r["roll"])), r["bo_moc"]))
if __name__ == "__main__":
    (HERE / "mo_w1.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
