"""Nhận đúng cây trên 8 ảnh mới theo QUY_TAC_GHEP_8_ANH.md (dùng lại hàm lam_anh của H2)."""
import ctypes
import json
import math
import sys
import time
from ctypes import wintypes
from multiprocessing import Pool
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
sys.path.insert(0, str(ROOT / "tmp" / "do_sai_so_do_sau" / "huong_1_4"))
import h2_ghep_moc as h2  # noqa: E402


def low_priority():
    k = ctypes.windll.kernel32
    k.GetCurrentProcess.restype = wintypes.HANDLE
    k.SetPriorityClass.argtypes = [wintypes.HANDLE, wintypes.DWORD]
    k.SetPriorityClass(k.GetCurrentProcess(), 0x4000)  # BELOW_NORMAL, tiến trình con kế thừa


def jobs():
    import cham_8_anh as c
    from mo_w1 import ideal_z

    late = {r["key"]: r["z"] for r in c.load_depth(HERE / "ket_qua_colab" / "p24_late.zip")["rows"]}
    full = {r["key"]: r["z"] for r in c.load_depth(HERE / "ket_qua_colab" / "day_du.zip")["rows"]}
    trees = c.v.load_2023_catalog()[0]
    names = sorted(n for n in trees if not n.startswith("C3_"))
    out = []
    for it in c.items_from_configs():
        ref = dict(it["ref"], gt_xy=[float(x) for x in it["target"]])
        o = ref["landmarks"][0]["gps"]
        cay = [(n, [float(x) for x in c.v.enu(*trees[n]["gps_2023"], o[0], o[1])[:2]] + [0.0]) for n in names]
        idx = []
        for m in ref["landmarks"]:
            ds = [math.dist(m["enu_m"][:2], t[1][:2]) for t in cay]
            j = int(np.argmin(ds))
            assert ds[j] < 0.5, (it["stem"], m["id"], ds[j])
            idx.append(j)
        z = {"day_du": full[it["stem"]], "p24_late": late[it["stem"]], "hang_so": [1.0, 1.0, 1.0],
             "ly_tuong": ideal_z(ref, it["target"])}
        e = dict(key=it["stem"], ref=ref, nguon={k: {"z": q} for k, q in z.items()},
                 _dung_idx=idx, _them=[], _khu="10 cay 2023")
        out.append((e, cay, {}))
    return out


def main():
    low_priority()
    todo = jobs()
    print("so cay trong ban do:", len(todo[0][1]), "| so anh:", len(todo), flush=True)
    t0 = time.time()
    done = []
    with Pool(3) as p:
        for r in p.imap(h2.lam_anh, todo):
            done.append(r)
            print("xong %s (%d gia thuyet), %.0f s" % (r["key"], len(r["gia_thuyet"]), time.time() - t0), flush=True)
    (HERE / "ghep_moc_gia_thuyet.json").write_text(json.dumps(done), encoding="utf-8")
    scores = {"G": None, "G+24muon": "p24_late", "G+FP32": "day_du", "G+hang": "hang_so", "G+ly_tuong": "ly_tuong"}
    summary = {}
    for name, src in scores.items():
        ok, rank, err = [], [], []
        for a in done:
            gs = sorted(a["gia_thuyet"], key=lambda g: g["e_px"] ** 2 + (0 if src is None else (g["eD"][src] / 0.10) ** 2))
            ok.append(bool(gs[0]["dung"]))
            rank.append(next((i + 1 for i, g in enumerate(gs) if g["dung"]), None))
            err.append(gs[0]["sai_m"])
        summary[name] = dict(dung=ok, hang=rank, sai=err)
        print("%-12s dung %d/8 | %s | hang %s | sai TV %.2f m" % (
            name, sum(ok), "".join("D" if x else "." for x in ok), rank, np.median(err)))
    (HERE / "ghep_moc_tom_tat.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
