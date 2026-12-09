# -*- coding: utf-8 -*-
"""Tao dau vao nhan xanh cho ghep moc va camera nghieng, theo QUY_TAC.md. Nhe, 1 tien trinh.
Chay: py -3.9 -B chuan_bi.py"""
import copy, ctypes, json, math, sys
from pathlib import Path
import numpy as np

ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x00004000)
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
HERE = Path(__file__).resolve().parent
T = HERE.parent
G = HERE.parents[2]
sys.path.insert(0, str(G / "tmp" / "doi_chung_cung_tien_nghiem" / "ma"))
sys.path.insert(0, str(T / "huong_1_4"))
import phuong_phap as pp          # noqa: E402
import h2_ghep_moc as hh          # noqa: E402
import h2_bo_b as hb              # noqa: E402

pp.nap_bo_giai(G / "V7_Pro" / "app" / "google_colab_v3.py")
rd = lambda p: json.loads(p.read_text(encoding="utf-8"))
dv_cu = rd(G / "tmp" / "doi_chung_cung_tien_nghiem" / "dau_vao" / "dau_vao.json")["bo"]
b1 = rd(T / "buoc1" / "sau" / "day_du.json")["dau_vao"]
nx = rd(T / "nhan_xanh" / "KET_QUA.json")
BO = {"S3": ("A", "A_theo_anh"), "S4B": ("B", "B_toi_uu")}
NGUON = {"day_du": "day_du", "p24_late": "p24_late", "p6_early_de_xuat": "p6_early_de_xuat"}
khoa = lambda g: (round(g[0], 7), round(g[1], 7))

# nhan xanh: diem moi = diem buoc 1, thay bang "doi" cua nhan_xanh
xanh = copy.deepcopy(b1)
for n, d in nx["doi_diem"].items():
    for mid, (_, moi) in d.items():
        xanh[n]["moc"][mid]["pixel_uv"] = moi


def ten_anh(e, bn):
    ung = []
    for n, a in b1.items():
        m = {khoa(x["gps"]): i for i, x in a["moc"].items()}
        ids = [m.get(khoa(l["gps"])) for l in e["ref"]["landmarks"]]
        if all(ids) and set(ids) == set(a["bo"][bn]["ids"]):
            d = sum(math.dist(a["moc"][i]["pixel_uv"], l["pixel_uv"]) for i, l in zip(ids, e["ref"]["landmarks"]))
            ung.append((d, n, ids))
    ung.sort()
    assert ung and ung[0][0] < 100 and (len(ung) == 1 or ung[1][0] > ung[0][0] + 1), (e["key"], ung[:2])
    return ung[0][1], ung[0][2]


moi, doi_anh, tasks, jobs, log = {"S3": [], "S4B": []}, {"S3": [], "S4B": []}, [], [], []
lech = []
for s, (b, bn) in BO.items():
    for e in dv_cu[s]:
        n, ids = ten_anh(e, bn)
        thu_tu = b1[n]["bo"][bn]["ids"]
        e2 = copy.deepcopy(e)
        px_doi = 0.0
        for l, i in zip(e2["ref"]["landmarks"], ids):
            p = [float(v) for v in xanh[n]["moc"][i]["pixel_uv"]]
            px_doi = max(px_doi, math.dist(p, l["pixel_uv"]))
            l["pixel_uv"] = p
        assert abs(e2["ref"]["H"] - b1[n]["H_m"]) < 1e-9 or n.startswith("IMG"), (n, e2["ref"]["H"], b1[n]["H_m"])
        assert abs(e2["ref"]["focal_px"] - b1[n]["f_px"]) < 1e-3, n
        z = {k: [float(nx["z_moi"][v][bn][n][thu_tu.index(i)]) for i in ids] for k, v in NGUON.items()}
        z["hang_so"] = [1.0, 1.0, 1.0]
        e2["nguon"] = {k: {"z": v} for k, v in z.items()}
        e2["_ten_b1"] = n
        moi[s].append(e2)
        if px_doi > 0.05:
            doi_anh[s].append(e["key"])
        # kiem voi nhan_xanh
        d = pp.bo_gt(e2["ref"]); gt = np.array(e2["ref"]["gt_xy"])
        ref = nx["anh"][bn][n]["moi"]
        sai = lambda xy: float(np.linalg.norm(np.array(xy) - gt))
        for k, ten in (("day_du", "W1_day_du"), ("p24_late", "W1_p24_late"), ("p6_early_de_xuat", "W1_p6_early_de_xuat"), ("hang_so", "W1_hang_so")):
            lech.append((abs(sai(pp.w1(d, z[k])["xy"]) - ref[ten]), b, e["key"], ten))
        lech.append((abs(sai(pp.pnp_h(d, roll_tu_do=False)["xy"]) - ref["PnP_H0"]), b, e["key"], "PnP_H0"))
        tasks.append(dict(bo=b, key=e["key"], ref=e2["ref"], z={"24 muon": z["p24_late"], "6 khoi": z["p6_early_de_xuat"],
                                                                "day du": z["day_du"], "hang so": z["hang_so"]}))

lon = max(lech)
print(f"kiem voi nhan_xanh: {len(lech)} so, lech lon nhat {lon[0]:.2e} m ({lon[1:]})")
(HERE / "kiem_dau_vao.json").write_text(json.dumps(dict(n=len(lech), max_m=lon[0], o=lon[1:], doi_anh=doi_anh,
                                                       cac_lech_lon=sorted(lech, reverse=True)[:12]), ensure_ascii=False, indent=1), encoding="utf-8")
(HERE / "dau_vao_xanh.json").write_text(json.dumps(dict(bo=moi), ensure_ascii=False), encoding="utf-8")
(HERE / "tasks.json").write_text(json.dumps(tasks, ensure_ascii=False), encoding="utf-8")

# giai lai gia thuyet ghep moc: chi anh doi diem
dm = hh.nap_danh_muc()
for s, (b, bn) in BO.items():
    for e in moi[s]:
        ref = e["ref"]; lms = ref["landmarks"]; goc = lms[0]["gps"]
        best = None
        for khu, trees in dm.items():
            cay = [(t, hh.enu_tu_goc(g, goc)) for t, g in trees]
            idx = []
            for m in lms:
                ds = [math.dist(m["enu_m"][:2], c[1][:2]) for c in cay]
                j = int(np.argmin(ds)); idx.append(j if ds[j] <= 2.0 else None)
            nk = sum(i is not None for i in idx)
            if best is None or nk > best[0]:
                best = (nk, khu, cay, idx)
        nk, khu, cay, idx = best
        them = []
        for i, m in enumerate(lms):
            if idx[i] is None:
                cay.append(("them_" + m["id"], list(m["enu_m"]))); idx[i] = len(cay) - 1; them.append(m["id"])
        if e["key"] in doi_anh[s]:
            jobs.append((dict(e, key=b + "|" + e["key"], _khu=khu, _dung_idx=idx, _them=them), cay, {}))
        elif b == "A" and e["key"] == "IMG_3645":        # doi chung: anh khong doi diem, so Colab voi gia thuyet cu
            jobs.append((dict(e, key="KIEM|" + e["key"], _khu=khu, _dung_idx=idx, _them=them), cay, {}))
(HERE / "jobs.json").write_text(json.dumps(dict(jobs=jobs), ensure_ascii=False), encoding="utf-8")
print("anh doi diem:", {k: len(v) for k, v in doi_anh.items()}, "so viec ghep moc:", len(jobs), "so ca nghieng:", len(tasks) * 13)
