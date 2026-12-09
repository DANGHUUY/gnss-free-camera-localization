# -*- coding: utf-8 -*-
"""Tong hop theo QUY_TAC.md: ghep moc, camera nghieng, sai so ty le; so cot cu / nhan xanh. Nhe.
Chay: py -3.9 -B tong_hop.py"""
import json, math, sys
from pathlib import Path
import numpy as np

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
HERE = Path(__file__).resolve().parent
T = HERE.parent
G = HERE.parents[2]
H14 = T / "huong_1_4"
sys.path.insert(0, str(H14))
import cham_lai_24 as c  # noqa: E402

rd = lambda p: json.loads(p.read_text(encoding="utf-8"))
moi = rd(HERE / "dau_vao_xanh.json")["bo"]
cu = c.DV
jobsB = {j[0]["key"]: j[0] for j in rd(H14 / "colab_bo_b" / "jobs.json")["jobs"]}
dong, ra = [], {}


def in_(s=""):
    dong.append(s); print(s)


def z_ly_tuong(ref):
    C = np.array([ref["gt_xy"][0], ref["gt_xy"][1], ref["H"]])
    f = float(ref["focal_px"]); W, Hh = ref["image_size_wh"]
    return [float(np.linalg.norm(np.array(m["enu_m"], float) - C)) /
            math.sqrt(1 + ((m["pixel_uv"][0] - W / 2) / f) ** 2 + ((m["pixel_uv"][1] - Hh / 2) / f) ** 2) for m in ref["landmarks"]]


NG = ["day_du", "p24_late", "p6_early_de_xuat", "hang_so", "ly_tuong"]
zB24_cu = c.z_colab("p24_late", "B")


def nguon_cu(s, e):
    if s == "S3":
        z = {k: e["nguon"][k]["z"] for k in ("day_du", "p24_late", "p6_early_de_xuat", "hang_so")}
    else:
        j = jobsB[e["key"]]["nguon"]
        z = {"day_du": j["day_du"]["z"], "p24_late": c.theo_pixel(zB24_cu, e),
             "p6_early_de_xuat": e["nguon"]["de_xuat_Pi"]["z"], "hang_so": e["nguon"]["hang_so"]["z"]}
    z["ly_tuong"] = z_ly_tuong(e["ref"])
    return z


def nguon_moi(e):
    z = {k: e["nguon"][k]["z"] for k in ("day_du", "p24_late", "p6_early_de_xuat", "hang_so")}
    z["ly_tuong"] = z_ly_tuong(e["ref"])
    return z


def cham(hyps, ref, z):
    f = float(ref["focal_px"]); W, Hh = ref["image_size_wh"]; uv = [m["pixel_uv"] for m in ref["landmarks"]]
    out = {}
    for ten in ["G"] + NG:
        if ten == "G":
            sc = lambda g: g["e_px"] ** 2
        else:
            rz = np.array([c.range_tu_z(z[ten][i], uv[i], f, W, Hh) for i in range(3)])
            sc = lambda g, rz=rz: g["e_px"] ** 2 + (float(np.std(np.log(np.array(g["r_du"]) / rz))) / c.SIGMA_D) ** 2
        g = min(hyps, key=sc)
        out[ten] = (bool(g["dung"]), float(g["sai_m"]))
    return out


# ------------------------------------------------------------ ghep moc
old_h = {"S3": {a["key"]: a for a in rd(H14 / "ket_qua_h2_co_h3" / "gia_thuyet.json")["kq"]},
         "S4B": {a["key"]: a for a in rd(H14 / "colab_bo_b" / "ket_qua" / "kq.json")["kq"]}}
kg = rd(HERE / "kq_ghep.json")
new_h = {a["key"]: a for a in kg["kq"]}
jobs = [j[0]["key"] for j in rd(HERE / "jobs.json")["jobs"]]
assert sorted(jobs) == sorted(new_h), "thieu viec ghep: %s" % sorted(set(jobs) - set(new_h))

