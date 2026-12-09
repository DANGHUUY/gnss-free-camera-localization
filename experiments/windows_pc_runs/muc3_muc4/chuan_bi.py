"""Assemble only frozen, saved measurements. Run from the experiment directory."""
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
import json
import zipfile
import numpy as np

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
OUT=ROOT/'bài báo/paper-workspace/output'
DATA=HERE.parent
RULE_SHA='9B21BCD5566E9D1B83A40876FFCC5922122A3A1B4A6F1ADBC817464B544A6BC8'
def sha(path):
    return sha256(path.read_bytes()).hexdigest().upper()
def read(path):
    return json.loads(path.read_text(encoding='utf8-sig'))
# Use standard codec name regardless of Python release.
def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))
assert sha(HERE/'QUY_TAC.md')==RULE_SHA
zip_path=OUT/'processing/bang2_diem_cham_moi_colab.zip'
bang2dir=HERE/'bang2_da_luu'
bang2dir.mkdir(exist_ok=True)
with zipfile.ZipFile(zip_path) as z:
    for name in z.namelist():
        assert Path(name).name==name, name
        dst=bang2dir/name
        data=z.read(name)
        if dst.exists():
            assert dst.read_bytes()==data, name
        else:
            dst.write_bytes(data)
manifest=read(bang2dir/'input_manifest.json')
solver=ROOT/'V7_Pro/app/google_colab_v3.py'
methods=ROOT/'tmp/doi_chung_cung_tien_nghiem/ma/phuong_phap.py'
basic=DATA/'buoc1/sau/day_du.json'
gfile=DATA/'nhan_xanh/KET_QUA.json'
height_file=DATA/'kiem_457_544/KET_QUA.json'
s2file=ROOT/'tmp/doi_chung_cung_tien_nghiem/s2_chay_lai_12_92/dau_vao/dau_vao_S2_12_92.json'
fix_file=OUT/'processing/ket_qua_d9_newest_1487_colab.json'
full=read(basic)
assert sha(solver).lower()==manifest['solve_sha256']==full['core_sha256']
geom=full['dau_vao']
green=read(gfile)
heights=read(height_file)['do_cao']
for name, changes in green['doi_diem'].items():
    for marker,(before,after) in changes.items():
        assert geom[name]['moc'][marker]['pixel_uv']==before
        geom[name]['moc'][marker]['pixel_uv']=after

site_reference={'D6':geom['d6 (1).jpg']['camera_gps'],'D9-a':geom['IMG_3646.HEIC']['camera_gps'],
                'D9-b':geom['IMG_3924.HEIC']['camera_gps']}
def geographic_reference(ref):
    origin=min(ref['landmarks'],key=lambda lm:sum(x*x for x in lm['enu_m']))
    assert all(abs(x)<1e-6 for x in origin['enu_m'])
    a=6378137.
    e2=.0066943799901413165
    lat,lon=origin['gps'][:2]
    phi=np.radians(lat)
    v=np.sqrt(1-e2*np.sin(phi)**2)
    E,N=ref['gt_xy']
    return [float(lat+np.degrees(N/(a*(1-e2)/v**3))),float(lon+np.degrees(E/(a*np.cos(phi)/v)))]
def site_for(pos):
    for label,p in site_reference.items():
        if max(abs(x-y) for x,y in zip(pos,p)) < 0.000001:
            return label
    return 'tham chiếu '+('/'.join(f'{v:.6f}' for v in pos))
def sample_native_map(path, wh, pixels):
    with np.load(path) as f:
        z=f['depth_f16'].astype(np.float32)
    h,w=z.shape
    out=[]
    for u,v in pixels:
        x=round((u+.5)*w/wh[0]-.5)
        y=round((v+.5)*h/wh[1]-.5)
        a=z[max(0,y-3):min(h,y+4),max(0,x-3):min(w,x+4)]
        good=a[np.isfinite(a)&(a>0)]
        out.append(float(np.median(good)) if len(good) else None)
    return out

s2={x['stem']:x['ref'] for x in read(s2file)['bo']['S2']}
fix=read(fix_file)['result']['14.87']['b2']
patches={(c['image'],c['id']):c['xanh'] for c in manifest['changes']}
selected={}
for source in ('p24_late','p6_early','p24_none'):
    jr=read(bang2dir/f'{source}.json')
    assert jr['status']=='complete'
    selected[source]={(x['key'],x['label']):x for x in jr['rows']}
