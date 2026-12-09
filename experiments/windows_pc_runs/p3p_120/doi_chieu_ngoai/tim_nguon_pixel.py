# -*- coding: utf-8 -*-
"""Tim cac tep JSON trong du an chua pixel cua ta va pixel cua tep ngoai (7 anh d6 khac nhau)."""
import json, os
from pathlib import Path
ROOT = Path(__file__).resolve().parents[4]
CAP = {  # anh: (pixel ta, pixel ngoai)
    "d6 (9)": ((818, 2173), (821, 2195)), "d6 (8)": ((582, 1991), (583, 2003)), "d6 (7)": ((175, 2048), (176, 2074)),
    "d6 (6)": ((326, 2292), (328, 2314)), "d6 (5)": ((6585, 3951), (6584, 4004)), "d6 (3)": ((685, 4040), (686, 4096)),
    "d6 (2)": ((7760, 4330), (7835, 4347.5))}
def duyet(o):
    if isinstance(o, dict):
        if "u" in o and "v" in o: yield o["u"], o["v"]
        for v in o.values(): yield from duyet(v)
    elif isinstance(o, list):
        if len(o) == 2 and all(isinstance(x, (int, float)) for x in o): yield o[0], o[1]
        for v in o: yield from duyet(v)
kq = {}
for d, ds, fs in os.walk(ROOT):
    for f in fs:
        if not f.lower().endswith(".json"): continue
        p = Path(d) / f
        try:
            if p.stat().st_size > 400_000: continue
            o = json.loads(p.read_text(encoding="utf-8-sig"))
        except Exception: continue
        co = {(round(float(u), 1), round(float(v), 1)) for u, v in duyet(o)}
        for n, (ta, ng) in CAP.items():
            for ben, q in (("ta", ta), ("ngoai", ng)):
                if (float(q[0]), float(q[1])) in co: kq.setdefault((n, ben), []).append((p.stat().st_mtime, str(p.relative_to(ROOT))))
import time
for n in CAP:
    for ben in ("ta", "ngoai"):
        l = sorted(kq.get((n, ben), []))
        print("== %s [%s] %d tep" % (n, ben, len(l)))
        uu = [x for x in l if any(s in x[1] for s in ("V7_Plus2_15", "soat_moc", "data\\", "ba_moc", "configs"))]
        for t, s in (uu or l)[:6] : print("   ", time.strftime("%d/%m %H:%M", time.localtime(t)), s)
        if len(uu) > 6: print("    ... moi nhat:", time.strftime("%d/%m %H:%M", time.localtime(uu[-1][0])), uu[-1][1])
