# Chay tren Colab: giai PnP-H0 cho moi gia thuyet ghep moc cua cac anh doi diem (nhan xanh).
# Can o /content: jobs.json, h2_ghep_moc.py, phuong_phap.py. Ket qua: /content/kq_ghep.json
import sys, os, json, time
sys.path.insert(0, "/content")
from multiprocessing import Pool
import h2_ghep_moc as hh

jobs = json.load(open("/content/jobs.json", encoding="utf-8"))["jobs"]
jobs.sort(key=lambda j: -len(j[1]))
n = os.cpu_count()
print("CPU", n, "so viec", len(jobs), flush=True)
t0 = time.time()
kq = []
with Pool(n) as p:
    for r in p.imap_unordered(hh.lam_anh, jobs):
        kq.append(r)
        print(f"xong {r['key']} ({len(r['gia_thuyet'])} gt) {time.time() - t0:.0f} s", flush=True)
        json.dump(dict(kq=kq, giay=time.time() - t0, cpu=n), open("/content/kq_ghep.json", "w", encoding="utf-8"), ensure_ascii=False)
print("XONG", round(time.time() - t0), flush=True)
