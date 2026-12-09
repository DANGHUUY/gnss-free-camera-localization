# -*- coding: utf-8 -*-
"""Doi chieu tep dau vao 120 bo tu ben ngoai (chi doc nhu du lieu) voi dau vao cua ta, roi chay P3P-R va PnP-H0 bang ma goc.
Chay: py -3.9 -I -B doi_chieu.py <tep_ngoai.json>"""
import sys, json, math, statistics as st
from pathlib import Path
HERE = Path(__file__).resolve().parent
T = HERE.parents[1]                       # do_sai_so_do_sau
ROOT = HERE.parents[3]
PKG = ROOT / "bài báo" / "paper-workspace" / "output" / "processing" / "goi_pnp_p3p"
sys.path.insert(0, str(PKG / "ma"))
import phuong_phap as pp
pp.nap_bo_giai(PKG / "V7_Pro" / "app" / "google_colab_v3.py")

ngoai = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))["bo"]["P3P_R_120"]
ta = json.loads((T / "chon_bo_cay" / "dau_vao_chon.json").read_text(encoding="utf-8"))["anh"]
cu = {(r["anh"], r["bo"]): r for r in json.loads((T / "p3p_120" / "ket_qua.json").read_text(encoding="utf-8"))}
G = pp_G = None

def khoa_px(uvs):
    return frozenset((round(u, 1), round(v, 1)) for u, v in uvs)

bang = {}
for n, a in ta.items():
    m = {x["id"]: x for x in a["moc"]}
    for rec in a["bo3"]:
        kk = khoa_px(m[i]["pixel_uv"] for i in rec["ids"])   # anh d6 mang ten khac trong tep ngoai: khop theo pixel
        assert kk not in bang
        bang[kk] = (n, a, [m[i] for i in rec["ids"]], "+".join(rec["ids"]))

rows, khong_khop, da_dung, bang_ten = [], [], set(), {}
lech = dict(gps=0.0, f=0.0, wh=0, H=0.0)
ds_lech_H, ds_lech_f, ds_lech_gps = set(), set(), set()
for it in ngoai:
    ref = it["ref"]
    k = khoa_px(l["pixel_uv"] for l in ref["landmarks"])
    d = pp.bo_gt(ref); gt = ref["gt_xy"]
    def sai(r):
        return None if r["xy"] is None else math.hypot(r["xy"][0] - gt[0], r["xy"][1] - gt[1])
    p, h = pp.p3p_r(d), pp.pnp_h(d, False)
    r = dict(key=it["key"], stem=it["stem"], P3P_R=sai(p), PnP_H0=sai(h), n_nghiem=p["n_nghiem"], n_sau_loc=p["n_sau_b"])
    if k not in bang:
        khong_khop.append(it["key"])
    else:
        n, a, moc, bo = bang[k]; da_dung.add(k); bang_ten[it["key"]] = n
        theo_px = {(round(x["pixel_uv"][0], 1), round(x["pixel_uv"][1], 1)): x for x in moc}
        for l in ref["landmarks"]:
            x = theo_px[(round(l["pixel_uv"][0], 1), round(l["pixel_uv"][1], 1))]
            e = max(abs(l["gps"][0] - x["gps"][0]), abs(l["gps"][1] - x["gps"][1])) * 111320
            lech["gps"] = max(lech["gps"], e)
            if e > 0.01: ds_lech_gps.add(it["stem"])
        if abs(ref["focal_px"] - a["f_px"]) > 1e-6: ds_lech_f.add((it["stem"], ref["focal_px"], a["f_px"]))
        if abs(ref["H"] - a["H_m"]) > 1e-6: ds_lech_H.add((it["stem"], ref["H"], a["H_m"]))
        if list(ref["image_size_wh"]) != list(a["kich_thuoc_wh"]): lech["wh"] += 1
        o = cu[(n, bo)]
        r.update(bo_ta=bo, cu_P3P_R=o.get("P3P_R"), cu_PnP_H0=o.get("PnP_H0"))
    rows.append(r)

print("bo ngoai:", len(ngoai), "| bo cua ta:", len(bang), "| khop pixel:", len(da_dung), "| khong khop:", len(khong_khop))
for x in khong_khop[:20]: print("  khong khop:", x)
print("lech GPS lon nhat (m): %.6f | anh lech GPS >1 cm: %s" % (lech["gps"], sorted(ds_lech_gps)))
print("lech f:", sorted(ds_lech_f)); print("lech H:", sorted(ds_lech_H)); print("lech kich thuoc:", lech["wh"])
print("so nghiem sau loc:", {k: sum(r["n_sau_loc"] == k for r in rows) for k in range(5)})

def tom(ten, v):
    print("%-34s n=%3d TB=%.4f TV=%.4f so>50m=%d" % (ten, len(v), st.mean(v), st.median(v), sum(x > 50 for x in v)))
