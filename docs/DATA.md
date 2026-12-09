# Data description

## Photographs

| Folder | Files | Notes |
|---|---|---|
| `experiments/DO_PI_24/images/` | 15 | Development images: 9 images at position D6 (`d6 (1..9).jpg`, OPPO Reno13 5G), 2 images at D9 (`IMG2026102116521x.jpg`), and 4 phone images (`IMG_3645/3646` at D9, `IMG_3924/3925` at C3, HEIC) |
| `experiments/COLAB_8_ANH/images/` | 8 | Held-out test images (OPPO Reno5), the subset sent to the depth run |
| `experiments/anh_moi_reno5/anh/` | 36 | The 8 test images (`IMG20261207170825` to `171035`) plus 28 checkerboard images (`IMG20261207183442` to `183526`) from the calibration session that was used |
| `experiments/hieu_chuan_reno5/anh/` | 36 | Checkerboard images of the first calibration session (not used for the final focal length; kept for transparency) |
| `experiments/kiem_diem_cham_d6/` | 7 PNG | Images used to check the marked landmark points at D6 |

All photographs were taken from building floors on a university campus. No drone imagery.

## Landmarks and reference positions

- Landmark coordinates and camera reference positions are map pins read from satellite imagery (2021 and 2023 imagery were both used; the 2023 pins are used for the reported results). Pin repeatability is in `experiments/bang_bat_dinh_gum/ghim_lap_*.json` and `experiments/bo_120_2023/ghim_bo_sung.json`.
- Landmark pixel positions are hand marks: `data/landmark_marks_d6/`, `data/landmark_marks_d9/` (JSON per image) and `data/campus_landmark_points.kml`.
- Camera height is taken as known (from a sensor / building-floor value, see `experiments/goi_pnp_p3p/dau_vao/dau_vao.json`, field `H`). Focal lengths are from device metadata, except the Reno5 images where a checkerboard calibration was used.

## Stored depth results

Depth maps are not stored. What is stored are the landmark depths needed to re-run the solvers: per-variant depths in `experiments/goi_pnp_p3p/dau_vao/dau_vao.json`, Colab depth results in `experiments/anh_moi_reno5/ket_qua_colab/*.zip` and `experiments/bo_120_2023/*.json`, Raspberry Pi measurements in `experiments/DO_PI_24/ket_qua/`.

## Not included

- Depth Pro weights (`depth_pro.pt`, about 1.8 GB): download from the upstream Depth Pro repository.
- DIODE images and depth maps: obtain from the DIODE dataset (Vasiljevic et al., arXiv:1908.00463). `experiments/lidar_0812/` holds the code, selection rules and results only.
- The manuscript.

## Known caveats

- The 120 triples are combinations of landmarks from 15 images, not independent trials.
- Some landmark marks and the landmark choice for the 15 development images were adjusted during development, after seeing results; the held-out 8-image set was scored with rules written before the run (`experiments/anh_moi_reno5/QUY_TAC_8_ANH.md`).
- `experiments/goi_pnp_p3p/README.md` lists differences between older and newer pixel marks for one image; read it before comparing numbers.

