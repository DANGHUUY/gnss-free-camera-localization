"""Tách trọng số độ sâu của giai đoạn 1 và giai đoạn 2 (mo_w1.py đổi cả hai, giai đoạn 1 lại theo lambda^2)."""
import math
import sys
import types

import numpy as np

import mo_w1 as m


def load_split():
    code = m.SRC.read_text(encoding="utf-8")
    for old, new in (
        ("* math.sqrt(m_pairs / float(n))\n    inv_ref_sq", "* math.sqrt(m_pairs / float(n)) * math.sqrt(LAM1)\n    inv_ref_sq"),
        ("inv_var_dp = inv_sigma_dp * inv_sigma_dp\n", "inv_var_dp = inv_sigma_dp * inv_sigma_dp * LAM2\n"),
        ("costs = cost_dp + cost_c + cost_g\n", "costs = LAM2 * cost_dp + cost_c + cost_g\n"),
    ):
        assert code.count(old) >= 1, old
        code = code.replace(old, new)
    mod = types.ModuleType("w1_split")
    mod.__file__ = str(m.SRC)
    sys.modules[mod.__name__] = mod
    exec(compile(code, str(m.SRC), "exec"), mod.__dict__)
    mod.LAM1 = mod.LAM2 = 1.0
    return mod


mod = load_split()
data = m.datasets()
for name, rows in data.items():
    print("\n=== %s: sai so TB (m)   24muon / FP32 / hang / ly tuong" % name)
    for label, grid in (("ca hai = x", [(x, x) for x in (0, 0.25, 0.5, 1, 4)]),
                        ("GD1 = 1, GD2 = x", [(1, x) for x in (0, 0.25, 0.5, 1, 4)]),
                        ("GD2 = 1, GD1 = x", [(x, 1) for x in (0, 0.25, 0.5, 1, 4)])):
        print(label)
        for l1, l2 in grid:
            mod.LAM1, mod.LAM2 = l1, l2
            cells = []
            for src in ("24muon", "FP32", "hang", "ly tuong"):
                errs = []
                for stem, ref, target, zs in rows:
                    d = m.v.pp.bo_gt(ref)
                    z = [1.0] * 3 if src == "hang" else m.ideal_z(d, target) if src == "ly tuong" else zs[src]
                    lms = [mod.LandmarkData(id=k["id"], description="", pixel_uv=tuple(k["pixel_uv"]), gps=tuple(k["gps"]),
                                            enu=np.array(k["enu_m"], float), depth_m=float(q))
                           for k, q in zip(d["landmarks"], z)]
                    o = mod.solve_camera_position_gauss_newton(lms, d["focal_px"], tuple(d["image_size_wh"]), d["H"])
                    errs.append(float(np.linalg.norm(np.array(o[0][:2], float) - target)))
                cells.append("%5.2f" % np.mean(errs))
            print("   GD1 %-4s GD2 %-4s | %s" % (l1, l2, "  ".join(cells)), flush=True)
