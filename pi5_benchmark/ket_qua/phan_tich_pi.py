"""Đọc kết quả đo trên Pi 5 (07/12/2026), tính lại sai số vị trí từ độ sâu Pi với tọa độ ghim 2023."""
import json
import statistics as st
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PROC = HERE.parents[1]
RUN = HERE / "20261207_145437"
sys.path.insert(0, str(PROC / "bang_bat_dinh_gum"))
import run_gum_monte_carlo_v2 as v  # noqa: E402

v.init_worker()
pp = v.pp
trees, cams, _ = v.load_2023_catalog()
raw = json.loads((PROC / "goi_pnp_p3p" / "dau_vao" / "dau_vao.json").read_text(encoding="utf-8"))
items = v.prepare_items_2023(raw["bo"]["S3"], trees, cams)
CL = ["D6", "D9", "C3"]


def solve(it, z):
    return np.asarray(pp.w1(pp.bo_gt(it["ref"]), z)["xy"], float)


def err(it, xy):
    return float(np.linalg.norm(xy - np.asarray(it["target_xy"], float)))


def line(name, es):
    parts = []
    for c in CL:
        sub = [e for e, it in zip(es, items) if it["cluster"] == c]
        parts.append(f"{c} TB {np.mean(sub):5.2f}")
    return f"{name:22s} n={len(es)} TB {np.mean(es):5.2f} TV {np.median(es):5.2f} max {max(es):5.2f} | " + " | ".join(parts)


out = []


def say(text=""):
    print(text)
    out.append(text)


pi_z = {}
for var in ("p24_late", "p6_early"):
    rounds = [json.loads((RUN / f"{var}_vong{i}.json").read_text(encoding="utf-8")) for i in range(1, 6)]
    rows = [r for d in rounds for r in d["rows"]]
    assert len(rows) == 75 and not any(d["errors"] for d in rounds)
    by = {}
    for r in rows:
        by.setdefault(r["key"], []).append(r["z"])
    spread = max(float(np.max(np.ptp(np.array(z), axis=0) / np.mean(z, axis=0))) for z in by.values())
    pi_z[var] = {k: z[0] for k, z in by.items()}
    t = [r["inflight_s"] for r in rows]
    wall = [r["wall_s"] for r in rows]
    geo = [r["geometry_s"] for r in rows if r["geometry_s"] is not None]
    q = st.quantiles(t, n=4)
    say(f"== {var}")
    say(f"thời gian một ảnh: TV {st.median(t):.2f} s, 25-75% {q[0]:.2f}-{q[2]:.2f}, min-max {min(t):.2f}-{max(t):.2f}")
    say(f"trung vị từng vòng: {[round(st.median(r['inflight_s'] for r in d['rows']), 2) for d in rounds]}")
    say(f"đồng hồ quanh run_pipeline: TV {st.median(wall):.2f} s; giải hình học TV {1000 * st.median(geo):.0f} ms")
    say(f"RAM đỉnh {max(d['peak_rss_mib'] for d in rounds):.0f} MiB; nạp mô hình TV {st.median(d['nap_s'] for d in rounds):.0f} s")
    say(f"độ sâu giữa 5 vòng lệch tương đối tối đa: {spread:.1e}")

say()
say("== Sai số ngang (m), tọa độ ghim 2023, bộ giải W1")
pnp = [err(it, np.asarray(pp.pnp_h(pp.bo_gt(it["ref"]), roll_tu_do=False)["xy"], float)) for it in items]
say(line("PnP-H0", pnp))
full = [solve(it, it["nguon"]["day_du"]["z"]) for it in items]
say(line("W1 FP32 (Colab)", [err(it, p) for it, p in zip(items, full)]))
pos = {}
for var, ref_key in (("p24_late", "p24_late"), ("p6_early", "p6_early_de_xuat")):
    x86 = [solve(it, it["nguon"][ref_key]["z"]) for it in items]
    pi = [solve(it, pi_z[var][it["stem"]]) for it in items]
    pos[var] = (x86, pi)
    say(line(f"{var} Colab x86", [err(it, p) for it, p in zip(items, x86)]))
    say(line(f"{var} Pi 5", [err(it, p) for it, p in zip(items, pi)]))

say()
for var, (x86, pi) in pos.items():
    d = [float(np.linalg.norm(a - b)) for a, b in zip(pi, x86)]
    df = [float(np.linalg.norm(a - b)) for a, b in zip(pi, full)]
    say(f"{var}: vị trí Pi lệch Colab x86 TB {np.mean(d):.2f} TV {np.median(d):.2f} max {max(d):.2f} m; "
        f"lệch FP32 TB {np.mean(df):.2f} TV {np.median(df):.2f} max {max(df):.2f} m")
diff = [err(it, p) - e for it, p, e in zip(items, pos["p24_late"][1], pnp)]
say(f"24 muộn Pi trừ PnP-H0: TB {np.mean(diff):+.2f} TV {np.median(diff):+.2f} m")

say()
say("ảnh                  cụm  PnP-H0  FP32  24m-x86  24m-Pi  6k-Pi")
for i, it in enumerate(items):
    say(f"{it['stem']:20s} {it['cluster']}  {pnp[i]:6.2f} {err(it, full[i]):5.2f} {err(it, pos['p24_late'][0][i]):8.2f}"
        f" {err(it, pos['p24_late'][1][i]):7.2f} {err(it, pos['p6_early'][1][i]):6.2f}")
(HERE / "phan_tich_pi.txt").write_text("\n".join(out) + "\n", encoding="utf-8")
