"""(1) Kiểm cấu hình đã chạy và sai số tỷ lệ độ sâu. (2) Bất định theo QUY_TAC_8_ANH.md, M = 2000."""
import json
import math
import multiprocessing as mp
import os
from pathlib import Path

for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_k] = "1"

import numpy as np

import cham_8_anh as c

HERE = Path(__file__).resolve().parent
v = c.v
M = 2000
TREE_SIGMA = {"tree_B": "D9_B", "tree_C": "D9_C", "tree_1": "D6_1"}


def job(arg):
    it, method, roll_sigma, z, sig, seed = arg
    pp = v.pp
    v.TILT_SIGMA_DEG, v.FOCAL_SIGMA_PX = roll_sigma, 35.0
    ref = it["ref"]
    warm = None
    if method == "PnP-H0":
        a = pp.pnp_h(pp.bo_gt(ref), roll_tu_do=False)
        nominal = np.asarray(a["xy"], float)
        warm = (nominal[0], nominal[1], math.radians(a["yaw_deg"]), math.radians(a["pitch_deg"]))
    else:
        nominal = np.asarray(pp.w1(pp.bo_gt(ref), z)["xy"], float)
    rng = np.random.default_rng(seed)
    comp = [0.033] * 3 if method == "De xuat" else None
    samples = [v.solve("W1_p24_late" if method == "De xuat" else "PnP-H0", ref, z, comp, "ALL",
                       np.random.default_rng(rng.integers(0, 2 ** 63 - 1)), sigma_tree_vec=sig,
                       sigma_h=0.15, warm_start=warm) for _ in range(M)]
    uc, _ = v.summarize_delta(samples, nominal)
    return {"stem": it["stem"], "method": method, "roll": roll_sigma, "u_c": uc,
            "error": float(np.linalg.norm(nominal - it["target"]))}


if __name__ == "__main__":
    data = c.load_depth(HERE / "ket_qua_colab" / "p24_late.zip")
    res = data["rows"][0]["result"]
    print("khoa cau hinh trong ket qua:", {k: res[k] for k in res if "patch" in k.lower() or "block" in k.lower()
                                             and not isinstance(res[k], dict)})
    z = {r["key"]: r["z"] for r in data["rows"]}
    items = c.items_from_configs()
    trees, _, _ = v.load_2023_catalog()
    print("\nSai so ty le do sau (RMS log sau khi bo he so chung), %; tham chieu = vi tri ghim")
    errs, flat = [], []
    for it in items:
        d = it["ref"]
        f, (w, h) = d["focal_px"], d["image_size_wh"]
        cam = np.array([it["target"][0], it["target"][1], d["H"]])
        rng_true = np.array([np.linalg.norm(np.array(m["enu_m"]) - cam) for m in d["landmarks"]])
        norm = np.array([math.sqrt(1 + ((m["pixel_uv"][0] - w / 2) / f) ** 2 + ((m["pixel_uv"][1] - h / 2) / f) ** 2)
                         for m in d["landmarks"]])
        ideal = rng_true / norm
        for name, q, store in (("de xuat", np.array(z[it["stem"]]), errs), ("hang", np.ones(3), flat)):
            x = np.log(q / ideal)
            store.append(float(np.sqrt(np.mean((x - x.mean()) ** 2))))
        x = np.log(np.array(z[it["stem"]]) / ideal)
        print("  %s  de xuat %.1f | hang %.1f | lech tung cay B C 1: %s" % (
            it["stem"][-6:], 100 * errs[-1], 100 * flat[-1], " ".join("%+.1f" % t for t in 100 * (x - x.mean()))))
    print("  trung vi: de xuat %.1f%% | hang %.1f%% (15 anh cu: de xuat 3,1%%)" % (
        100 * np.median(errs), 100 * np.median(flat)))

    jobs = []
    for i, it in enumerate(items):
        sig = [trees[TREE_SIGMA[m["id"]]]["sigma_tree_m"] for m in it["ref"]["landmarks"]]
        for method in ("De xuat", "PnP-H0"):
            for roll in (0.5, 1.0, 2.0):
                jobs.append((it, method, roll, z[it["stem"]], sig, 20261207 + 100 * i + int(10 * roll)))
    with mp.Pool(3, initializer=v.init_worker) as pool:
        out = pool.map(job, jobs, chunksize=1)
    (HERE / "bat_dinh_8_anh.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print("\nBat dinh (M=%d)" % M)
    for method in ("De xuat", "PnP-H0"):
        for roll in (0.5, 1.0, 2.0):
            s = [r for r in out if r["method"] == method and r["roll"] == roll]
            print("  %-8s roll %.1f | u_c TV %.2f m | e/u_c TV %.2f | trong 2u_c: %d/8" % (
                method, roll, np.median([r["u_c"] for r in s]), np.median([r["error"] / r["u_c"] for r in s]),
                sum(r["error"] <= 2 * r["u_c"] for r in s)))
    for r in out:
        if r["method"] == "De xuat" and r["roll"] == 2.0:
            print("    %s  e %.2f  u_c %.2f  %s" % (r["stem"][-6:], r["error"], r["u_c"],
                                                "trong" if r["error"] <= 2 * r["u_c"] else "NGOAI"))
