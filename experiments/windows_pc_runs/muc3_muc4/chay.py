"""Frozen experiment. python -B chay.py; no model import/inference."""
import os
for var in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):
    os.environ[var]='1'
import sys
from pathlib import Path
import json
from hashlib import sha256
from itertools import combinations
from time import monotonic
import math
if sys.platform=='win32':
    import ctypes
    ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x00004000)
else:
    os.nice(10)
    if hasattr(os,'sched_getaffinity'):
        indices=sorted(os.sched_getaffinity(0))
        os.sched_setaffinity(0,{indices[0]})
import numpy as np
import scipy,cv2
import phuong_phap as pp
import bo_giai_bat_tat as patched
cv2.setNumThreads(1)
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
inp=json.loads((HERE/'DAU_VAO.json').read_text(encoding='utf-8-sig'))
assert sha256((HERE/'QUY_TAC.md').read_bytes()).hexdigest().upper()==inp['rule_sha']
orig=pp.nap_bo_giai(HERE/'google_colab_v3.py')
assert sha256((HERE/'google_colab_v3.py').read_bytes()).hexdigest().upper()==inp['hashes']['V7_Pro/app/google_colab_v3.py']
cohorts=inp['cohorts']
s3=('p24_late','p6_early','hang','ideal','pnp')
s4=('p24_late','day_du','p6_early','hang')
flags=('11','01','10','00')
choices=('max_area','min_angle','min_ground_edge','ground_area')
seed=20261205
start=monotonic()
out=dict(status='running',rule_sha=inp['rule_sha'],input_hashes=inp['hashes'],coverage=inp['coverage'],
         sites_reference=inp['sites'],env=dict(python=sys.version,numpy=np.__version__,scipy=scipy.__version__,cv2=cv2.__version__,
                                               threads=1,seed=seed,bootstrap=10000),
         replay={},muc3={},muc3_raw={},muc4={},muc4_raw={})
def save():
    temp=HERE/'KET_QUA.json.partial'
    temp.write_text(json.dumps(out,ensure_ascii=False,allow_nan=False,indent=2),encoding='utf-8')
    temp.replace(HERE/'KET_QUA.json')
def marker_info(case):
    return {'site':case['site'],'position_gps':case['position_gps'],'reference_ENU':case['ref']['gt_xy'],
            'height':case['ref']['H'],'focal_px':case['ref']['focal_px'],'size_wh':case['ref']['image_size_wh'],
            'landmarks':case['ref']['landmarks'],'depth':case['depth']}
def call(case,source,indices,solver):
    ref=case['ref']
    markers=[ref['landmarks'][i] for i in indices]
    d={**pp.bo_gt(ref),'landmarks':markers}
    gt=np.asarray(ref['gt_xy'])
    if source=='hang':
        z=np.ones(len(markers))
    elif source=='ideal':
        w,h=d['image_size_wh']
        f=d['focal_px']
        pixel=np.array([m['pixel_uv'] for m in markers])
        ray=(pixel-np.array([w/2,h/2]))/f
        enu=np.array([m['enu_m'] for m in markers])
        z=np.linalg.norm(enu-np.r_[gt,d['H']],axis=1)/np.sqrt(1+(ray**2).sum(axis=1))
    elif source=='pnp':
        z=None
    else:
        base=case['depth'][source]
        if base is None or any(base[i] is None for i in indices):
            return {'status':'missing','error':None,'xy':None}
        z=[base[i] for i in indices]
    try:
        if source=='pnp':
            ans=pp.pnp_h(d,False)
            xy=ans['xy']
            diag={'n_valid':ans.get('n_hop_le')}
        else:
            lms=[solver.LandmarkData(id=m['id'],description='',pixel_uv=tuple(m['pixel_uv']),gps=tuple(m['gps']),
                                     enu=np.array(m['enu_m'],float),depth_m=float(depth)) for m,depth in zip(markers,z)]
            ans=solver.solve_camera_position_gauss_newton(lms,d['focal_px'],tuple(d['image_size_wh']),d['H'])
            xy=ans[0][:2]
            diag={k:ans[-1].get(k) for k in ('outlier_removed_id','active_landmark_ids','half_plane_satisfied')}
            if solver is patched and not patched.ENABLE_HALF_PLANE:
                diag['half_plane_satisfied']=None
        if xy is None or not np.all(np.isfinite(xy)):
            return {'status':'failed','error':None,'xy':None}
        return dict(status='ok',error=float(np.linalg.norm(np.asarray(xy)-gt)),xy=list(map(float,xy)),detail=diag)
    except (ValueError,ArithmeticError,np.linalg.LinAlgError) as exc:
        return dict(status='failed',error=None,xy=None,diagnostic=f'{type(exc).__name__}: {exc}')
def complete_cases(case):
    return tuple(range(len(case['ref']['landmarks'])))