cohorts={k:{} for k in ('bang2','A','B','lap_A')}
coverage={}
full_map_files=[]
shared={}
for info in manifest['inputs']:
    key=info['key']
    img=info['image']
    ref=deepcopy(s2[key+'_run_v2' if key.startswith('d6 (') else key])
    assert ref['H']==info['height'] and ref['focal_px']==info['focal_px'] and ref['image_size_wh']==info['image_size_wh'],key
    markers={m['id']:m for m in info['expected_v2']}
    label='xanh' if info['changed'] else 'v2'
    for lm in ref['landmarks']:
        identifier=lm['id']
        hit=markers[identifier]
        assert all(np.allclose(lm[l],hit[r],rtol=0,atol=1e-7) for l,r in [('gps','gps'),('pixel_uv','pixel'),('enu_m','enu')])
        lm['pixel_uv']=patches.get((key,identifier),lm['pixel_uv'])
    z={}
    for source in ('p24_late','p6_early'):
        rec=selected[source][key,label]
        assert rec['landmarks']==[lm['id'] for lm in ref['landmarks']]
        z[source]=rec['depth']
    expected={s:selected[t][key,label]['scores'][s]['pos'] for s,t in [('p24_late','p24_late'),('hang','p24_none')]}
    if key=='d9_newest':
        ref['H']=ref['height_fixed_m']=14.87
        expected={s:fix[s]['pos'] for s in expected}
    pos=geographic_reference(ref)
    saved=None
    if img in geom:
        existing=geom[img]
        same_source=(sha(Path(existing['duong_dan'])).lower()==info['image_sha256'] and
                     existing['kich_thuoc_wh']==ref['image_size_wh'] and existing['f_px']==ref['focal_px'])
        if same_source:
            saved=DATA/'buoc1/ban_do/day_du'/f'{Path(img).stem}.npz'
            if not saved.exists(): saved=None
        if same_source:
            shared[img]=key
    if saved is None:
        z['day_du']=None
    else:
        raw=sample_native_map(saved,ref['image_size_wh'],[lm['pixel_uv'] for lm in ref['landmarks']])
        z['day_du']=raw if all(v is not None for v in raw) else None
        full_map_files.append(saved)
    cohort=dict(ref=ref,depth=z,expected=expected,site=site_for(pos),position_gps=pos,
                label=label,full_map=str(saved.relative_to(ROOT)) if saved else None)
    cohorts['bang2'][key]=cohort

assert len(cohorts['bang2'])==15
for file_name,a in sorted(geom.items()):
    for cohort,group in (('A','A_theo_anh'),('B','B_toi_uu')):
        ids=a['bo'][group]['ids']
        origin=np.asarray(a['moc'][ids[0]]['enu_m'],dtype=float)
        landmarks=[]
        for identifier in ids:
            rec=a['moc'][identifier]
            enu=(np.asarray(rec['enu_m'])[:2]-origin[:2]).tolist()
            landmarks.append(dict(id=identifier,pixel_uv=rec['pixel_uv'],gps=rec['gps'],enu_m=enu+[0.]))
        data=dict(landmarks=landmarks,focal_px=a['f_px'],image_size_wh=a['kich_thuoc_wh'],H=heights[file_name],gt_xy=(-origin[:2]).tolist())
        z={s:green['z_moi'][source][group][file_name] for s,source in [('p24_late','p24_late'),('p6_early','p6_early_de_xuat'),('day_du','day_du')]}
        expected={s:green['anh'][group][file_name]['moi'][f'W1_{source}'] for s,source in [('p24_late','p24_late'),('p6_early','p6_early_de_xuat'),('day_du','day_du'),('hang','hang_so')]}
        cohorts[cohort][file_name]=dict(ref=data,depth=z,expected=expected,site=site_for(a['camera_gps']),position_gps=a['camera_gps'])
    key=shared.get(file_name)
    # The repeat uses exactly the same exposures as the matching Bảng 2 records.
    if key is not None and cohorts['bang2'][key]['ref']['H']==heights[file_name]:
        c=cohorts['bang2'][key]
        ids_gps={tuple(round(float(v),6) for v in m['gps'][:2]):m for m in c['ref']['landmarks']}
        overlaps=[(identifier, ids_gps.get(tuple(round(float(v),6) for v in m['gps'][:2])))
                  for identifier,m in a['moc'].items()]
        overlaps=[(identifier,m) for identifier,m in overlaps if m is not None]
        mismatched=[identifier for identifier,m in overlaps if m['pixel_uv']!=a['moc'][identifier]['pixel_uv']]
        if mismatched:
            coverage[file_name]=dict(included=False,reason='Tọa độ điểm ảnh khác giữa hai nguồn ở các mốc trùng GPS',mismatched=mismatched)
        else:
            cohorts['lap_A'][file_name]=dict(c,shared_key=key)
            coverage[file_name]=dict(included=True,bang2_key=key,overlap_matched=len(overlaps))
    else:
        reason='Không có vector 24 muộn và 6 sớm lưu đúng nội tại và điểm ảnh cho từ bốn mốc'
        if file_name=='IMG_3646.HEIC':
            reason+='; d9_newest cùng ảnh chụp nhưng khác kích thước, tiêu cự và điểm ảnh'
        coverage[file_name]=dict(included=False,reason=reason)
def dump(path,value):
    path.write_text(json.dumps(value,ensure_ascii=False,allow_nan=False,indent=2),encoding='utf8')
assert all(len(cohorts[k])==15 for k in ('A','B'))
input_files=[zip_path,solver,methods,basic,gfile,height_file,s2file,fix_file,*full_map_files]
inp=dict(cohorts=cohorts,coverage=coverage,sites=site_reference,rule_sha=RULE_SHA,
         hashes={f.relative_to(ROOT).as_posix():sha(f) for f in input_files})
dump(HERE/'DAU_VAO.json',inp)
for f in (solver,methods):
    dest=HERE/f.name
    payload=f.read_bytes()
    if dest.exists(): assert dest.read_bytes()==payload
    else: dest.write_bytes(payload)
print({key:len(value) for key,value in cohorts.items()},'Bảng 2 đầy đủ',sum(c['depth']['day_du'] is not None for c in cohorts['bang2'].values()))
print(coverage)


