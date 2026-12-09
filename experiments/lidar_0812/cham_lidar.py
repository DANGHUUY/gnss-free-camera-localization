"""Chấm theo QUY_TAC_LIDAR.md. Chỉ đọc JSON trong ket_qua_lidar.zip. Chạy: py -3.9 -B cham_lidar.py"""
import json
import zipfile
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SEED = 20261208
NAMES = ("day_du", "p24_late", "p6_early", "hang")
with zipfile.ZipFile(HERE / "ket_qua_lidar.zip") as z:
    data = {n: json.loads(z.read(n + ".json")) for n in NAMES[:3]}
    spec = json.loads(z.read("chon.json"))
print("loai do sau:", spec["loai_do_sau"])
assert spec["loai_do_sau"]["loai"] == "z"

for n in NAMES[:3]:
    print("%-9s %s  dat %d  loi %d" % (n, data[n]["device"], len(data[n]["rows"]), len(data[n]["loi"])))

images = [a for a in spec["anh"] if all(a["key"] in data[n]["rows"] for n in NAMES[:3])]
scan = np.array([a["scan"] for a in images])
err = {n: [] for n in NAMES}
for a in images:
    truth = np.array(a["d_lidar"])
    for n in NAMES:
        q = np.ones(3) if n == "hang" else np.array(data[n]["rows"][a["key"]]["z"])
        x = np.log(q / truth)
        err[n].append(100 * float(np.sqrt(np.mean((x - x.mean()) ** 2))))
err = {n: np.array(v) for n, v in err.items()}
far = np.array([min(a["d_lidar"]) >= 15 for a in images])
depth = np.array([a["d_lidar"] for a in images])
print("n = %d anh, %d luot quet; cu ly diem: trung vi %.1f m, khoang %.1f - %.1f m; anh co ca 3 diem >= 15 m: %d" % (
    len(images), len(set(scan)), np.median(depth), depth.min(), depth.max(), far.sum()))

for label, mask in (("TAT CA", np.ones(len(images), bool)), ("ca 3 diem >= 15 m", far)):
    if not mask.sum():
        continue
    print("\n== %s (n=%d): sai so ty le, %%" % (label, mask.sum()))
    for n in NAMES:
        e = err[n][mask]
        print("  %-9s trung vi %6.2f | TB %6.2f | tot hon hang %d/%d" % (
            n, np.median(e), e.mean(), int((e < err["hang"][mask]).sum()), len(e)))

rng = np.random.default_rng(SEED)
ids = sorted(set(scan))
groups = [np.where(scan == s)[0] for s in ids]
picks = rng.integers(0, len(ids), (10000, len(ids)))
print("\n== Hieu theo cap (diem phan tram), khoang 95%% lay lai mau theo luot quet")
ci = {}
for a, b in (("day_du", "hang"), ("p24_late", "hang"), ("p6_early", "hang"), ("p24_late", "day_du")):
    d = err[a] - err[b]
    boot = np.array([d[np.concatenate([groups[i] for i in row])].mean() for row in picks])
    lo, hi = np.percentile(boot, [2.5, 97.5])
    ci[(a, b)] = (lo, hi)
    print("  %-9s - %-7s TB %+6.2f [%+6.2f; %+6.2f] | trung vi %+6.2f" % (a, b, d.mean(), lo, hi, np.median(d)))

ratio = np.median(err["p24_late"]) / np.median(err["day_du"])
print("\nA (DIODE phan biet duoc):", "DAT" if ci[("day_du", "hang")][1] < 0 else "KHONG DAT")
print("B (de xuat giu ty le):", "DAT" if ci[("p24_late", "hang")][1] < 0 and ratio <= 1.5 else "KHONG DAT",
      "| tot hon hang: %s | trung vi de xuat / FP32 = %.2f (nguong 1,5)" % (ci[("p24_late", "hang")][1] < 0, ratio))
print("C (6 khoi mat ty le):", "DAT" if ci[("p6_early", "hang")][1] >= 0 else "KHONG DAT")

print("\n== theo luot quet (trung vi, %): scan | n | day_du | p24_late | p6_early | hang | cu ly TV (m)")
for s, g in zip(ids, groups):
    print("  %-24s %2d  %6.2f %6.2f %6.2f %6.2f  %5.1f" % (
        s, len(g), *[np.median(err[n][g]) for n in NAMES], np.median(depth[g])))