for k in ("P3P_R", "PnP_H0"):
    tom(k + " (tren dau vao ngoai)", [r[k] for r in rows if r[k] is not None])
    cap = [(r[k], r["cu_" + k], r["key"]) for r in rows if r.get(k) is not None and r.get("cu_" + k) is not None]
    chi1 = [r["key"] for r in rows if "bo_ta" in r and (r[k] is None) != (r.get("cu_" + k) is None)]
    tom(k + " (ket qua cu, cung bo)", [c[1] for c in cap])
    dl = sorted(((abs(x - y), key, x, y) for x, y, key in cap), reverse=True)
    print("  lech |moi-cu| lon nhat %.2e m; so bo lech >1 cm: %d/%d; co/khong nghiem khac nhau: %d" % (dl[0][0], sum(z[0] > 0.01 for z in dl), len(dl), len(chi1)))
    for z in dl[:5]:
        if z[0] > 0.01: print("    %s moi=%.3f cu=%.3f" % (z[1], z[2], z[3]))
both = [r for r in rows if r["P3P_R"] is not None]
print("ten anh ngoai -> ten cua ta:", sorted({(r["stem"], bang_ten[r["key"]]) for r in rows if r["key"] in bang_ten and not bang_ten[r["key"]].startswith(r["stem"])}))
tom("PnP-H0 tren cac bo P3P-R co nghiem", [r["PnP_H0"] for r in both])
print("P3P-R tot hon PnP-H0:", sum(r["P3P_R"] < r["PnP_H0"] for r in both), "/", len(both))
# --- bo khong khop pixel: tim anh cua ta co cung toa do moc, pixel gan nhat
g = lambda v: (round(v[0], 6), round(v[1], 6))
anh_ngoai = {}
for it in ngoai:
    d_ = anh_ngoai.setdefault(it["stem"], dict(wh=tuple(it["ref"]["image_size_wh"]), moc={}))
    for l in it["ref"]["landmarks"]: d_["moc"][g(l["gps"])] = tuple(l["pixel_uv"])
print("--- pixel khac nhau theo anh ---")
anh_map = {}
for s_, d_ in sorted(anh_ngoai.items()):
    ung = []
    for n, a in ta.items():
        mm = {g(x["gps"]): x for x in a["moc"]}
        if tuple(a["kich_thuoc_wh"]) == d_["wh"] and set(mm) == set(d_["moc"]):
            ds = [(mm[q]["id"], math.dist(mm[q]["pixel_uv"], d_["moc"][q]), tuple(mm[q]["pixel_uv"]), d_["moc"][q]) for q in mm]
            ung.append((sum(x[1] for x in ds) / len(ds), n, ds))
    ung.sort()
    if not ung: print(s_, "KHONG co anh cua ta cung tap moc"); continue
    tb, n, ds = ung[0]; anh_map[s_] = n
    khac = [(i, round(e, 1), ta_, ng) for i, e, ta_, ng in ds if e > 0.05]
    print("%s -> %-24s lech TB %.1f px (ung vien thu 2: %s)" % (s_, n, tb, ("%.1f px" % ung[1][0]) if len(ung) > 1 else "-"))
    for x in khac: print("      %s lech %.1f px | ta %s | ngoai %s" % x)
print("so anh cua ta duoc gan:", len(set(anh_map.values())), "/", len(anh_map))
# so sanh tung bo theo (anh, tap toa do moc)
cap = []
for it, r in zip(ngoai, rows):
    n = anh_map[it["stem"]]; a = ta[n]; mm = {g(x["gps"]): x["id"] for x in a["moc"]}
    ids = {mm[g(l["gps"])] for l in it["ref"]["landmarks"]}
    bo = next("+".join(rec["ids"]) for rec in a["bo3"] if set(rec["ids"]) == ids)
    o = cu[(n, bo)]
    r.update(anh_ta=n, bo_ta=bo, khop_pixel=it["key"] in bang_ten, cu_P3P_R=o.get("P3P_R"), cu_PnP_H0=o.get("PnP_H0"))
    cap.append(r)
assert len({(r["anh_ta"], r["bo_ta"]) for r in cap}) == 120
for k in ("P3P_R", "PnP_H0"):
    for ten, loc in (("khop pixel", True), ("khac pixel", False)):
        v = [r for r in cap if r["khop_pixel"] == loc and r[k] is not None and r["cu_" + k] is not None]
        tom("%s %s: dau vao ngoai" % (k, ten), [r[k] for r in v]); tom("%s %s: dau vao cua ta" % (k, ten), [r["cu_" + k] for r in v])
    tom(k + " toan bo: dau vao cua ta", [r["cu_" + k] for r in cap if r["cu_" + k] is not None])
(HERE / "ket_qua_doi_chieu.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
