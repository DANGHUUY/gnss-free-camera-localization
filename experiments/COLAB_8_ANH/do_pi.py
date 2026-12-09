"""Do thoi gian, RAM va do sau cua ban 24 muon (p24_late) va 6 khoi (p6_early) tren Pi 5.

Dung Python, thu vien va trong so cua goi V7_Plus2_RaspberryPi5 (khong cai them gi).
Thiet lap mo hinh giu nhu lan do tren Colab 05/12/2026, chi doi INT8 x86 -> qnnpack va 2 -> 4 luong.

  sh do.sh --kiem   : kiem may, thu vien, trong so (khong nap mo hinh)
  sh do.sh --thu    : ban 24 muon, 1 anh (xem co chay duoc khong)
  sh do.sh          : do day du, 5 vong x 15 anh x 2 ban
"""
import argparse
import contextlib
import hashlib
import io
import json
import os
import platform
import re
import shutil
import statistics
import subprocess
import sys
import threading
import time
import warnings
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
P24 = list(range(24))
P6 = [0, 5, 8, 11, 18, 23]
IMAGE_BLOCKS = [0, 23]
VARIANTS = {"p24_late": (P24, (18, 2)), "p6_early": (P6, (1, 0)),  # (khoi patch, (khoi bat dau nen, vien))
            "p24_none": (P24, None), "p24_early": (P24, (1, 0)),  # cac o con lai cua bang 2 x 3
            "p6_none": (P6, None), "p6_late": (P6, (18, 2))}
# Bo lan luot MOT thanh phan khoi ban 24 muon, de biet toc do den tu dau
VARIANTS.update({"fp32_late": (P24, (18, 2)), "img24_late": (P24, (18, 2)), "all35_late": (P24, (18, 2))})
OPTS = {"fp32_late": {"fp32": True},                      # khong luong tu hoa INT8
        "img24_late": {"image": list(range(24))},         # bo ma hoa anh du 24 khoi (thay vi 2)
        "all35_late": {"policy": {"mode": "all"}, "so_anh": 2, "khoi_dong": False}}  # du 35 manh (rat cham)
VARIANTS["day_du"] = (P24, None)
OPTS["day_du"] = {"fp32": True, "image": list(range(24)), "policy": {"mode": "all"}, "khoi_dong": False}
MAC_DINH = ["p24_late", "p6_early"]
TAT_CA = ["p24_none", "p24_late", "p24_early", "p6_none", "p6_late", "p6_early"]  # quan trong nhat chay truoc


def pmic_watts(text):
    """Cong suat uoc tinh tu 'vcgencmd pmic_read_adc' (tong V x A cac duong nguon, khong phai do o o cam)."""
    amps = {m.group(1): float(m.group(2)) for m in re.finditer(r"(\S+)_A current\(\d+\)=([\d.]+)A", text)}
    volts = {m.group(1): float(m.group(2)) for m in re.finditer(r"(\S+)_V volt\(\d+\)=([\d.]+)V", text)}
    rails = [k for k in amps if k in volts]
    return sum(amps[k] * volts[k] for k in rails) if rails else None


class PowerSampler(threading.Thread):
    def __init__(self):
        super().__init__(daemon=True)
        self.samples = []

    def run(self):
        while True:
            try:
                out = subprocess.run(["vcgencmd", "pmic_read_adc"], capture_output=True, text=True, timeout=3).stdout
                w = pmic_watts(out)
            except (OSError, subprocess.SubprocessError, ValueError):
                return  # may khong co vcgencmd: bo qua phan cong suat
            if w is None:
                return
            self.samples.append((time.perf_counter(), w))
            time.sleep(0.4)

    def mean(self, t0, t1):
        values = [w for t, w in list(self.samples) if t0 <= t <= t1]
        return sum(values) / len(values) if values else None


def find_package(arg):
    cands = [arg] if arg else [HERE.parent / "V7_Plus2_RaspberryPi5",
                               Path.home() / "V7_Plus2_RaspberryPi5",
                               Path("/home/pi/V7_Plus2_RaspberryPi5")]
    for c in cands:
        c = Path(c).expanduser()
        if (c / "checkpoint" / "depth_pro.pt").is_file():
            return c.resolve()
    raise SystemExit("KHONG THAY goi V7_Plus2_RaspberryPi5 (can checkpoint/depth_pro.pt). "
                     "Chi duong dan: sh do.sh --goi /duong/dan/V7_Plus2_RaspberryPi5")


