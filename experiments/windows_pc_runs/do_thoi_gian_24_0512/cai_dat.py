# Chay tren Colab: ghep manh, kiem hash, tao cau hinh nhan xanh, cai goi, tai checkpoint, khoi chay nen do_lap.py
import hashlib, json, shutil, subprocess, sys, zipfile
from pathlib import Path

root = Path('/content/s24'); root.mkdir(exist_ok=True)
parts = sorted(Path('/content').glob('bm.part[0-9][0-9][0-9]'))
print('PARTS', len(parts), flush=True)
z = Path('/content/bundle.zip')
with z.open('wb') as out:
    for p in parts:
        out.write(p.read_bytes())
zipfile.ZipFile(z).extractall(root)
man = json.loads((root / 'input_manifest.json').read_text(encoding='utf-8'))
for x in man['inputs']:
    assert hashlib.sha256((root / 'images' / x['image']).read_bytes()).hexdigest() == x['image_sha256'], x['image']
assert hashlib.sha256((root / 'google_colab_v3.py').read_bytes()).hexdigest() == man['source_sha256']
print('INPUT_HASH_OK', len(man['inputs']), flush=True)

# cau hinh T = cau hinh bo A trong goi, thay diem anh bang nhan xanh (khop theo GPS moc)
xanh = {e['key']: e for e in json.loads(Path('/content/dau_vao_xanh.json').read_text(encoding='utf-8'))['bo']['S3']}
(root / 'configs_T').mkdir(exist_ok=True)
doi = 0
for cf in sorted((root / 'configs_A').glob('*.json')):
    c = json.loads(cf.read_text(encoding='utf-8'))
    e = xanh[cf.stem]
    by = {tuple(round(v, 7) for v in l['gps'][:2]): l['pixel_uv'] for l in e['ref']['landmarks']}
    for l in c['landmarks']:
        p = by[tuple(round(v, 7) for v in l['gps'][:2])]
        doi += int(max(abs(a - b) for a, b in zip(p, l['pixel'])) > 0.05)
        l['pixel'] = p
    assert abs(c['camera_height_m'] - e['ref']['H']) < 1e-9, cf.stem
    (root / 'configs_T' / cf.name).write_text(json.dumps(c, ensure_ascii=False, indent=1), encoding='utf-8')
print('CONFIGS_T', len(list((root / 'configs_T').glob('*.json'))), 'diem doi', doi, flush=True)

subprocess.run([sys.executable, '-m', 'pip', 'install', '--quiet', 'pillow-heif', 'timm==1.0.30'], check=True)
ck = root / 'depth_pro.pt'
if not ck.exists():
    subprocess.run(['wget', '-q', '--timeout=60', '--tries=3', '-O', str(ck),
                    'https://ml-site.cdn-apple.com/models/depth-pro/depth_pro.pt'], check=True)
with ck.open('rb') as f:
    got = hashlib.file_digest(f, 'sha256').hexdigest()
assert got == man['checkpoint_sha256'], got
print('CHECKPOINT_HASH_OK', flush=True)
shutil.copy('/content/do_lap.py', root / 'do_lap.py')
log = open(root / 'run.log', 'w')
p = subprocess.Popen([sys.executable, '-u', str(root / 'do_lap.py')], stdout=log, stderr=subprocess.STDOUT,
                     cwd=str(root), start_new_session=True)
print('STARTED pid', p.pid)
