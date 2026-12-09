# GNSS-free camera localization from a single image using low-cost monocular depth estimation

Code and data for the manuscript with the same title (in preparation).

## What the method does

The method estimates the horizontal position of a camera from **one photograph**, **three hand-marked landmarks** with known coordinates (trees) and a **known camera height**, without GNSS. Metric depth comes from Apple's [Depth Pro](https://github.com/apple/ml-depth-pro), reduced at inference time so that it runs on a CPU or a Raspberry Pi 5, without retraining:

- one panoramic patch instead of 35 patches,
- 24 patch-encoder blocks and 2 image-encoder blocks kept,
- late token compression,
- INT8 dynamic quantization.

A two-stage non-linear solver (W1) combines the rescaled depths, the pairwise landmark distances and a ray-gravity-height constraint. It is compared with a depth-free PnP baseline (PnP-H0), a P3P baseline and a constant-depth ablation.

The main contribution is computational efficiency: a reduced Depth Pro that runs on CPU and Raspberry Pi 5. The localization test did not show a reliable improvement over PnP-H0.

## Inputs and outputs

- **Input:** one photograph, the pixel positions of three hand-marked landmarks (trees) with their known coordinates, and the known camera height.
- **Output:** the horizontal position of the camera, which is compared with the ground truth (map pins on satellite imagery).
- **Baselines:** PnP-H0 and P3P use the landmarks without depth; the constant-depth ablation replaces the Depth Pro depths with a single constant.

Landmark pixel marks for positions D6 and D9 are in `data/`, and their contents and caveats are described in `docs/DATA.md`.

## Repository layout

| Path | Content |
|---|---|
| `solver_and_baselines/` | Two-stage solver (`W1_solver/app/google_colab_v3.py`, called W1), PnP-H0 and P3P baselines (`ma/phuong_phap.py`), inputs of the 15 development images (`dau_vao/dau_vao.json`), reference values (`tham_chieu/`), `tai_lap.py` to reproduce the baseline table. Has its own README.md |
| `pi5_benchmark/` | Raspberry Pi 5 benchmark: `do_pi.py`, `do.sh`, `HUONG_DAN.md` (Vietnamese guide), `google_colab_v3.py` (pipeline with the reduction options), `ml-depth-pro/` (upstream-derived sources, keeps upstream license), `configs/` (landmark configs of the 15 development images, pointing to `data/images/development_15/`), `ket_qua/` (measured results, `phan_tich_pi.py` and `phan_tich_pi.txt`) |
| `data/images/` | All test photographs: `development_15/` (15 images at D6 / D9 / C3), `d9_other/` (7 further D9 images), `heldout_reno5_8/` (8 held-out images), `iphone11_c2/` (iPhone 11 images with marks) |
| `data/` | `trees/` (tree coordinate catalogs for D6 and D9), `marks_d6/`, `marks_d9/`, `marks_reno5_8/` (hand-marked landmark pixels), `campus_landmark_points.kml` |
| `docs/DATA.md` | What the data files contain and known caveats |
| `requirements-analysis.txt`, `requirements-pi5.txt` | Python dependencies for the analysis scripts, and for the Depth Pro / Pi 5 run |

Other experiment folders (120 triples, DIODE test, uncertainty budget) are not in this repository and can be provided on request.

## Quick check (CPU only, no weights)

Run from the repository root:

```bash
pip install -r requirements-analysis.txt
cd solver_and_baselines
python tai_lap.py S3
```

Expected output (15 development images, one triple per image, horizontal error in metres, mean / median):

- PnP-H0: 5.4393 / 4.6695
- W1 with full Depth Pro: 4.5726 / 1.9520
- W1 with the reduced configuration: 4.8956 / 2.3796
- W1 with constant depth: 8.2141 / 3.3717

Running Depth Pro itself needs the upstream package and weights (not included, about 1.8 GB); see `requirements-pi5.txt`. Pi 5 benchmark steps are in `pi5_benchmark/HUONG_DAN.md` (Vietnamese).

## Main results and limits

**Efficiency.** The reduced configuration runs on a Raspberry Pi 5 in a median of 6.53 s per image (2.83 GiB peak RAM, about 42 J per image). The full 35-patch model took 190.4 s per image (measured on two images).

**Localization.** The reduced depth did not show a reliable improvement over the depth-free PnP-H0. On the 8 held-out images, constant depth was better.

Limits:

- The 120 triples are combinations from 15 images, not independent trials, and some landmark choices were adjusted during development.
- Ground truth positions are map pins on satellite imagery.
- All photographs were taken from building floors on a university campus. There is no drone imagery.
- Depth Pro weights are not included in this repository.

## License

Not yet chosen. The Depth Pro sources in `pi5_benchmark/ml-depth-pro/` are derived from the upstream repository and keep its license.