def read_text(path):
    try:
        return Path(path).read_text().strip()
    except OSError:
        return None


def machine_state():
    state = {}
    t = read_text("/sys/class/thermal/thermal_zone0/temp")
    state["temp_c"] = int(t) / 1000 if t else None
    f = read_text("/sys/devices/system/cpu/cpu0/cpufreq/scaling_cur_freq")
    state["freq_mhz"] = int(f) / 1000 if f else None
    try:
        out = subprocess.run(["vcgencmd", "get_throttled"], capture_output=True, text=True, timeout=5).stdout
        state["throttled"] = out.strip().split("=")[-1] or None
    except (OSError, subprocess.SubprocessError):
        state["throttled"] = None
    return state


def meminfo_gib(key):
    for line in (read_text("/proc/meminfo") or "").splitlines():
        if line.startswith(key + ":"):
            return int(line.split()[1]) / 1024 ** 2
    return None


def peak_rss_mib():
    try:
        import resource
        return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024
    except ImportError:  # chi de chay thu tren Windows
        import psutil
        info = psutil.Process().memory_info()
        return getattr(info, "peak_wset", info.rss) / 1024 ** 2


def memory_guard():
    """Dung tien trinh truoc khi Pi het RAM (tranh treo may)."""
    while True:
        avail = meminfo_gib("MemAvailable")
        if avail is not None and avail < 0.4:
            print("!! RAM trong duoi 0,4 GiB: dung de bao ve may.", flush=True)
            os._exit(3)
        time.sleep(1)


