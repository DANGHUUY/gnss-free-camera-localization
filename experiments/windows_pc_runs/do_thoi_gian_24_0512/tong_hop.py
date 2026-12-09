# -*- coding: utf-8 -*-
"""Tong hop do lap theo QUY_TAC.md. Nhe. Chay: py -3.9 -B tong_hop.py"""
import io, json, re, sys, zipfile
from pathlib import Path
import numpy as np

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
HERE = Path(__file__).resolve().parent
G = HERE.parents[2]
PI = json.loads((G / "V7_Plus2_RaspberryPi5" / "results" / "20261126_122739_691933" / "tung_anh.json").read_text(encoding="utf-8"))
pi6 = np.array([x["inflight_s"] for x in PI], float)
dong, ra = [], {}


def in_(s=""):
    dong.append(s); print(s)


def tk(v):
    v = np.array(v, float)
    return dict(n=len(v), tv=float(np.median(v)), tb=float(v.mean()), p25=float(np.percentile(v, 25)),
                p75=float(np.percentile(v, 75)), min=float(v.min()), max=float(v.max()))


def fm(t):
    return f"n={t['n']:3d}  TV {t['tv']:.2f}  TB {t['tb']:.2f}  25-75% {t['p25']:.2f}-{t['p75']:.2f}  min-max {t['min']:.2f}-{t['max']:.2f}"


Z = {}
tat = {"p6_early": [], "p24_late": []}
phien = sorted(p for p in HERE.glob("ket_qua_*") if (p / "do.zip").exists())
for p in phien:
    with zipfile.ZipFile(p / "do.zip") as z:
        d = {n.split("/")[-1]: z.read(n).decode("utf-8") for n in z.namelist() if n.endswith(".json")}
    may = json.loads(d.pop("may.json"))
    cpu = re.search(r"Model name:\s*(.+)", may["lscpu"])
    in_(f"== {p.name}: {cpu.group(1).strip() if cpu else '?'}; {may['cpu_count']} CPU ao; {may['mem']}")
    s = {}
    for b in ("p6_early", "p24_late"):
        js = [json.loads(d[f"{b}_{v}.json"]) for v in range(5)]
        assert not any(j["errors"] for j in js), [j["errors"] for j in js]
        rows = [r for j in js for r in j["rows"]]
        s[b] = dict(inflight=tk([r["inflight_s"] for r in rows]), wall=tk([r["wall_s"] for r in rows]),
                    geometry=tk([r["geometry_s"] for r in rows]), nap=[j["nap_s"] for j in js],
                    rss=[j["peak_rss_mib"] for j in js], theo_vong=[float(np.median([r["inflight_s"] for r in j["rows"]])) for j in js])
        tat[b] += [r["inflight_s"] for r in rows]
        for j in js:
            for r in j["rows"]:
                Z.setdefault((b, r["key"]), []).append((p.name, j["vong"], r["z"]))
        in_(f"  {b:9s} mot anh  {fm(s[b]['inflight'])}")
        in_(f"            dong ho  {fm(s[b]['wall'])}")
        in_(f"            trung vi tung vong {['%.2f' % x for x in s[b]['theo_vong']]}; nap mo hinh {min(s[b]['nap']):.1f}-{max(s[b]['nap']):.1f} s; RSS dinh {min(s[b]['rss']):.0f}-{max(s[b]['rss']):.0f} MiB")
        in_(f"            giai hinh hoc TV {s[b]['geometry']['tv'] * 1000:.0f} ms")
    s["ty_so"] = s["p24_late"]["inflight"]["tv"] / s["p6_early"]["inflight"]["tv"]
    in_(f"  ty so trung vi 24/6: {s['ty_so']:.2f}")
    ra[p.name] = s

in_()
t6 = tk(pi6)
in_(f"Pi 5, 6 khoi, do that 26/11: {fm(t6)}")
ty = [ra[p.name]["ty_so"] for p in phien]
in_(f"UOC TINH Pi 5 ban 24 khoi (TV Pi 6 khoi x ty so): " + ", ".join(f"{t6['tv'] * x:.2f} s" for x in ty))
for b in tat:
    in_(f"Gop {len(phien)} phien, {b}: {fm(tk(tat[b]))}")

in_()
for b in ("p6_early", "p24_late"):
    trong, giua = [], []
    for (bb, k), v in Z.items():
        if bb != b:
            continue
        for ten in {x[0] for x in v}:
            a = np.array([x[2] for x in v if x[0] == ten])
            trong.append(float(np.max(np.abs(a / a[0] - 1))))
        dau = {ten: np.array(next(x[2] for x in v if x[0] == ten)) for ten in sorted({x[0] for x in v})}
        a = list(dau.values())
        if len(a) > 1:
            lg = np.log(a[1] / a[0])
            giua.append((float(np.max(np.abs(a[1] / a[0] - 1))), float(np.max(np.abs(lg - lg.mean())))))
    in_(f"Do sau {b}: lech tuong doi lon nhat giua cac vong trong mot phien {max(trong):.2e}")
    if giua:
        in_(f"            giua hai phien: gia tri lech max {max(x[0] for x in giua):.2e}; ty le giua cac moc lech max {max(x[1] for x in giua):.2e}")
(HERE / "tom_tat.txt").write_text("\n".join(dong), encoding="utf-8")
(HERE / "tom_tat.json").write_text(json.dumps(ra, ensure_ascii=False, indent=1), encoding="utf-8")
