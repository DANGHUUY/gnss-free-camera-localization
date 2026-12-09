# Data description

## Photographs

`pi5_benchmark/images/` holds the 15 development images (146 MB): 9 images at position D6 (`d6 (1..9).jpg`), 2 at D9 (`IMG2026102116521x.jpg`) and 4 phone images (`IMG_3645/3646` at D9, `IMG_3924/3925` at C3, HEIC). Their landmark configs are in `pi5_benchmark/configs/`.

All photographs were taken from building floors on a university campus. No drone imagery.

## Landmarks and reference positions

- `data/trees/`: tree coordinate catalogs for D6 (`danh_muc_7_cay.json`) and D9 (`danh_muc_7_cay_d9.json`). Coordinates and camera reference positions are map pins read from satellite imagery (2023 pins are used for the reported results).
- `data/marks_d6/` (9 images) and `data/marks_d9/` (2 images): final hand-marked landmark pixels, one JSON per image. The remaining development images carry their marks in `pi5_benchmark/configs/`.
- `data/campus_landmark_points.kml`: landmark points for viewing in a map application.
- Camera height is taken as known (`solver_and_baselines/dau_vao/dau_vao.json`, field `H`). Focal lengths come from device metadata.

## Stored results

Depth maps are not stored. `solver_and_baselines/dau_vao/dau_vao.json` holds the landmark depths of each variant needed to re-run the solvers; `pi5_benchmark/ket_qua/` holds the Raspberry Pi 5 measurements and `phan_tich_pi.txt`.

## Not included

- Depth Pro weights (`depth_pro.pt`, about 1.8 GB): download from the upstream Depth Pro repository.
- Other experiment folders (120 landmark triples, 8 held-out images, DIODE depth test, uncertainty budget): available on request.

## Known caveats

- Some landmark marks and the landmark choice for the 15 development images were adjusted during development, after seeing results.
- `solver_and_baselines/README.md` lists differences between older and newer pixel marks for one image; read it before comparing numbers.