def save(path, value):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(value, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    tmp.replace(path)


def worker(args):
    for k in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
        os.environ[k] = str(args.threads)
    sys.path.insert(0, str(HERE))
    import torch
    import google_colab_v3 as core
    torch.set_num_threads(args.threads)
    torch.set_num_interop_threads(1)
    patch, roi = VARIANTS[args.worker]
    opts = OPTS.get(args.worker, {})
    image_blocks = opts.get("image", IMAGE_BLOCKS)
    int8 = not opts.get("fp32")
    threading.Thread(target=memory_guard, daemon=True).start()
    runner = core.DepthRunner(
        "depth_pro", checkpoint=str(args.goi / "checkpoint" / "depth_pro.pt"),
        depth_pro_repo=str(HERE / "ml-depth-pro"), device="cpu", threads=args.threads,
        patch_batch=8, skip_fov=True, patch_mlp_precision="int8" if int8 else "fp32", quant_backend=args.backend,
        int8_mlp_scope="fc1", patch_execution="selected",
        extra_int8="patch_qkv_proj_image_fc1" if int8 else "none",
        patch_fc2_int8_blocks=list(range(24)) if int8 else [], int8_fc2_chunk_rows=64 if int8 else 0,
        image_int8_projections=("qkv", "proj", "fc2") if int8 else (),
        patch_policy=opts.get("policy", {"mode": "cover", "k0": 0, "k1": 0}),
        patch_skip_blocks=[i for i in range(24) if i not in patch],
        image_skip_blocks=[i for i in range(24) if i not in image_blocks],
        roi_token_prune=roi is not None, roi_prune_start_block=(roi or (1, 0))[0], roi_prune_halo=(roi or (1, 0))[1],
        low_memory_weights=False,
        f_opts={"chunk_pool": args.threads, "roi_global": True, "lean_io": True, "decode_max_dim": 768})
    out_file = args.out / f"{args.worker}_vong{args.vong_so}.json"
    out = {"variant": args.worker, "vong": args.vong_so, "torch": torch.__version__, "threads": args.threads,
           "backend": args.backend, "truoc_nap": machine_state(), "rows": [], "errors": []}
    power = PowerSampler()
    t = time.perf_counter()
    power.start()
    time.sleep(5)  # cong suat khi nghi, truoc khi nap mo hinh
    out["cong_suat_nghi_w"] = power.mean(t, time.perf_counter())
    t = time.perf_counter()
    runner.load()
    runner.prepare_execution()
    out["nap_s"] = time.perf_counter() - t
    assert [i for i, b in enumerate(runner.model.encoder.patch_encoder.blocks)
            if not isinstance(b, torch.nn.Identity)] == patch
    assert [i for i, b in enumerate(runner.model.encoder.image_encoder.blocks)
            if not isinstance(b, torch.nn.Identity)] == image_blocks
    save(out_file, out)
    configs = sorted((HERE / "configs").glob("*.json"))[:min(args.so_anh, opts.get("so_anh", 15))]
    warm = [configs[0]] if opts.get("khoi_dong", True) else []
    for i, cf in enumerate(warm + configs):  # luot khoi dong (neu co) khong tinh
        try:
            quiet = io.StringIO()  # an dong in cua loi (sai so theo moc cu, de gay nham)
            t = time.perf_counter()
            with contextlib.redirect_stdout(quiet), warnings.catch_warnings():
                warnings.simplefilter("ignore")
                r = core.run_pipeline(cf, runner=runner, output_dir=False)
            wall = time.perf_counter() - t
            if i < len(warm):
                out["khoi_dong_s"] = wall
                continue
            row = {"key": cf.stem, "wall_s": wall, "inflight_s": r.get("inflight_drone_latency_sec"),
                   "geometry_s": r.get("geometry_solver_sec"),
                   "z": [x["depth_z_m"] for x in r["landmarks"]],
                   "peak_rss_mib": peak_rss_mib(), "may": machine_state(), "result": r,
                   "cong_suat_w": power.mean(t, t + wall)}
            out["rows"].append(row)
            print("  %-9s vong %d  %-18s %6.2f s  %s C  throttled=%s" % (
                args.worker, args.vong_so, cf.stem, row["inflight_s"] or wall,
                row["may"]["temp_c"], row["may"]["throttled"]), flush=True)
        except Exception as exc:  # ghi loi va chay tiep anh khac
            import traceback
            traceback.print_exc()
            out["errors"].append({"config": cf.name, "error": repr(exc)})
        save(out_file, out)
    out["peak_rss_mib"] = peak_rss_mib()
    save(out_file, out)
    return 1 if out["errors"] else 0


def summarize(out_dir):
    lines = []
    for name in VARIANTS:
        files = sorted(out_dir.glob(f"{name}_vong*.json"))
        data = [json.loads(f.read_text(encoding="utf-8")) for f in files]
        times = sorted(r["inflight_s"] or r["wall_s"] for d in data for r in d["rows"])
        if not times:
            continue
        q = statistics.quantiles(times, n=4) if len(times) > 1 else [times[0]] * 3
        rss = max(r["peak_rss_mib"] for d in data for r in d["rows"])
        temps = [r["may"]["temp_c"] for d in data for r in d["rows"] if r["may"]["temp_c"] is not None]
        flags = sorted({str(r["may"]["throttled"]) for d in data for r in d["rows"]})
        lines.append("%s: n=%d  trung vi %.2f s  25-75%% %.2f-%.2f  min-max %.2f-%.2f" % (
            name, len(times), statistics.median(times), q[0], q[2], times[0], times[-1]))
        lines.append("   RAM dinh %.0f MiB | nap mo hinh %.0f-%.0f s | nhiet do toi da %s C | throttled %s" % (
            rss, min(d["nap_s"] for d in data), max(d["nap_s"] for d in data),
            max(temps) if temps else None, ",".join(flags)))
        watts = [(r["cong_suat_w"], r["wall_s"]) for d in data for r in d["rows"] if r.get("cong_suat_w")]
        idle = [d["cong_suat_nghi_w"] for d in data if d.get("cong_suat_nghi_w")]
        if watts:
            lines.append("   cong suat PMIC TB %.2f W (nghi %.2f W) | nang luong moi anh %.1f J" % (
                statistics.mean(w for w, _ in watts), statistics.mean(idle) if idle else float("nan"),
                statistics.mean(w * s for w, s in watts)))
    text = "\n".join(lines) + "\n"
    (out_dir / "tom_tat.txt").write_text(text, encoding="utf-8")
    return text


def check(args):
    ok = True

    def report(label, good, detail):
        nonlocal ok
        ok = ok and good
        print("%s  %s: %s" % ("DAT " if good else "LOI ", label, detail), flush=True)

    report("Kien truc", platform.machine().lower() in ("aarch64", "arm64"), platform.machine())
    total, avail = meminfo_gib("MemTotal"), meminfo_gib("MemAvailable")
    report("RAM", bool(avail and avail >= 4.0), "tong %.1f GiB, trong %.1f GiB (can >= 4)" % (total or 0, avail or 0))
    free = shutil.disk_usage(HERE).free / 1024 ** 3
    report("O dia trong", free >= 0.5, "%.1f GiB" % free)
    try:
        import torch, timm, numpy, PIL, pillow_heif  # noqa: F401,E401
        report("Thu vien", "qnnpack" in torch.backends.quantized.supported_engines,
               "torch %s, timm %s, qnnpack %s" % (torch.__version__, timm.__version__,
                                                  "qnnpack" in torch.backends.quantized.supported_engines))
    except Exception as exc:
        report("Thu vien", False, repr(exc))
    manifest = json.loads((HERE / "input_manifest.json").read_text(encoding="utf-8"))
    print("      dang kiem trong so (1,9 GB)...", flush=True)
    h = hashlib.sha256()
    with (args.goi / "checkpoint" / "depth_pro.pt").open("rb") as f:
        for block in iter(lambda: f.read(8 * 1024 * 1024), b""):
            h.update(block)
    report("Trong so", h.hexdigest() == manifest["checkpoint_sha256"], str(args.goi))
    core_sha = hashlib.sha256((HERE / "google_colab_v3.py").read_bytes()).hexdigest()
    report("Ma", core_sha == manifest["source_sha256"], core_sha[:12])
    configs = list((HERE / "configs").glob("*.json"))
    missing = [c.name for c in configs
               if not (c.parent / json.loads(c.read_text(encoding="utf-8"))["image"]).is_file()]
    report("Anh", len(configs) == 15 and not missing, "%d cau hinh, thieu %d anh" % (len(configs), len(missing)))
    print("      may luc nay:", machine_state())
    print("\n" + ("SAN SANG: chay 'sh do.sh --thu'" if ok else "CHUA DAT: chup man hinh nay gui lai"))
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--goi", help="duong dan goi V7_Plus2_RaspberryPi5")
    ap.add_argument("--kiem", action="store_true")
    ap.add_argument("--thu", action="store_true")
    ap.add_argument("--vong", type=int, default=5)
    ap.add_argument("--threads", type=int, default=4)
    ap.add_argument("--backend", default="qnnpack")
    ap.add_argument("--ban", nargs="+", choices=list(VARIANTS), help="chi do cac ban nay")
    ap.add_argument("--tat-ca", action="store_true", help="do ca 6 o: 24/6 khoi x khong nen/muon/som")
    ap.add_argument("--phut", type=int, help="sau so phut nay khong mo them luot moi")
    ap.add_argument("--worker", choices=list(VARIANTS))
    ap.add_argument("--vong-so", type=int, default=0)
    ap.add_argument("--so-anh", type=int, default=15)
    ap.add_argument("--out", type=Path)
    args = ap.parse_args()
    args.goi = find_package(args.goi)
    if args.worker:
        return worker(args)
    if args.kiem:
        return check(args)

    out = HERE / "ket_qua" / datetime.now().strftime("%Y%m%d_%H%M%S")
    out.mkdir(parents=True)
    rounds = 1 if args.thu else args.vong
    n_images = 1 if args.thu else args.so_anh
    names = args.ban if args.ban else(["p24_late"] if args.thu else TAT_CA if args.tat_ca else MAC_DINH)
    started = time.monotonic()
    save(out / "may.json", {"platform": platform.platform(), "cpu": os.cpu_count(),
                            "mem_gib": meminfo_gib("MemTotal"),
                            "model": (read_text("/proc/device-tree/model") or "").strip("\x00"),
                            "bat_dau": machine_state(), "goi": str(args.goi)})
    failed = []
    for v in range(1, rounds + 1):
        for name in (names if v % 2 else names[::-1]):  # doi thu tu giua cac vong
            if args.phut and time.monotonic() - started > args.phut * 60:
                print("== Het %d phut: khong mo them luot moi." % args.phut, flush=True)
                break
            print("== vong %d/%d: %s (dang nap mo hinh...)" % (v, rounds, name), flush=True)
            cmd = [sys.executable, "-B", "-u", str(Path(__file__).resolve()), "--goi", str(args.goi),
                   "--worker", name, "--vong-so", str(v), "--so-anh", str(n_images),
                   "--threads", str(args.threads), "--backend", args.backend, "--out", str(out)]
            code = subprocess.run(cmd).returncode
            if code != 0:
                failed.append((name, v, code))
                print("!! LOI %s vong %d, ma %d" % (name, v, code), flush=True)
            summarize(out)
        if failed and v == 1:
            print("!! Vong 1 da loi: dung lai de khong mat thoi gian.")
            break
    print("\n" + summarize(out))
    archive = shutil.make_archive(str(out), "zip", out)
    print(("CO LOI " + str(failed)) if failed else "XONG.")
    print("GUI VE MAY:", archive)
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
