"""HẬU NGHIỆM: chấm lại trên bản đồ như H2 gốc (danh mục 7 cây của một khu + cây còn thiếu), từ giả thuyết đã lưu."""
import json
import math
from pathlib import Path

import numpy as np

import cham_8_anh as c

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
data = json.loads((HERE / "ghep_moc_gia_thuyet.json").read_text(encoding="utf-8"))
trees = c.v.load_2023_catalog()[0]
names = sorted(n for n in trees if not n.startswith("C3_"))
DM = {"d6": ROOT / "data" / "d6 json" / "d6 đánh dấu theo id cây" / "danh_muc_7_cay.json",
      "d9": ROOT / "data" / "d6 json" / "d9 đánh dấu theo id cây_v2" / "danh_muc_7_cay_d9.json"}
for area, path in DM.items():
    keep, miss = set(), []
    for t in json.loads(path.read_text(encoding="utf-8"))["trees"]:
        ds = {n: float(np.linalg.norm(c.v.enu(*trees[n]["gps_2023"], t["gps"][0], t["gps"][1])[:2])) for n in names}
        n = min(ds, key=ds.get)
        if ds[n] < 4.0:
            keep.add(n)
        else:
            miss.append((t["id"], n, round(ds[n], 1)))
    added = sorted({"D9_B", "D9_C", "D6_1"} - keep)
    keep |= set(added)
    print("\nBan do khu %s: %s (them %s; khong khop %s)" % (area, sorted(keep), added, miss))
    for label, src in (("G", None), ("G+24muon", "p24_late"), ("G+FP32", "day_du"), ("G+hang", "hang_so"),
                       ("G+ly_tuong", "ly_tuong")):
        ok, rank = [], []
        for a in data:
            gs = [g for g in a["gia_thuyet"] if all(names[j] in keep for j in g["gan"])]
            gs.sort(key=lambda g: g["e_px"] ** 2 + (0 if src is None else (g["eD"][src] / 0.10) ** 2))
            ok.append(bool(gs[0]["dung"]))
            rank.append(next(i + 1 for i, g in enumerate(gs) if g["dung"]))
        print("  %-11s dung %d/8 %s | hang %s" % (label, sum(ok), "".join("D" if x else "." for x in ok), rank))
