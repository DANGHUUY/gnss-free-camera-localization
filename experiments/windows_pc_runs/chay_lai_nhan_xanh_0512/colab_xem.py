# Chay tren Colab: cho den khi xong (toi da 9 phut) roi in duoi nhat ky.
import time
from pathlib import Path
t0 = time.time()
while time.time() - t0 < 540:
    s = Path("/content/run.log").read_text()
    if "XONG" in s or "Traceback" in s:
        break
    time.sleep(20)
    print(".", end="", flush=True)
print()
print(Path("/content/run.log").read_text()[-900:])
