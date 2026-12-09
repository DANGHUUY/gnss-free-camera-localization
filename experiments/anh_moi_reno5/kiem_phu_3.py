"""Kiểm vài khẳng định trong góp ý lần 3 của người kiểm."""
import hashlib
import json
from pathlib import Path

import numpy as np

import cham_8_anh as c

HERE = Path(__file__).resolve().parent
PROC = HERE.parent
v = c.v
trees, cams, _ = v.load_2023_catalog()
raw = json.loads((PROC / "goi_pnp_p3p" / "dau_vao" / "dau_vao.json").read_text(encoding="utf-8"))
items = v.prepare_items_2023(raw["bo"]["S3"], trees, cams)
print("tieu cu / chieu rong anh cua 15 anh cu:",
      sorted({(round(i["ref"]["focal_px"]), i["ref"]["image_size_wh"][0]) for i in items}))
print("Reno5: 3490 / 4624")
for i in items:
    if i["stem"] in ("IMG20261023121127", "IMG20261021165213"):
        print("cay cua", i["stem"], i["physical_ids"])
print("anh dung cay D6_6 hoac D6_7:", [i["stem"] for i in items if {"D6_6", "D6_7"} & set(i["physical_ids"])])
dev = [np.log(np.array(i["nguon"]["p24_late"]["z"]) / np.array(i["nguon"]["day_du"]["z"])) for i in items]
dev = [x - x.mean() for x in dev]
print("sigma nen x86 so FP32: %.4f (quy tac dung 0,033 tu Pi)" % np.sqrt(sum((x ** 2).sum() for x in dev) / (2 * len(dev))))
print("sha256 p24_late.zip:", hashlib.sha256((HERE / "ket_qua_colab" / "p24_late.zip").read_bytes()).hexdigest())
print("day_du da co:", (HERE / "ket_qua_colab" / "day_du.zip").exists())