def stats(rows):
    es=[r['error'] for r in rows if r['status']=='ok']
    return dict(n=len(rows),ok=len(es),missing=sum(r['status']=='missing' for r in rows),failed=sum(r['status']=='failed' for r in rows),
                mean=float(np.mean(es)) if es else None,median=float(np.median(es)) if es else None,
                p90=float(np.percentile(es,90)) if es else None,max=max(es) if es else None,
                within5=sum(e<=5 for e in es),over20=sum(e>20 for e in es))
def pair_stats(vs):
    a=np.array(list(vs),dtype=float)
    if len(a)==0:
        return dict(n=0,mean=None,ci=[None,None])
    rng=np.random.default_rng(seed)
    z=a[rng.integers(0,len(a),(10000,len(a)))].mean(axis=1)
    return dict(n=len(a),mean=float(a.mean()),ci=np.percentile(z,[2.5,97.5]).tolist())
def mean_or_none(xs):
    return float(np.mean(xs)) if len(xs) else None
def reduce_photo(rows):
    ok=[r['error'] for r in rows if r['status']=='ok']
    return dict(status='ok' if ok else ('failed' if any(r['status']=='failed' for r in rows) else 'missing'),
                error=mean_or_none(ok))
def gaps_by_photo(rows):
    diffs={key:[] for key in ('hang','pnp')}
    for opts in rows:
        es=opts['methods']
        for key in diffs:
            if es[key]['status']==es['p24_late']['status']=='ok':
                diffs[key].append(es['p24_late']['error']-es[key]['error'])
    return {k:mean_or_none(v) for k,v in diffs.items()}
def choose(case):
    lms=case['ref']['landmarks']
    pts=np.array([m['pixel_uv'] for m in lms],dtype=float)
    grd=np.array([m['enu_m'][:2] for m in lms],dtype=float)
    combos=list(combinations(range(len(lms)),3))
    def twice_area(ps):
        a,b,c=ps
        u=b-a
        v=c-a
        return abs(float(u[0]*v[1]-u[1]*v[0]))
    def min_angle(ps):
        values=[]
        for i in range(3):
            v=ps[(i+1)%3]-ps[i]
            u=ps[(i+2)%3]-ps[i]
            den=np.linalg.norm(v)*np.linalg.norm(u)
            if den==0:
                return 0.
            values.append(float(np.arccos(np.clip(float(v@u)/den,-1,1))))
        return min(values)
    def min_edge(ps):
        return min(float(np.linalg.norm(ps[i]-ps[j])) for i,j in ((0,1),(0,2),(1,2)))
    factors={c:{'max_area':twice_area(pts[list(c)]),'min_angle':min_angle(pts[list(c)]),
                'min_ground_edge':min_edge(grd[list(c)]),'ground_area':twice_area(grd[list(c)])} for c in combos}
    return combos,{k:max(combos,key=lambda c:factors[c][k]) for k in choices},factors

# Mandatory gate runs first using only all-on settings.
cache={}
failures=[]
for cohort,expected in [('bang2',(3.742,3.583)),('A',(4.55,8.22)),('B',(2.42,2.53))]:
    cache[cohort]={s:{} for s in ('p24_late','hang')}
    g=cohorts[cohort]
    out['replay'][cohort]={}
    for source,target in zip(('p24_late','hang'),expected):
        rows={}
        for name,case in g.items():
            idx=complete_cases(case)
            base=call(case,source,idx,orig)
            same=call(case,source,idx,patched)
            distance=(float(np.linalg.norm(np.array(base['xy'])-same['xy']))
                      if base['status']==same['status']=='ok' else None)
            if distance is None or distance>1.e-8:
                failures.append(f'{cohort}/{name}/{source} copy vs original: {distance}')
            rows[name]=dict(original=base,copy=same,delta_xy=distance,stored=case['expected'][source])
            cache[cohort][source][name]=same
        measured=stats([r['original'] for r in rows.values()])
        deviations=[abs(r['original']['error']-r['stored']) for r in rows.values() if r['original']['status']=='ok']
        out['replay'][cohort][source]=dict(target=target,mean=measured['mean'],n=measured['ok'],
                                           max_abs_vs_stored=max(deviations,default=None),cases=rows)
        if measured['ok']!=15 or abs(measured['mean']-target)>0.01:
            failures.append(f'{cohort}/{source}: {measured["mean"]} vs {target}, n={measured["ok"]}')
    print('REPLAY',cohort,[(k,v['mean']) for k,v in out['replay'][cohort].items()],flush=True)
if failures:
    out.update(status='replay_failed',failures=failures)
    save()
    sys.exit(2)
out['status']='replay_ok'
save()

