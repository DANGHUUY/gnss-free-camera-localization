# -*- coding: utf-8 -*-
"""Chay W1 (Depth Pro day du, 24 khoi nen muon, do sau hang) tren 120 bo cua tep ngoai (chi doc nhu du lieu).
Do sau: day du doc tu ban do da luu (buoc1); 24 muon chay suy luan tung bo tren may nay. Bao DU 120 bo.
Chay: py -3.9 -I -B chay_w1_120.py <tep.json>"""
import os, sys
for _k in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "4"
sys.dont_write_bytecode = True
import ctypes
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x00004000)  # BELOW_NORMAL
import json, math, site, statistics as st
sys.path.append(site.getusersitepackages())
from pathlib import Path
import numpy as np
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
HERE = Path(__file__).resolve().parent
T = HERE.parents[1]
ROOT = HERE.parents[3]
sys.path.insert(0, str(T / "buoc1"))
import chay_buoc1 as B1
import torch
torch.set_num_threads(B1.THREADS)
try:
    torch.set_num_interop_threads(1)
except RuntimeError:
    pass
PKG = ROOT / "bài báo" / "paper-workspace" / "output" / "processing" / "goi_pnp_p3p"
sys.path.insert(0, str(PKG / "ma"))
import phuong_phap as pp
import google_colab_v3 as core
pp.nap_bo_giai(PKG / "V7_Pro" / "app" / "google_colab_v3.py")

ngoai = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))["bo"]["P3P_R_120"]
doi = {r["key"]: r for r in json.loads((HERE / "ket_qua_doi_chieu.json").read_text(encoding="utf-8"))}
dv = json.loads((T / "buoc1" / "sau" / "day_du.json").read_text(encoding="utf-8"))["dau_vao"]
cu = {(r["anh"], r["bo"]): r for r in json.loads((T / "p3p_120" / "ket_qua.json").read_text(encoding="utf-8"))}
ban_do, rows = {}, []
runner = B1.tao_runner(core, "p24_late")
a0 = dv[sorted(dv)[0]]
runner.predict(Path(a0["duong_dan"]), [tuple(a0["moc"][m]["pixel_uv"]) for m in a0["bo"]["A_theo_anh"]["ids"]],
               tuple(a0["kich_thuoc_wh"]), {}, focal_px=a0["f_px"])                       # khoi dong, bo di
for i, it in enumerate(ngoai):
    ref = it["ref"]; k = it["key"]; n = doi[k]["anh_ta"]; a = dv[n]
    size = tuple(a["kich_thuoc_wh"]); assert list(size) == list(ref["image_size_wh"])
    pix = [tuple(l["pixel_uv"]) for l in ref["landmarks"]]
    if n not in ban_do:
        ban_do[n] = torch.from_numpy(np.load(T / "buoc1" / "ban_do" / "day_du" / (Path(n).stem + ".npz"))["depth_f16"].astype(np.float32))
    z = dict(day_du=[float(v) for v in core.sample_native_depth(ban_do[n], pix, size)],
             p24_late=[float(v) for v in runner.predict(Path(a["duong_dan"]), pix, size, {}, focal_px=ref["focal_px"])[1]],
             hang=[1.0, 1.0, 1.0])
    d = pp.bo_gt(ref); gt = ref["gt_xy"]
    r = dict(key=k, anh=n, khop_pixel=doi[k]["khop_pixel"], z=z, PnP_H0=doi[k]["PnP_H0"], P3P_R=doi[k]["P3P_R"])
    for ten in z:
        x = pp.w1(d, z[ten])["xy"]
        r["W1_" + ten] = None if x is None else math.hypot(x[0] - gt[0], x[1] - gt[1])
    o = cu[(n, doi[k]["bo_ta"])]
    r["cu"] = {m: o[m] for m in ("W1_day_du", "W1_p24", "W1_hang")}
    rows.append(r)
    if (i + 1) % 30 == 0:
        print(i + 1, "bo xong", flush=True)
(HERE / "ket_qua_w1_120.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")

for moi_, cu_ in (("W1_day_du", "W1_day_du"), ("W1_p24_late", "W1_p24"), ("W1_hang", "W1_hang")):
    dl = [abs(r[moi_] - r["cu"][cu_]) for r in rows if r["khop_pixel"] and r[moi_] is not None]
    print("kiem %s tren %d bo trung diem: lech voi ket qua cu trung vi %.3f m, lon nhat %.3f m, so bo lech >0,1 m: %d" % (moi_, len(dl), np.median(dl), max(dl), sum(x > 0.1 for x in dl)))
PP = ["W1_day_du", "W1_p24_late", "W1_hang", "PnP_H0", "P3P_R"]
def tom(tieu, rr):
    print("--", tieu, "(%d bo)" % len(rr))
    for m in PP:
        v = [r[m] for r in rr if r[m] is not None]
        print("%-14s n=%3d TB=%6.2f TV=%6.2f so>20m=%d" % (m, len(v), st.mean(v), st.median(v), sum(x > 20 for x in v)))
tom("toan bo", rows)
tom("cac bo moi phuong phap deu co nghiem", [r for r in rows if all(r[m] is not None for m in PP)])
rng = np.random.default_rng(20261203); anh = sorted({r["anh"] for r in rows})
for a_, b_ in (("W1_day_du", "PnP_H0"), ("W1_p24_late", "PnP_H0"), ("W1_day_du", "W1_hang"), ("W1_p24_late", "W1_hang"), ("W1_day_du", "P3P_R")):
    nhom = {x: [r[a_] - r[b_] for r in rows if r["anh"] == x and r[a_] is not None and r[b_] is not None] for x in anh}
    tat = [v for x in anh for v in nhom[x]]
    ms = []
    for _ in range(10000):
        ch = rng.integers(0, len(anh), len(anh))
        ms.append(np.mean(np.concatenate([nhom[anh[j]] for j in ch])))
    print("%-24s hieu TB %+6.2f  khoang 95%% theo anh [%+6.2f; %+6.2f]  thang %d/%d" % (a_ + " - " + b_, np.mean(tat), np.percentile(ms, 2.5), np.percentile(ms, 97.5), sum(v < 0 for v in tat), len(tat)))
