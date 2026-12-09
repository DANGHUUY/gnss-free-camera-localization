"""Chạy trên Colab: các bước trung gian theo QUY_TAC_TACH.md. python chay_tach.py BAN [--cpu --so N]"""
import argparse
import json
import os
import sys
import time
import warnings
from pathlib import Path

import chay_lidar as L

P24 = list(range(24))
STEPS = {  # (bo ma hoa anh giu khoi nao, nen token)
    "buoc2": (P24, None),
    "buoc3": ([0, 23], None),
    "fp32_late": ([0, 23], (18, 2)),
}

ap = argparse.ArgumentParser()
ap.add_argument("ban", choices=list(STEPS))
ap.add_argument("--cpu", action="store_true")
ap.add_argument("--so", type=int, default=0)
args = ap.parse_args()

sys.path.insert(0, str(L.GOI))
import torch  # noqa: E402
import google_colab_v3 as core  # noqa: E402

image_blocks, roi = STEPS[args.ban]
threads = os.cpu_count()
torch.set_num_threads(threads)
runner = core.DepthRunner(
    "depth_pro", checkpoint=str(L.CK), depth_pro_repo=str(L.GOI / "ml-depth-pro"),
    device="cpu" if args.cpu else "cuda", threads=threads,
    patch_batch=8, skip_fov=True, patch_mlp_precision="fp32", quant_backend="x86",
    int8_mlp_scope="fc1", patch_execution="selected", extra_int8="none",
    patch_fc2_int8_blocks=[], int8_fc2_chunk_rows=0, image_int8_projections=(),
    patch_policy={"mode": "cover", "k0": 0, "k1": 0}, patch_skip_blocks=[],
    image_skip_blocks=[i for i in range(24) if i not in image_blocks],
    roi_token_prune=roi is not None, roi_prune_start_block=(roi or (1, 0))[0], roi_prune_halo=(roi or (1, 0))[1],
    low_memory_weights=False,
    f_opts={"chunk_pool": threads, "roi_global": True, "lean_io": True, "decode_max_dim": 768})

spec = json.loads((L.OUT / "chon.json").read_text(encoding="utf-8"))
images = spec["anh"][:args.so or None]
path = L.OUT / (args.ban + ("_cpu" if args.cpu else "") + ".json")
out = {"ban": args.ban, "device": "cpu" if args.cpu else "cuda", "torch": torch.__version__, "rows": {}, "loi": {}}
for i, a in enumerate(images):
    t = time.time()
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            _, z, info = runner.predict(Path(a["png"]), [tuple(p) for p in a["diem"]], (L.W, L.H), {}, L.FX)
        out["rows"][a["key"]] = {"z": [float(x) for x in z], "manh": info["depth_pro_pyramid_patches_computed"]}
    except Exception as exc:
        import traceback
        traceback.print_exc()
        out["loi"][a["key"]] = repr(exc)
        if len(out["loi"]) >= 3 and not out["rows"]:
            raise SystemExit("loi lien tiep, dung")
    if i == 0:
        kept = [[j for j, b in enumerate(enc.blocks) if not isinstance(b, torch.nn.Identity)]
                for enc in (runner.model.encoder.patch_encoder, runner.model.encoder.image_encoder)]
        out["khoi_patch"], out["khoi_anh"] = len(kept[0]), kept[1]
        print("khoi patch", len(kept[0]), "| khoi anh", len(kept[1]), "| manh", info["depth_pro_pyramid_patches_computed"])
        assert kept == [P24, image_blocks]
    path.write_text(json.dumps(out), encoding="utf-8")
    if i % 20 == 0:
        print("%s %d/%d  %.1f s" % (args.ban, i + 1, len(images), time.time() - t), flush=True)
print(args.ban, "XONG: dat", len(out["rows"]), "loi", len(out["loi"]), flush=True)
