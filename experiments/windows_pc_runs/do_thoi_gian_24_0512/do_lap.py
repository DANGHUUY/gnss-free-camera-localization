"""Colab CPU: do lap thoi gian p24_late va p6_early (QUY_TAC.md). Thiet lap model nhu ba_moc_colab/chay_ba_moc.py.
Chay nen: python do_lap.py"""
import json, os, platform, subprocess, sys, time, traceback
from pathlib import Path

ROOT = Path('/content/s24')
SO_VONG = 5
THREADS = 2


def worker(variant, vong):
    for k in ('OMP_NUM_THREADS', 'MKL_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'NUMEXPR_NUM_THREADS'):
        os.environ[k] = str(THREADS)
    sys.path.insert(0, str(ROOT))
    import resource
    import torch
    import google_colab_v3 as core
    from run_roi_ablation import VARIANTS
    torch.set_num_threads(THREADS)
    torch.set_num_interop_threads(1)
    patch, image, roi = VARIANTS[variant]
    runner = core.DepthRunner('depth_pro', checkpoint=str(ROOT / 'depth_pro.pt'),
        depth_pro_repo=str(ROOT / 'ml-depth-pro'), device='cpu', threads=THREADS,
        patch_batch=8, skip_fov=True, patch_mlp_precision='int8', quant_backend='x86',
        int8_mlp_scope='fc1', patch_execution='selected', extra_int8='patch_qkv_proj_image_fc1',
        patch_fc2_int8_blocks=list(range(24)), int8_fc2_chunk_rows=64,
        image_int8_projections=('qkv', 'proj', 'fc2'),
        patch_policy={'mode': 'cover', 'k0': 0, 'k1': 0},
        patch_skip_blocks=[i for i in range(24) if i not in patch],
        image_skip_blocks=[i for i in range(24) if i not in image],
        roi_token_prune=roi is not None, roi_prune_start_block=(roi or (1, 0))[0], roi_prune_halo=(roi or (1, 0))[1],
        low_memory_weights=False,
        f_opts={'chunk_pool': THREADS, 'roi_global': True, 'lean_io': True, 'decode_max_dim': 768})
    t = time.perf_counter()
    runner.load()
    runner.prepare_execution()
    nap = time.perf_counter() - t
    assert [i for i, b in enumerate(runner.model.encoder.patch_encoder.blocks) if not isinstance(b, torch.nn.Identity)] == patch
    man = json.loads((ROOT / 'input_manifest.json').read_text(encoding='utf-8'))
    assert runner.checkpoint_sha256 == man['checkpoint_sha256']
    cfs = sorted((ROOT / 'configs_T').glob('*.json'))
    out = dict(variant=variant, vong=vong, nap_s=nap, rows=[], errors=[], torch=torch.__version__, threads=THREADS)
    for i, cf in enumerate([cfs[0]] + cfs):          # luot dau la khoi dong, bo di
        try:
            t = time.perf_counter()
            r = core.run_pipeline(cf, runner=runner, output_dir=False)
            wall = time.perf_counter() - t
            if i == 0:
                out['khoi_dong_s'] = wall
                continue
            out['rows'].append(dict(key=cf.stem, wall_s=wall, inflight_s=r.get('inflight_drone_latency_sec'),
                                    total_s=r.get('total_pipeline_sec'), geometry_s=r.get('geometry_solver_sec'),
                                    z=[x['depth_z_m'] for x in r['landmarks']]))
            print(variant, vong, cf.stem, round(wall, 2), r.get('inflight_drone_latency_sec'), flush=True)
        except Exception as exc:
            traceback.print_exc()
            out['errors'].append(dict(config=cf.name, error=repr(exc)))
    out['peak_rss_mib'] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024
    (ROOT / 'do' / f'{variant}_{vong}.json').write_text(json.dumps(out), encoding='utf-8')


def main():
    (ROOT / 'do').mkdir(exist_ok=True)
    cpu = subprocess.run(['lscpu'], capture_output=True, text=True).stdout
    mem = Path('/proc/meminfo').read_text().splitlines()[0]
    (ROOT / 'do' / 'may.json').write_text(json.dumps(dict(lscpu=cpu, mem=mem, cpu_count=os.cpu_count(), platform=platform.platform())), encoding='utf-8')
    for v in range(SO_VONG):
        for bien in (('p6_early', 'p24_late') if v % 2 == 0 else ('p24_late', 'p6_early')):
            print('START', v, bien, flush=True)
            with (ROOT / 'do' / f'{bien}_{v}.log').open('w') as log:
                code = subprocess.run([sys.executable, str(ROOT / 'do_lap.py'), '--worker', bien, str(v)],
                                      stdout=log, stderr=subprocess.STDOUT, cwd=str(ROOT)).returncode
            print('FINISHED' if code == 0 else 'FAILED', v, bien, flush=True)
    subprocess.run(['zip', '-qr', '/content/do.zip', 'do'], cwd=str(ROOT), check=True)
    print('XONG 1', flush=True)


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == '--worker':
        worker(sys.argv[2], int(sys.argv[3]))
    else:
        main()
