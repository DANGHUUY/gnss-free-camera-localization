# -*- coding: utf-8 -*-
"""Cac bo cau hinh 15 anh dung nhan nao cho 7 anh d6 khac nhau; va nhan v2 (29/11) o dau."""
import json
from pathlib import Path
R = Path(__file__).resolve().parents[4]
def duyet(o):
    if isinstance(o, dict):
        if "u" in o and "v" in o: yield float(o["u"]), float(o["v"])
        for v in o.values(): yield from duyet(v)
    elif isinstance(o, list):
        if len(o) == 2 and all(isinstance(x, (int, float)) for x in o): yield float(o[0]), float(o[1])
        for v in o: yield from duyet(v)
CAP = [("d6(9)", (818, 2173), (821, 2195)), ("d6(8)", (582, 1991), (583, 2003)), ("d6(7)", (175, 2048), (176, 2074)),
       ("d6(6)", (326, 2292), (328, 2314)), ("d6(5)", (6585, 3951), (6584, 4004)), ("d6(3)", (685, 4040), (686, 4096)),
       ("d6(2) cu", (7760, 4330), (7835, 4347.5)), ("d6(2) v2", (7815, 4325), (7835, 4347.5))]
thu = [R / "V7_Plus2_15_ANH_HAI_BO" / "configs" / s for s in ("theo_anh", "toi_uu")]
thu += [p for p in (R / "data").iterdir() if p.is_dir() and p.name.startswith("d6") and p.name.endswith("_v2")]
for t in thu:
    dem = {}
    for p in sorted(t.rglob("*.json")):
        try: s = set(duyet(json.loads(p.read_text(encoding="utf-8-sig"))))
        except Exception: continue
        for n, ta, ng in CAP:
            if tuple(map(float, ta)) in s: dem.setdefault(n, [0, 0])[0] += 1
            if tuple(map(float, ng)) in s: dem.setdefault(n, [0, 0])[1] += 1
    print(t.relative_to(R), " ".join("%s: ta=%d ngoai=%d |" % (n, a, b) for n, (a, b) in dem.items()))
