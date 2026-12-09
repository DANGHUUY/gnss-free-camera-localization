"""Cắt phóng to vùng gốc cây trên ảnh gốc, kẻ lưới tọa độ pixel để đánh dấu."""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
# tâm gần đúng (pixel ảnh gốc) của B, C, 1
ROUGH = {"IMG20261207170831": [(602, 1935), (1397, 1860), (2295, 1975)],
         "IMG20261207171033": [(1130, 1822), (1720, 1775), (2318, 1860)]}
W, H, Z = 240, 200, 4

sheet = Image.new("RGB", (3 * W * Z, len(ROUGH) * H * Z), "white")
for row, (stem, pts) in enumerate(ROUGH.items()):
    im = Image.open(HERE / "anh" / f"{stem}.jpg").convert("RGB")
    for col, (x, y) in enumerate(pts):
        x0, y0 = x - W // 2, y - H // 2
        crop = im.crop((x0, y0, x0 + W, y0 + H)).resize((W * Z, H * Z), Image.BICUBIC)
        d = ImageDraw.Draw(crop)
        for gx in range((x0 // 40 + 1) * 40, x0 + W, 40):
            d.line([((gx - x0) * Z, 0), ((gx - x0) * Z, 14)], fill="yellow", width=3)
            d.text(((gx - x0) * Z + 3, 16), str(gx), fill="yellow")
        for gy in range((y0 // 40 + 1) * 40, y0 + H, 40):
            d.line([(0, (gy - y0) * Z), (14, (gy - y0) * Z)], fill="yellow", width=3)
            d.text((16, (gy - y0) * Z - 5), str(gy), fill="yellow")
        d.text((W * Z // 2, H * Z - 16), f"{stem[-6:]} {['B', 'C', '1'][col]}", fill="yellow")
        sheet.paste(crop, (col * W * Z, row * H * Z))
sheet.save(HERE / "cat_goc.jpg", quality=90)
