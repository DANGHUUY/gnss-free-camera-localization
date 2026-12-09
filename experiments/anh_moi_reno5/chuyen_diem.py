"""Chuyển điểm gốc cây B, C, 1 từ ảnh mẫu sang các ảnh cùng vị trí (khớp mẫu), rồi cắt để soát."""
import json
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
cv2.setNumThreads(2)
GROUPS = {
    "vi_tri_1": ("170831", ["170825", "170829", "170831", "170833", "170835"],
                 [(611, 1926), (1397, 1863), (2286, 1983)]),
    "vi_tri_2": ("171033", ["171031", "171033", "171035"],
                 [(1137, 1815), (1716, 1783), (2313, 1867)]),
}


def gray_of(stem):
    return np.asarray(Image.open(HERE / "anh" / f"IMG20261207{stem}.jpg").convert("L"))


def match(src, dst, x0, y0, x1, y1, sx0, sy0, sx1, sy1):
    sx0, sy0 = max(0, sx0), max(0, sy0)
    res = cv2.matchTemplate(dst[sy0:sy1, sx0:sx1], src[y0:y1, x0:x1], cv2.TM_CCOEFF_NORMED)
    _, score, _, loc = cv2.minMaxLoc(res)
    return sx0 + loc[0] - x0, sy0 + loc[1] - y0, score


out, tiles = {}, []
for group, (ref, stems, pts) in GROUPS.items():
    rg = gray_of(ref)
    rs = cv2.resize(rg, None, fx=0.25, fy=0.25, interpolation=cv2.INTER_AREA)
    for stem in stems:
        moved, scores = list(pts), [1.0] * 3
        if stem != ref:
            g = gray_of(stem)
            s = cv2.resize(g, None, fx=0.25, fy=0.25, interpolation=cv2.INTER_AREA)
            moved, scores = [], []
            for x, y in pts:
                qx, qy = x // 4, y // 4
                dx, dy, _ = match(rs, s, qx - 60, qy - 45, qx + 60, qy + 30, 0, 0, s.shape[1], s.shape[0])
                dx, dy = dx * 4, dy * 4
                fx, fy, score = match(rg, g, x - 80, y - 70, x + 80, y + 45,
                                      x - 80 + dx - 60, y - 70 + dy - 60, x + 80 + dx + 60, y + 45 + dy + 60)
                moved.append((x + fx, y + fy))
                scores.append(round(float(score), 3))
        out[stem] = {"nhom": group, "pixel_B_C_1": [[int(x), int(y)] for x, y in moved], "do_khop": scores}
        im = Image.open(HERE / "anh" / f"IMG20261207{stem}.jpg").convert("RGB")
        row = Image.new("RGB", (960, 280), "white")
        for i, (x, y) in enumerate(moved):
            crop = im.crop((x - 80, y - 90, x + 80, y + 50)).resize((320, 280), Image.BICUBIC)
            dr = ImageDraw.Draw(crop)
            dr.line([150, 180, 170, 180], fill="red", width=2)
            dr.line([160, 170, 160, 190], fill="red", width=2)
            dr.text((4, 4), f"{stem} {['B', 'C', '1'][i]}", fill="yellow")
            row.paste(crop, (320 * i, 0))
        tiles.append(row)
        print(stem, out[stem]["pixel_B_C_1"], scores, flush=True)

sheet = Image.new("RGB", (1920, 280 * 4), "gray")
for i, t in enumerate(tiles):
    sheet.paste(t, (960 * (i % 2), 280 * (i // 2)))
sheet.save(HERE / "soat_diem.jpg", quality=90)
(HERE / "diem_goc_cay.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
