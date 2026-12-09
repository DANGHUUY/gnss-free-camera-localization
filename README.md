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
| `app/` | `google_colab_v3.py`: Depth Pro wrapper with the reduction options and the two-stage W1 solver (this is the "V7 Pro" code, see `docs/W1_PATCH.md`); `main_v3.py`: command-line runner |
| `third_party/ml-depth-pro/` | Depth Pro sources (upstream, with its license) |
| `checkpoint/` | Put `depth_pro.pt` here (not included, about 1.8 GB), see `checkpoint/README.md` |
| `configs/development_15/` | One JSON per development image: landmark pixels, coordinates, camera height, focal length |
| `data/images/` | All test photographs: `development_15/` (15 images at D6 / D9 / C3), `d9_other/` (7 further D9 images), `heldout_reno5_8/` (8 held-out images), `iphone11_c2/` (iPhone 11 images with marks) |
| `data/` | `trees/` (tree coordinate catalogs for D6 and D9), `marks_d6/`, `marks_d9/`, `marks_reno5_8/` (hand-marked landmark pixels), `campus_landmark_points.kml` |
| `baselines/` | PnP-H0 and P3P baselines (`ma/phuong_phap.py`), inputs of the 15 images (`dau_vao/dau_vao.json`), reference values, `tai_lap.py` to reproduce the baseline table |
| `pi5_benchmark/` | Raspberry Pi 5 benchmark: `do_pi.py`, `do.sh`, `HUONG_DAN.md` (Vietnamese guide), its own copy of the pipeline and Depth Pro sources, `configs/`, measured results in `ket_qua/` |
| `logs/` | Run logs (Vietnamese, original wording) of the experiments reported in the paper: held-out images, DIODE depth test, uncertainty budget, Windows PC timing and block-reduction runs |
| `docs/` | `DATA.md` (data description and caveats), `W1_PATCH.md` (the one change from the original V7 Plus 2 solver) |
| `requirements-analysis.txt`, `requirements-pi5.txt` | Python dependencies |
Other experiment folders (120 triples, DIODE test, uncertainty budget) are not in this repository and can be provided on request.

## Quick check (CPU only, no weights)

Run from the repository root:

```bash
pip install -r requirements-analysis.txt
cd baselines
python tai_lap.py S3
```

Expected output (15 development images, one triple per image, horizontal error in metres, mean / median):

- PnP-H0: 5.4393 / 4.6695
- W1 with full Depth Pro: 4.5726 / 1.9520
- W1 with the reduced configuration: 4.8956 / 2.3796
- W1 with constant depth: 8.2141 / 3.3717

Running Depth Pro itself needs the weights in `checkpoint/depth_pro.pt` and the packages in `requirements-pi5.txt` (needs about 6 GB of free RAM). The measured configuration `p24_late` (24 patch blocks, 2 image-encoder blocks, late token compression, INT8) is run, together with the solver, by `pi5_benchmark/do_pi.py`:

```bash
python pi5_benchmark/do_pi.py --thu --ban p24_late --backend fbgemm   # one image, x86 CPU
sh pi5_benchmark/do.sh --thu                                          # Raspberry Pi 5 (needs the Pi runtime package)
```

Note: `app/main_v3.py --ultra-fast` is the 6-block configuration (`p6_early`), not `p24_late`. The `do_pi.py` run on a PC was not confirmed end to end by the authors of this repository (the test machine had too little free RAM); the Raspberry Pi 5 measurements in `pi5_benchmark/ket_qua/` were made with this script.

Pi 5 benchmark steps are in `pi5_benchmark/HUONG_DAN.md` (Vietnamese).
## Two copies of `google_colab_v3.py`

- `app/google_colab_v3.py` (SHA-256 starts `4BE4E6E0FDA4`): the solver used for the localization results in the paper. It is the original V7 Plus 2 file plus a 7-line change to the solver's stage-2 initialisation (see `docs/W1_PATCH.md`).
- `pi5_benchmark/google_colab_v3.py` (SHA-256 starts `1E2F5D105401`): the original V7 Plus 2 file, exactly as used for the Raspberry Pi 5 timing runs and the Colab depth runs. The change above affects only the geometric solver, not the depth network, so depth values and Depth Pro timing are unaffected.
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
