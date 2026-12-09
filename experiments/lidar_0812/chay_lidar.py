"""Chạy trên Colab: tỷ lệ độ sâu trên DIODE outdoor (validation) theo QUY_TAC_LIDAR.md.

  python chay_lidar.py chuan_bi            : tải DIODE và trọng số, chọn ảnh/điểm, kiểm loại độ sâu
  python chay_lidar.py chay BAN [--cpu] [--so N] [--moi-scan K]
"""
import argparse
import hashlib
import json
import math
import os
import subprocess
import sys
import tarfile
import time
import urllib.request
import warnings
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
GOI = HERE / "goi"
DATA = Path("/content/diode")
CK = Path("/content/trong_so/checkpoint/depth_pro.pt")
OUT = HERE / "ket_qua"
URL = "http://diode-dataset.s3.amazonaws.com/val.tar.gz"
MD5 = "5c895d09201b88973c8fe4552a67dd85"
FX, FY, CX, CY = 886.81, 927.06, 512.0, 384.0
W, H = 1024, 768
SEED = 20261208


def digest(path, name):
    h = hashlib.new(name)
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(8 * 1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def fetch(url, path):
    if not path.is_file():
        print("tai", url, flush=True)
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(".part")
        urllib.request.urlretrieve(url, tmp)
        tmp.replace(path)


def load(png):
    d = np.load(png.with_name(png.stem + "_depth.npy")).squeeze().astype(np.float64)
    m = np.load(png.with_name(png.stem + "_depth_mask.npy")).squeeze() > 0
    return d, m & (d > 0)


def pick_points(d, m, rng):
    def candidate(third):
        u = int(rng.integers(third * W // 3 + 3, (third + 1) * W // 3 - 3))
        v = int(rng.integers(int(0.2 * H), int(0.9 * H)))
        win_m = m[v - 3:v + 4, u - 3:u + 4]
        if not win_m.all():
            return None
        win = d[v - 3:v + 4, u - 3:u + 4]
        med = float(np.median(win))
        if med < 5.0 or (win.max() - win.min()) / med > 0.05:
            return None
        return (u, v, med)

    pools = [[], [], []]
    for _ in range(3000):
        for k in range(3):
            c = candidate(k)
            if c:
                pools[k].append(c)
        if all(pools):
            trio = [pools[k][int(rng.integers(len(pools[k])))] for k in range(3)]
            depth = [t[2] for t in trio]
            if max(depth) / min(depth) >= 1.2:
                return trio
    return None


def norm_ray(u, v):
    return np.sqrt(1 + ((u - CX) / FX) ** 2 + ((v - CY) / FY) ** 2)


def depth_kind(pngs, rng):
    """Cửa sổ phẳng: 1/z tuyến tính theo (x, y). So hai giả thuyết z = d và z = d / |tia|."""
    wins, z_wins = [], 0
    for png in pngs:
        d, m = load(png)
        for _ in range(60):
            u0 = int(rng.integers(0, W - 160))
            v0 = int(rng.integers(0, H - 160))
            sl = (slice(v0, v0 + 160, 4), slice(u0, u0 + 160, 4))
            if m[sl].mean() < 0.98:
                continue
            vv, uu = np.mgrid[v0:v0 + 160:4, u0:u0 + 160:4]
            keep = m[sl]
            x, y = (uu[keep] - CX) / FX, (vv[keep] - CY) / FY
            dd = d[sl][keep]
            res = []
            for z in (dd, dd / np.sqrt(1 + x ** 2 + y ** 2)):
                a = np.stack([x, y, np.ones_like(x)], 1)
                q = 1.0 / z
                coef = np.linalg.lstsq(a, q, rcond=None)[0]
                res.append(float(np.median(np.abs(a @ coef - q) / q)))
            if min(res) < 0.003:
                wins.append(res)
                z_wins += res[0] < res[1]
    n = len(wins)
    share = z_wins / n if n else float("nan")
    kind = "z" if share >= 0.7 else "tia" if share <= 0.3 else "khong_ro"
    med = np.median(np.array(wins), axis=0).tolist() if n else None
    return {"loai": kind, "so_cua_so_phang": n, "ty_le_z_thang": share, "sai_khop_tv_z_tia": med}


def prepare():
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "timm", "pillow-heif"], check=True)
    OUT.mkdir(exist_ok=True)
    want = json.loads((GOI / "input_manifest.json").read_text(encoding="utf-8"))
    assert digest(GOI / "google_colab_v3.py", "sha256") == want["source_sha256"], "ma suy luan khac ban da dung"
    fetch("https://ml-site.cdn-apple.com/models/depth-pro/depth_pro.pt", CK)
    assert digest(CK, "sha256") == want["checkpoint_sha256"], "trong so lech SHA-256"
    tar = DATA / "val.tar.gz"
    if not (DATA / "val" / "outdoor").is_dir():
        fetch(URL, tar)
        got = digest(tar, "md5")
        assert got == MD5, "MD5 DIODE lech: " + got
        with tarfile.open(tar) as t:
            members = [x for x in t.getmembers() if "outdoor" in x.name and ".." not in x.name
                       and not x.name.startswith("/") and (x.isfile() or x.isdir())]
            t.extractall(DATA, members=members)
        tar.unlink()
    root = next(p for p in DATA.rglob("outdoor") if p.is_dir())
    scans = sorted(p for p in root.glob("scene_*/scan_*") if p.is_dir())
    rng = np.random.default_rng(SEED)
    chosen, info = [], []
    for scan in scans:
        pngs = sorted(scan.glob("*.png"))
        got = 0
        for i in rng.permutation(len(pngs)):
            if got == 10:
                break
            png = pngs[int(i)]
            d, m = load(png)
            trio = pick_points(d, m, rng)
            if trio:
                chosen.append({"scan": scan.parent.name + "/" + scan.name, "thu_tu": got, "key": png.stem,
                               "png": str(png), "diem": [[t[0], t[1]] for t in trio], "d_lidar": [t[2] for t in trio]})
                got += 1
        info.append({"scan": scan.name, "so_anh": len(pngs), "lay": got})
    kind = depth_kind([Path(c["png"]) for c in chosen[::3]], np.random.default_rng(SEED + 1))
    spec = {"so_scan": len(scans), "scan": info, "loai_do_sau": kind, "anh": chosen}
    (OUT / "chon.json").write_text(json.dumps(spec, indent=1), encoding="utf-8")
    print("scan:", len(scans), "| anh chon:", len(chosen), "| tong anh:", sum(i["so_anh"] for i in info))
    print("loai do sau:", kind)


def run(ban, cpu, limit, per_scan):
    sys.path.insert(0, str(GOI))
    import torch
    import do_pi
    import google_colab_v3 as core
    use_gpu = ban == "day_du" and not cpu
    threads = os.cpu_count()
    torch.set_num_threads(threads)
    patch, roi = do_pi.VARIANTS[ban]
    opts = do_pi.OPTS.get(ban, {})
    image_blocks = opts.get("image", do_pi.IMAGE_BLOCKS)
    int8 = not opts.get("fp32")
    runner = core.DepthRunner(
        "depth_pro", checkpoint=str(CK), depth_pro_repo=str(GOI / "ml-depth-pro"),
        device="cuda" if use_gpu else "cpu", threads=threads,
        patch_batch=8, skip_fov=True, patch_mlp_precision="int8" if int8 else "fp32", quant_backend="x86",
        int8_mlp_scope="fc1", patch_execution="selected",
        extra_int8="patch_qkv_proj_image_fc1" if int8 else "none",
        patch_fc2_int8_blocks=list(range(24)) if int8 else [], int8_fc2_chunk_rows=64 if int8 else 0,
        image_int8_projections=("qkv", "proj", "fc2") if int8 else (),
        patch_policy=opts.get("policy", {"mode": "cover", "k0": 0, "k1": 0}),
        patch_skip_blocks=[i for i in range(24) if i not in patch],
        image_skip_blocks=[i for i in range(24) if i not in image_blocks],
        roi_token_prune=roi is not None, roi_prune_start_block=(roi or (1, 0))[0], roi_prune_halo=(roi or (1, 0))[1],
        low_memory_weights=False,
        f_opts={"chunk_pool": threads, "roi_global": True, "lean_io": True, "decode_max_dim": 768})
    spec = json.loads((OUT / "chon.json").read_text(encoding="utf-8"))
    images = [a for a in spec["anh"] if not per_scan or a["thu_tu"] < per_scan][:limit or None]
    path = OUT / (ban + ".json")
    out = json.loads(path.read_text()) if path.is_file() else {
        "ban": ban, "device": "cuda" if use_gpu else "cpu", "torch": torch.__version__, "rows": {}, "loi": {}}
    for i, a in enumerate(images):
        if a["key"] in out["rows"]:
            continue
        t = time.time()
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                _, z, info = runner.predict(Path(a["png"]), [tuple(p) for p in a["diem"]], (W, H), {}, FX)
            out["rows"][a["key"]] = {"z": [float(x) for x in z], "s": time.time() - t,
                                     "manh": info["depth_pro_pyramid_patches_computed"]}
        except Exception as exc:
            import traceback
            traceback.print_exc()
            out["loi"][a["key"]] = repr(exc)
            if len(out["loi"]) >= 3 and not out["rows"]:
                raise SystemExit("loi lien tiep, dung")
        path.write_text(json.dumps(out), encoding="utf-8")
        if i % 5 == 0:
            print("%s %d/%d  %.1f s  manh=%s" % (ban, i + 1, len(images), time.time() - t,
                                                 out["rows"].get(a["key"], {}).get("manh")), flush=True)
    print(ban, "XONG: dat", len(out["rows"]), "loi", len(out["loi"]), flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("viec", choices=["chuan_bi", "chay"])
    ap.add_argument("ban", nargs="?")
    ap.add_argument("--cpu", action="store_true")
    ap.add_argument("--so", type=int, default=0)
    ap.add_argument("--moi-scan", type=int, default=0)
    args = ap.parse_args()
    if args.viec == "chuan_bi":
        prepare()
    else:
        run(args.ban, args.cpu, args.so, args.moi_scan)
