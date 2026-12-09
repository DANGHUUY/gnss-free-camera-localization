# GNSS-free camera localization from a single image using low-cost monocular depth estimation

Code and data for the manuscript with the same title (in preparation).

The method estimates the horizontal position of a camera from **one photograph**, **three hand-marked landmarks** with known coordinates (trees) and a **known camera height**, without GNSS. Metric depth comes from Apple's [Depth Pro](https://github.com/apple/ml-depth-pro), reduced at inference time so it runs on a CPU / Raspberry Pi 5 without retraining:

- one panoramic patch instead of 35 patches,
- 24 patch-encoder blocks and 2 image-encoder blocks kept,
- late token compression,
- INT8 dynamic quantization.

A two-stage non-linear solver combines the rescaled depths, the pairwise landmark distances and a ray-gravity-height constraint. It is compared with a depth-free PnP baseline (PnP-H0) and a constant-depth ablation.

## Repository layout

| Path | Content |
|---|---|
| `experiments/goi_pnp_p3p/` | Solver (`V7_Pro/app/google_colab_v3.py`), PnP-H0 / P3P baselines (`ma/phuong_phap.py`), inputs of the 15 development images (`dau_vao/dau_vao.json`), `tai_lap.py` to reproduce the baseline table |
| `experiments/DO_PI_24/` | Raspberry Pi 5 benchmark: pipeline with the reduction options, `do_pi.py`, 15 development photographs, measured results in `ket_qua/` |
| `experiments/bo_120_2023/` | 120 landmark triples from the 15 development images, results |
| `experiments/anh_moi_reno5/`, `experiments/COLAB_8_ANH/` | 8 held-out test images (two positions), rules fixed before the run, scoring scripts, depth results |
| `experiments/lidar_0812/` | Depth-ratio test on 100 DIODE outdoor images and the per-operation ablation (code, rules, results; DIODE images not included) |
| `experiments/bang_bat_dinh_gum/` | Monte Carlo uncertainty budget and repeated map pins |
| `experiments/hieu_chuan_reno5/`, `do_chieu_0712/`, `nghieng_0712/`, `phieu_do_thuoc/` | Checkerboard focal-length calibration, tape-measure check, tilt check |
| `experiments/windows_pc_runs/` | Runs made on an x86 Windows PC |
| `data/` | Landmark pixel marks for positions D6 and D9, landmark point file (`.kml`) |
| `docs/DATA.md` | What the data files contain and known caveats |

Folder and file names inside `experiments/` are the original working names (mostly Vietnamese). They are kept so that the scripts, which use relative paths, still run.

## Quick check (CPU only, no weights)

```bash
pip install -r requirements-analysis.txt
cd experiments/goi_pnp_p3p
python tai_lap.py S3
```

Expected output (15 development images, one triple per image, horizontal error in metres, mean / median): PnP-H0 5.4393 / 4.6695, W1 with full Depth Pro 4.5726 / 1.9520, W1 with the proposed reduced configuration 4.8956 / 2.3796, W1 with constant depth 8.2141 / 3.3717.

Running Depth Pro itself needs the upstream package and weights (not included, about 1.8 GB); see `requirements-pi5.txt`. Pi benchmark steps are in `experiments/DO_PI_24/HUONG_DAN.md` (Vietnamese).

## Main results and limits

The reduced configuration runs on a Raspberry Pi 5 in a median of 6.53 s per image (2.83 GiB peak RAM, about 42 J per image) against 190.4 s for the full 35-patch model (measured on two images). For localization, the reduced depth did not show a reliable improvement over the depth-free PnP-H0, and constant depth was better on the 8 held-out images. The 120 triples are combinations from 15 images, not independent trials, and some landmark choices were adjusted during development.

Ground truth positions are map pins on satellite imagery. All photographs were taken from building floors on a university campus (no drone imagery).

License: not yet chosen. Depth Pro sources in `experiments/DO_PI_24/ml-depth-pro/` and `experiments/COLAB_8_ANH/ml-depth-pro/` are derived from the upstream repository and keep its license.