# doi chung anh khong doi diem
a0 = {tuple(g["gan"]): g for g in old_h["S3"]["IMG_3645"]["gia_thuyet"]}
a1 = {tuple(g["gan"]): g for g in new_h["KIEM|IMG_3645"]["gia_thuyet"]}
assert set(a0) == set(a1), (len(a0), len(a1))
d_e = max(abs(a0[k]["e_px"] - a1[k]["e_px"]) for k in a0)
d_s = np.array([abs(a0[k]["sai_m"] - a1[k]["sai_m"]) for k in a0])
in_(f"Doi chung IMG_3645 (A, khong doi diem): {len(a0)} gia thuyet; lech e_px max {d_e:.2e}; lech vi tri TV {np.median(d_s):.2e} m, max {d_s.max():.2e} m, so gia thuyet lech > 1 cm: {int((d_s > 0.01).sum())}")
zk = nguon_cu("S3", next(e for e in cu["S3"] if e["key"] == "IMG_3645"))
ref0 = next(e for e in cu["S3"] if e["key"] == "IMG_3645")["ref"]
c0, c1 = cham(list(a0.values()), ref0, zk), cham(list(a1.values()), ref0, zk)
in_("  chon top1 giong nhau o moi cach cham: " + str(all(c0[k][0] == c1[k][0] and abs(c0[k][1] - c1[k][1]) < 0.01 for k in c0)))

for s, b in (("S3", "A"), ("S4B", "B")):
    res = {"cu": [], "moi": []}
    for e_cu, e_m in zip(cu[s], moi[s]):
        k = e_cu["key"]; assert k == e_m["key"]
        res["cu"].append(cham(old_h[s][k]["gia_thuyet"], e_cu["ref"], nguon_cu(s, e_cu)))
        h = new_h.get(b + "|" + k, old_h[s][k])
        res["moi"].append(cham(h["gia_thuyet"], e_m["ref"], nguon_moi(e_m)))
    in_(); in_(f"== Ghep moc, bo {b}: dung/15 (hinh-hoc-dung -> sai) (sai -> dung); sai so vi tri TB / TV (m); tieu chi")
    ra["ghep_" + b] = {}
    for ten in ["G"] + NG:
        o = {}
        for v in ("cu", "moi"):
            t1 = [r[ten][0] for r in res[v]]; g = [r["G"][0] for r in res[v]]; sai = [r[ten][1] for r in res[v]]
            o[v] = dict(dung=int(sum(t1)), d2s=int(sum(x and not y for x, y in zip(g, t1))), s2d=int(sum(y and not x for x, y in zip(g, t1))),
                        tb=float(np.mean(sai)), tv=float(np.median(sai)), top1=t1)
            o[v]["dat"] = bool(ten != "G" and o[v]["dung"] - sum(g) >= 3 and o[v]["d2s"] <= 1)
        ra["ghep_" + b][ten] = o
        f = lambda x: f"{x['dung']:2d} ({x['d2s']}) ({x['s2d']}) {x['tb']:6.2f} / {x['tv']:5.2f} {'DAT' if x['dat'] else '   '}"
        in_(f"  {ten:18s} cu  {f(o['cu'])}   | xanh {f(o['moi'])}")
    in_("  anh doi ket qua (24 muon): " + str([e["key"] for e, x, y in zip(moi[s], res["cu"], res["moi"]) if x["p24_late"][0] != y["p24_late"][0]]))

# ------------------------------------------------------------ camera nghieng
kn = rd(HERE / "kq_nghieng.json")["kq"]
assert len(kn) == 390, len(kn)
nx = rd(T / "nhan_xanh" / "KET_QUA.json")
b1ten = {(b, e["key"]): e["_ten_b1"] for s, b in (("S3", "A"), ("S4B", "B")) for e in moi[s]}
BN = {"A": "A_theo_anh", "B": "B_toi_uu"}
lech = []
for r in kn:
    if r["deg"] == 0:
        ref = nx["anh"][BN[r["bo"]]][b1ten[(r["bo"], r["key"])]]["moi"]
        for p, q in (("PnP-H0", "PnP_H0"), ("W1 24 muon", "W1_p24_late"), ("W1 6 khoi", "W1_p6_early_de_xuat"), ("W1 hang", "W1_hang_so")):
            lech.append((abs(r[p] - ref[q]), r["bo"], r["key"], p))
