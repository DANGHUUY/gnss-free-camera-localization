"""Soát kết quả nhận cây 0/8: phép gán nào thắng, phép gán đúng đứng đâu."""
import json
from pathlib import Path

import cham_8_anh as c

HERE = Path(__file__).resolve().parent
data = json.loads((HERE / "ghep_moc_gia_thuyet.json").read_text(encoding="utf-8"))
trees = c.v.load_2023_catalog()[0]
names = sorted(n for n in trees if not n.startswith("C3_"))
for a in data:
    gs = a["gia_thuyet"]
    right = [g for g in gs if g["dung"]][0]
    print("%s | DUNG %s e_px %.3f eD24 %.3f eDlt %.3f sai %.2f m" % (
        a["key"][-6:], [names[j] for j in right["gan"]], right["e_px"], right["eD"]["p24_late"], right["eD"]["ly_tuong"],
        right["sai_m"]))
    for label, src in (("G", None), ("G+24muon", "p24_late"), ("G+ly_tuong", "ly_tuong")):
        w = min(gs, key=lambda g: g["e_px"] ** 2 + (0 if src is None else (g["eD"][src] / 0.10) ** 2))
        print("     %-11s thang %s e_px %.3f eD %s sai %.1f m, cu ly %s" % (
            label, [names[j] for j in w["gan"]], w["e_px"], "-" if src is None else "%.3f" % w["eD"][src], w["sai_m"],
            [round(x) for x in w["r_du"]]))
