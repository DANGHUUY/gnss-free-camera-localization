"""Chép ảnh mới từ Drive về (không sửa bản gốc), ghi EXIF và lập tờ xem nhanh."""
import csv
import shutil
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps

HERE = Path(__file__).resolve().parent
SRC = Path(r"G:\My Drive\Ảnh Mới")
DST = HERE / "anh"
DST.mkdir(exist_ok=True)

rows, thumbs = [], []
for f in sorted(SRC.rglob("*.jpg")):
    d = DST / f.name
    if not d.exists() or d.stat().st_size != f.stat().st_size:
        shutil.copy2(f, d)
    im = Image.open(d)
    ex = im.getexif()
    sub = ex.get_ifd(0x8769)
    rows.append({"anh": d.name, "may": ex.get(0x0110), "rong": im.width, "cao": im.height,
                 "huong": ex.get(0x0112), "gio": sub.get(0x9003), "f_mm": sub.get(0x920A),
                 "f35": sub.get(0xA405), "zoom": sub.get(0xA404), "ev": sub.get(0x9204),
                 "iso": sub.get(0x8827), "co_gps": bool(ex.get_ifd(0x8825).get(2))})
    t = ImageOps.exif_transpose(im)
    t.thumbnail((480, 480))
    cell = Image.new("RGB", (480, 504), "white")
    cell.paste(t, ((480 - t.width) // 2, 24 + (480 - t.height) // 2))
    ImageDraw.Draw(cell).text((6, 6), d.stem[3:], fill="black")
    thumbs.append(cell)

with (HERE / "exif.csv").open("w", newline="", encoding="utf-8-sig") as h:
    w = csv.DictWriter(h, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
for page in range(0, len(thumbs), 12):
    part = thumbs[page:page + 12]
    sheet = Image.new("RGB", (480 * 4, 504 * ((len(part) + 3) // 4)), "gray")
    for i, c in enumerate(part):
        sheet.paste(c, (480 * (i % 4), 504 * (i // 4)))
    sheet.save(HERE / f"to_xem_{page // 12 + 1}.jpg", quality=85)
for r in rows:
    print(" | ".join(str(v) for v in r.values()))
