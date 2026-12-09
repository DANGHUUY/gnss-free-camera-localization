"""Chấm theo QUY_TAC_TACH.md. Chỉ đọc JSON trong hai zip. Chạy: py -3.9 -B cham_tach.py"""
import json
import zipfile
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
CHAIN = ("day_du", "buoc2", "buoc3", "fp32_late", "p24_late")
LABEL = {"day_du": "35 manh, FP32", "buoc2": "+ chi manh toan canh", "buoc3": "+ bo ma hoa anh 2 khoi",
         "fp32_late": "+ nen token muon", "p24_late": "+ INT8 (de xuat)"}


def read(name, member):
    with zipfile.ZipFile(HERE / name) as z:
        return json.loads(z.read(member))


data = {n: read("ket_qua_lidar.zip", n + ".json") for n in ("day_du", "p24_late")}
data.update({n: read("ket_qua_tach.zip", n + ".json") for n in ("buoc2", "buoc3", "fp32_late")})
cpu = read("ket_qua_tach.zip", "fp32_late_cpu.json")
spec = read("ket_qua_lidar.zip", "chon.json")
for n in CHAIN:
    extra = " khoi patch %s, khoi anh %s" % (data[n].get("khoi_patch"), len(data[n].get("khoi_anh", []))) if "khoi_anh" in data[n] else ""
    print("%-10s %-4s dat %d loi %d manh %s%s" % (n, data[n]["device"], len(data[n]["rows"]), len(data[n]["loi"]),
                                                sorted({r["manh"] for r in data[n]["rows"].values()}), extra))

gpu_cpu = [np.abs(np.log(np.array(cpu["rows"][k]["z"]) / np.array(data["fp32_late"]["rows"][k]["z"]))).max()
           for k in cpu["rows"]]
print("fp32_late CPU so GPU (%d anh): lech do sau lon nhat %.3f%%" % (len(gpu_cpu), 100 * max(gpu_cpu)))

images = [a for a in spec["anh"] if all(a["key"] in data[n]["rows"] for n in CHAIN)]
scan = np.array([a["scan"] for a in images])
far = np.array([min(a["d_lidar"]) >= 15 for a in images])
err = {}
for n in CHAIN:
    e = []
    for a in images:
        x = np.log(np.array(data[n]["rows"][a["key"]]["z"]) / np.array(a["d_lidar"]))
        e.append(100 * float(np.sqrt(np.mean((x - x.mean()) ** 2))))
    err[n] = np.array(e)

rng = np.random.default_rng(20261208)
ids = sorted(set(scan))
picks = rng.integers(0, len(ids), (10000, len(ids)))


def interval(diff, mask):
    groups = [np.where((scan == s) & mask)[0] for s in ids]
    boot = []
    for row in picks:
        idx = np.concatenate([groups[i] for i in row])
        if len(idx):
            boot.append(diff[idx].mean())
    return np.percentile(boot, [2.5, 97.5])


for title, mask in (("TAT CA", np.ones(len(images), bool)), ("ca 3 diem >= 15 m", far)):
    print("\n== %s (n=%d)" % (title, mask.sum()))
    prev = None
    for n in CHAIN:
        e = err[n][mask]
        line = "  %-24s trung vi %6.2f | TB %6.2f" % (LABEL[n], np.median(e), e.mean())
        if prev:
            d = err[n] - err[prev]
            lo, hi = interval(d, mask)
            line += " | them: TB %+5.2f [%+5.2f; %+5.2f] trung vi cap %+5.2f %s" % (
                d[mask].mean(), lo, hi, np.median(d[mask]), "*" if lo > 0 or hi < 0 else "")
        print(line)
        prev = n
