"""Nhận đúng cây trên 8 ảnh với bản đồ H2 gốc (danh mục 7 cây khu D9). Chạy SAU bản 10 cây."""
import json
import math
import time
from multiprocessing import Pool

import numpy as np

import ghep_moc_8_anh as g

PATH = g.ROOT / "data" / "d6 json" / "d9 đánh dấu theo id cây_v2" / "danh_muc_7_cay_d9.json"


def jobs():
    import cham_8_anh as c

    trees = c.v.load_2023_catalog()[0]
    names = sorted(n for n in trees if not n.startswith("C3_"))
    catalog = json.loads(PATH.read_text(encoding="utf-8"))["trees"]
    gps, label = [], []
    for t in catalog:
        ds = {n: float(np.linalg.norm(c.v.enu(*trees[n]["gps_2023"], t["gps"][0], t["gps"][1])[:2])) for n in names}
        n = min(ds, key=ds.get)
        gps.append(trees[n]["gps_2023"] if ds[n] < 4.0 else t["gps"][:2])
        label.append(n if ds[n] < 4.0 else "d9_" + t["id"])
    assert len(set(label)) == 7 and {"D9_B", "D9_C", "D6_1"} <= set(label), label
    print("ban do:", label, flush=True)
    out = []
    for e, _, extra in g.jobs():
        o = e["ref"]["landmarks"][0]["gps"]
        cay = [(n, [float(x) for x in c.v.enu(p[0], p[1], o[0], o[1])[:2]] + [0.0]) for n, p in zip(label, gps)]
        idx = []
        for m in e["ref"]["landmarks"]:
            ds = [math.dist(m["enu_m"][:2], t[1][:2]) for t in cay]
            j = int(np.argmin(ds))
            assert ds[j] < 0.5, (e["key"], m["id"], ds[j])
            idx.append(j)
        out.append((dict(e, _dung_idx=idx, _khu="d9 goc"), cay, extra))
    return out


def main():
    g.low_priority()
    todo = jobs()
    t0 = time.time()
    done = []
    with Pool(3) as p:
        for r in p.imap(g.h2.lam_anh, todo):
            done.append(r)
            print("xong %s (%d gia thuyet), %.0f s" % (r["key"], len(r["gia_thuyet"]), time.time() - t0), flush=True)
    (g.HERE / "ghep_d9_gia_thuyet.json").write_text(json.dumps(done), encoding="utf-8")
    summary = {}
    for name, src in (("G", None), ("G+24muon", "p24_late"), ("G+FP32", "day_du"), ("G+hang", "hang_so"),
                      ("G+ly_tuong", "ly_tuong")):
        ok, rank, err = [], [], []
        for a in done:
            gs = sorted(a["gia_thuyet"], key=lambda h: h["e_px"] ** 2 + (0 if src is None else (h["eD"][src] / 0.10) ** 2))
            ok.append(bool(gs[0]["dung"]))
            rank.append(next(i + 1 for i, h in enumerate(gs) if h["dung"]))
            err.append(gs[0]["sai_m"])
        summary[name] = dict(dung=ok, hang=rank, sai=err)
        print("%-12s dung %d/8 | %s | hang %s | sai TV %.2f m" % (
            name, sum(ok), "".join("D" if x else "." for x in ok), rank, np.median(err)))
    (g.HERE / "ghep_d9_tom_tat.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