# Run and retain every distinct case. Reuse identical solves across selection modes and matching exposures.
raw={}
for name,case in cohorts['bang2'].items():
    def result(indices):
        if len(indices)>3:
            methods={s:(cache['bang2'][s][name] if s in cache['bang2'] else call(case,s,indices,orig)) for s in s3}
        else:
            methods={s:call(case,s,indices,orig) for s in s3}
        return dict(indices=[i for i in indices],ids=[case['ref']['landmarks'][i]['id'] for i in indices],methods=methods)
    possible,chosen,geometry=choose(case)
    all_cases=[result(idx) for idx in possible]
    for idx,rec in zip(possible,all_cases):
        rec['geometry_scores']=geometry[idx]
    raw[name]=dict(**marker_info(case),full=result(complete_cases(case)),triplets=all_cases,
                   selected={k:possible.index(idx) for k,idx in chosen.items()})
    print('MUC3',name,len(possible),flush=True)
out['muc3_raw']['bang2']=raw
out['muc3_raw']['lap_A']={name:c['shared_key'] for name,c in cohorts['lap_A'].items()}

def part_and_gaps(dataset,mode):
    metrics={}
    getrows=lambda row:([row['full']] if mode=='full' else (row['triplets'] if mode=='all' else [row['triplets'][row['selected'][mode]]]))
    for source in s3:
        per_case={k:[row['methods'][source] for row in getrows(p)] for k,p in dataset.items()}
        metrics[source]={'image':stats([reduce_photo(v) for v in per_case.values()]),
                         'case':stats([r for v in per_case.values() for r in v])}
    diff={k:gaps_by_photo(getrows(v)) for k,v in dataset.items()}
    paired={comp:pair_stats(v[comp] for v in diff.values() if v[comp] is not None) for comp in ('hang','pnp')}
    return {'metrics':metrics,'paired':paired},diff

for cohort,dataset in [('bang2',raw),('lap_A',{n:raw[c['shared_key']] for n,c in cohorts['lap_A'].items()})]:
    modes={}
    diffs={}
    for name in ('full','all',*choices):
        modes[name],diffs[name]=part_and_gaps(dataset,name)
    alternatives=('max_area','all')
    def changes(k,subset):
        return [diffs[k][image]['hang']-diffs['full'][image]['hang'] for image in subset
                if diffs[k][image]['hang'] is not None and diffs['full'][image]['hang'] is not None]
    sites={}
    for site in sorted({p['site'] for p in dataset.values()}):
        names=[name for name,p in dataset.items() if p['site']==site]
        sites[site]={'n':len(names),'images':names,'changes':{k:mean_or_none(changes(k,names)) for k in alternatives}}
        for mode in ('full',*alternatives):
            sites[site][mode]={comp:mean_or_none([diffs[mode][n][comp] for n in names if diffs[mode][n][comp] is not None])
                               for comp in ('hang','pnp')}
    out['muc3'][cohort]=dict(modes={k:modes[k] for k in ('full',*alternatives)},
                             changes={k:pair_stats(changes(k,dataset)) for k in alternatives},
                             explore={k:modes[k] for k in choices[1:]},sites=sites)
out['status']='muc3_ok'
save()

for cohort in ('bang2','A','B'):
    cells={}
    seq=cohorts[cohort]
    out['muc4_raw'][cohort]={name:dict(**marker_info(case),methods={}) for name,case in seq.items()}
    for source in s4:
        cells[source]={}
        baseline={}
        for flag in flags:
            patched.ENABLE_HALF_PLANE=(flag[0]=='1')
            patched.ENABLE_EXTRA_RINGS=(flag[1]=='1')
            rows={}
            for name,case in seq.items():
                rec=(cache[cohort][source][name] if flag=='11' and source in cache[cohort]
                     else call(case,source,complete_cases(case),patched))
                rows[name]=rec
                out['muc4_raw'][cohort][name]['methods'].setdefault(source,{})[flag]=rec
            if flag=='11':
                baseline=rows
            changes4=[]
            shifted=[]
            same=0
            for name,rec in rows.items():
                old=baseline[name]
                if rec['status']==old['status']=='ok':
                    delta=rec['error']-old['error']
                    shift=float(np.linalg.norm(np.array(rec['xy'])-old['xy']))
                    changes4.append(delta)
                    rec['shift_m']=shift
                    rec['delta_m']=delta
                    same+=int(shift<=1e-6)
                    if shift>1:
                        shifted.append(dict(image=name,shift=shift,baseline_error=old['error'],error=rec['error']))
                else:
                    rec['shift_m']=None
                    rec['delta_m']=None
            cells[source][flag]=dict(stats=stats(list(rows.values())),delta=pair_stats(changes4),shifted=shifted,same=same)
        print('MUC4',cohort,source,flush=True)
    out['muc4'][cohort]=cells
    save()
out.update(status='complete',elapsed_s=monotonic()-start)
save()
print('COMPLETE',out['elapsed_s'],flush=True)