in_(); in_(f"Kiem nghieng tai 0 do voi nhan_xanh ({len(lech)} so): lech TV {np.median([x[0] for x in lech]):.2e}, max {max(lech)[0]:.2e} m {max(lech)[1:]}")
PP = ["PnP-H0", "PnP-Hr", "W1 24 muon", "W1 6 khoi", "W1 hang"]
old_n = rd(T / "camera_nghieng" / "ket_qua" / "kq.json")["kq"]
MUC = [0, 0.5, 1, 1.5, 2, 5, 10]
for b in ("A", "B"):
    in_(); in_(f"== Camera nghieng, bo {b}: sai so TB (TV) theo |delta|, m")
    in_("  |delta| " + "".join(f"{p:>18s}" for p in PP))
    ra["nghieng_" + b] = {}
    for a in MUC:
        cells = []; ra["nghieng_" + b][str(a)] = {}
        for p in PP:
            v = np.array([np.nan if r[p] is None else r[p] for r in kn if r["bo"] == b and abs(r["deg"]) == a], float)
            ok = v[~np.isnan(v)]
            ra["nghieng_" + b][str(a)][p] = dict(tb=float(ok.mean()), tv=float(np.median(ok)), loi=int(np.isnan(v).sum()), n=len(v))
            cells.append(f"{ok.mean():6.2f} ({np.median(ok):5.2f}){'' if len(ok) == len(v) else ' l%d' % (len(v) - len(ok))}")
        in_(f"  {a:5}  " + "".join(f"{x:>18s}" for x in cells))

in_(); in_("== Tieu chi tai 5 do (video: so cu, dau vao khong doi)")
dat = True
for b in ("A", "B", "video"):
    if b == "video":
        t = {p: float(np.mean([r[p] for r in old_n if r["bo"] == "video" and abs(r["deg"]) == 5])) for p in ("PnP-H0", "W1 24 muon", "W1 hang")}
    else:
        t = {p: ra["nghieng_" + b]["5"][p]["tb"] for p in ("PnP-H0", "W1 24 muon", "W1 hang")}
    ok = t["W1 24 muon"] <= 0.9 * t["PnP-H0"] and t["W1 24 muon"] < t["W1 hang"]; dat &= ok
    in_(f"  {b}: W1 24 {t['W1 24 muon']:.2f}, PnP-H0 {t['PnP-H0']:.2f}, W1 hang {t['W1 hang']:.2f} -> {'dat' if ok else 'khong dat'}")
in_("KET LUAN: " + ("DAT" if dat else "KHONG DAT"))

# cap theo anh, W1 24 muon - W1 hang va - PnP-H0 (TB hai dau), khoang 95% lay lai mau theo anh
rng = np.random.default_rng(20261205)
in_(); in_("== Hieu theo anh (am = W1 24 muon tot hon), TB [KTC 95%], so anh thang/15")
for b in ("A", "B"):
    for a in (0, 2, 5):
        for q in ("PnP-H0", "W1 hang"):
            keys = [e["key"] for e in moi["S3" if b == "A" else "S4B"]]
            d = np.array([np.mean([r["W1 24 muon"] - r[q] for r in kn if r["bo"] == b and r["key"] == k and abs(r["deg"]) == a]) for k in keys])
            ms = d[rng.integers(0, len(d), (10000, len(d)))].mean(1)
            in_(f"  {b} {a} do, - {q:8s}: {d.mean():+6.2f} [{np.percentile(ms, 2.5):+6.2f}; {np.percentile(ms, 97.5):+6.2f}] {int((d < 0).sum())}/15")

# ------------------------------------------------------------ sai so ty le do sau
in_(); in_("== Sai so ty le do sau tai moc (RMS log sau khi bo he so chung), TV / TB %")
for s, b in (("S3", "A"), ("S4B", "B")):
    ra["ty_le_" + b] = {}
    for k in ("day_du", "p24_late", "p6_early_de_xuat", "hang_so"):
        o = {}
        for v, bo in (("cu", cu[s]), ("moi", moi[s])):
            e_ = []
            for e in bo:
                z = (nguon_cu(s, e) if v == "cu" else nguon_moi(e))
                lg = np.log(np.array(z[k]) / np.array(z["ly_tuong"]))
                e_.append(100 * float(np.sqrt(np.mean((lg - lg.mean()) ** 2))))
            o[v] = (float(np.median(e_)), float(np.mean(e_)))
        ra["ty_le_" + b][k] = o
        in_(f"  {b} {k:18s} cu {o['cu'][0]:5.1f} / {o['cu'][1]:5.1f}   xanh {o['moi'][0]:5.1f} / {o['moi'][1]:5.1f}")

(HERE / "tom_tat.txt").write_text("\n".join(dong), encoding="utf-8")
(HERE / "tom_tat.json").write_text(json.dumps(ra, ensure_ascii=False, indent=1), encoding="utf-8")
