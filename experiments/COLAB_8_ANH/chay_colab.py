"""Chay tren Colab: cai thu vien, tai trong so Depth Pro (1,9 GB, kiem SHA-256), do 8 anh.

  python chay_colab.py p24_late   : ban de xuat (vai phut)
  python chay_colab.py day_du     : FP32 du 35 manh, de doi chieu (khoang 1 gio)
"""
import hashlib
import json
import subprocess
import sys
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
ban = sys.argv[1] if len(sys.argv) > 1 else "p24_late"
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "timm", "pillow-heif"], check=True)

ck = Path("/content/trong_so/checkpoint/depth_pro.pt")
ck.parent.mkdir(parents=True, exist_ok=True)
want = json.loads((HERE / "input_manifest.json").read_text(encoding="utf-8"))["checkpoint_sha256"]
if not ck.is_file():
    print("Dang tai trong so (1,9 GB)...", flush=True)
    tmp = ck.with_suffix(".part")
    urllib.request.urlretrieve("https://ml-site.cdn-apple.com/models/depth-pro/depth_pro.pt", tmp)
    tmp.replace(ck)
h = hashlib.sha256()
with ck.open("rb") as f:
    for block in iter(lambda: f.read(8 * 1024 * 1024), b""):
        h.update(block)
if h.hexdigest() != want:
    raise SystemExit("Trong so khong dung ban (SHA-256 lech). Xoa %s roi chay lai." % ck)

raise SystemExit(subprocess.run([sys.executable, "-B", "-u", str(HERE / "do_pi.py"), "--goi", str(ck.parents[1]),
                                 "--backend", "x86", "--threads", "2", "--vong", "1", "--so-anh", "8",
                                 "--ban", ban]).returncode)
