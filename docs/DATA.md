# Data description

## Photographs (`data/images/`, 47 files, about 210 MB)

| Folder | Files | Content |
|---|---|---|
| `development_15/` | 15 | The 15 development images: 9 at position D6 (`d6 (1..9).jpg`), 2 at D9 (`IMG2026102116521x.jpg`), 2 at D9 (`IMG_3645/3646.HEIC`), 2 at C3 (`IMG_3924/3925.HEIC`). Their landmark configs are in `pi5_benchmark/configs/` |
| `d9_other/` | 8 | Further D9 images used in earlier tests: `d9_01`, `d9_8k_fullhd`, `d9_newest`, `d9_t3`, `d9_t3_tree`, `d9_tang_3`, `d9_xa`, `d9_xa_2`. Marks in `data/marks_d9/` |
| `heldout_reno5_8/` | 8 | Held-out test images (OPPO Reno5, `IMG20261207...`). Marks and configs in `data/marks_reno5_8/` |
| `iphone11_c2/` | 16 files | iPhone 11 images at C2 (`bia_da_hust_*`, `san_sau_c2_*`, `san_ta_quang_buu_*`) with their marks (`.json`, `_fix.json`) |

All photographs were taken from building floors on a university campus. No drone imagery. The original photographs can contain GPS metadata in EXIF.

## Landmarks and reference positions

- `data/trees/`: tree coordinate catalogs for D6 (`danh_muc_7_cay.json`) and D9 (`danh_muc_7_cay_d9.json`). Coordinates and camera reference positions are map pins read from satellite imagery (2023 pins are used for the reported results).
- `data/marks_d6/` (9 images), `data/marks_d9/` (the final marks of `d9_8k_fullhd`, `d9_newest`, `d9_tang_3`, `d9_xa_2`, and `IMG2026102116521x`), `data/marks_reno5_8/` (8 held-out images): hand-marked landmark pixels, one JSON per image. `data/marks_d9/other/` holds marks of the remaining D9 images; `d9_xa` was left out of the final set (reason in `LY_DO.txt`).
- `data/campus_landmark_points.kml`: landmark points for viewing in a map application.
- Camera height is taken as known (`solver_and_baselines/dau_vao/dau_vao.json`, field `H`). Focal lengths come from device metadata.

## Stored results

Depth maps are not stored. `solver_and_baselines/dau_vao/dau_vao.json` holds the landmark depths of each variant needed to re-run the solvers; `pi5_benchmark/ket_qua/` holds the Raspberry Pi 5 measurements and `phan_tich_pi.txt`.

## Not included

- Depth Pro weights (`depth_pro.pt`, about 1.8 GB): download from the upstream Depth Pro repository.
- Other experiment folders (120 landmark triples, DIODE depth test, uncertainty budget): available on request.

## Known caveats

- Some landmark marks and the landmark choice for the 15 development images were adjusted during development, after seeing results.
- `solver_and_baselines/README.md` lists differences between older and newer pixel marks for one image; read it before comparing numbers.
