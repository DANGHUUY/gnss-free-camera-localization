# Chay tren Colab: gia lap roll du delta tren bo A, B (nhan xanh). Cung gia lap nhu camera_nghieng\chay_colab.py.
# Can o /content: tasks.json, phuong_phap.py, v7pro.py. Ket qua: /content/kq_nghieng.json
import sys, os, json, time, math, copy
sys.path.insert(0, "/content")
from multiprocessing import Pool
import numpy as np
import phuong_phap as pp

pp.nap_bo_giai("/content/v7pro.py")
DELTAS = [0, 0.5, -0.5, 1, -1, 1.5, -1.5, 2, -2, 5, -5, 10, -10]


def xoay(ref, deg):
    d = copy.deepcopy(pp.bo_gt(ref))
    f = float(d["focal_px"]); W, Hh = d["image_size_wh"]; cx, cy = W / 2.0, Hh / 2.0
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    for m in d["landmarks"]:
        x, y = (m["pixel_uv"][0] - cx) / f, (m["pixel_uv"][1] - cy) / f
        m["pixel_uv"] = [cx + f * (c * x - s * y), cy + f * (s * x + c * y)]
    return d


def lam(job):
    t, deg = job
    d = xoay(t["ref"], deg); gt = np.array(t["ref"]["gt_xy"])
    sai = lambda xy: None if xy is None else float(np.linalg.norm(np.array(xy) - gt))
    out = dict(bo=t["bo"], key=t["key"], deg=deg)
    out["PnP-H0"] = sai(pp.pnp_h(d, roll_tu_do=False)["xy"])
    out["PnP-Hr"] = sai(pp.pnp_h(d, roll_tu_do=True)["xy"])
    for ten, k in (("W1 24 muon", "24 muon"), ("W1 6 khoi", "6 khoi"), ("W1 hang", "hang so")):
        try:
            out[ten] = sai(pp.w1(d, list(map(float, t["z"][k])))["xy"])
        except Exception as e:
            out[ten] = None
            out["loi " + ten] = repr(e)[:200]
    return out


tasks = json.load(open("/content/tasks.json", encoding="utf-8"))
jobs = [(t, dg) for t in tasks for dg in DELTAS]
n = os.cpu_count()
print("CPU", n, "so ca", len(jobs), flush=True)
t0 = time.time(); kq = []
with Pool(n) as p:
    for i, r in enumerate(p.imap_unordered(lam, jobs, chunksize=2)):
        kq.append(r)
        if i % 20 == 0:
            print(f"{i + 1}/{len(jobs)} {time.time() - t0:.0f} s", flush=True)
json.dump(dict(kq=kq, giay=time.time() - t0, cpu=n), open("/content/kq_nghieng.json", "w", encoding="utf-8"), ensure_ascii=False)
print("XONG", round(time.time() - t0), flush=True)
