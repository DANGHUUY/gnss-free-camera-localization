"""Chấm 8 ảnh Reno5 theo QUY_TAC_8_ANH.md (đã chốt trước khi mở kết quả)."""
import json
import sys
import zipfile
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PROC = HERE.parent
sys.path.insert(0, str(PROC / "bang_bat_dinh_gum"))
import run_gum_monte_carlo_v2 as v  # noqa: E402


def load_depth(zip_path):
    """Đọc độ sâu trong zip (chỉ đọc JSON, không giải nén, không chạy gì từ đó)."""
    with zipfile.ZipFile(zip_path) as z:
        name = [n for n in z.namelist() if n.endswith("_vong1.json")]
        assert len(name) == 1, z.namelist()
        return json.loads(z.read(name[0]).decode("utf-8"))


def items_from_configs():
    out = []
    for f in sorted((PROC / "COLAB_8_ANH" / "configs").glob("*.json")):
        c = json.loads(f.read_text(encoding="utf-8"))
        o = c["landmarks"][0]["gps"]

        def local(lat, lon):
            return [float(x) for x in v.enu(lat, lon, o[0], o[1])[:2]]

        gt = c["ground_truth_gps"]
        ref = {"H": c["camera_height_m"], "focal_px": c["camera_focal_px"], "image_size_wh": [4624, 3468],
               "landmarks": [{"id": m["id"], "gps": m["gps"], "pixel_uv": m["pixel"],
                              "enu_m": local(*m["gps"][:2]) + [0.0]} for m in c["landmarks"]]}
        stem = f.stem
        out.append({"stem": stem, "pos": 1 if "2026120717083" in stem or "20261207170825" in stem
                    or "20261207170829" in stem else 2,
                    "ref": ref, "target": np.array(local(gt["latitude"], gt["longitude"]))})
    return out


if __name__ == "__main__":
    v.init_worker()
    pp = v.pp
    data = load_depth(HERE / "ket_qua_colab" / "p24_late.zip")
    r0 = data["rows"][0]["result"]
    print("bien the %s | backend %s | torch %s | loi %s | so anh %d" % (
        data["variant"], data["backend"], data["torch"], data["errors"], len(data["rows"])))
    print("patch da tinh:", r0.get("computed_patch_ids"))
    z = {r["key"]: r["z"] for r in data["rows"]}
    items = items_from_configs()
    assert sorted(z) == sorted(it["stem"] for it in items)
    methods = {"De xuat": lambda d, s: pp.w1(d, z[s]), "PnP-H0": lambda d, s: pp.pnp_h(d, roll_tu_do=False),
               "PnP-Hr": lambda d, s: pp.pnp_h(d, roll_tu_do=True), "W1 hang": lambda d, s: pp.w1(d, [1.0, 1.0, 1.0])}
    rows = []
    for it in items:
        row = {"stem": it["stem"], "pos": it["pos"], "z": z[it["stem"]]}
        for name, fn in methods.items():
            res = fn(pp.bo_gt(it["ref"]), it["stem"])
            row[name] = float(np.linalg.norm(np.asarray(res["xy"]) - it["target"]))
            if name in ("De xuat", "PnP-Hr"):
                row[name + " roll"] = float(res.get("roll_deg", 0.0))
        rows.append(row)
        print("%s vt%d | " % (it["stem"][-6:], it["pos"]) + " | ".join("%s %.2f" % (n, row[n]) for n in methods)
              + " | roll W1 %.1f, Hr %.1f" % (row["De xuat roll"], row["PnP-Hr roll"]))
    for label, sel in (("vi tri 1", [r for r in rows if r["pos"] == 1]), ("vi tri 2", [r for r in rows if r["pos"] == 2]),
                       ("ca 8", rows)):
        print(label, len(sel), "| " + " | ".join("%s TB %.2f TV %.2f max %.2f" % (
            n, np.mean([r[n] for r in sel]), np.median([r[n] for r in sel]), max(r[n] for r in sel)) for n in methods))
    (HERE / "ket_qua_8_anh.json").write_text(json.dumps(rows, indent=1), encoding="utf-8")
