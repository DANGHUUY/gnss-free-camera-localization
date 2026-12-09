import json,sys,numpy as np
d=json.load(open(sys.argv[1],encoding='utf-8'))
rows=[]
def ang(P):
    a=[]
    for i in range(3):
        u=P[(i+1)%3]-P[i]; v=P[(i+2)%3]-P[i]
        a.append(np.degrees(np.arccos(np.clip(u@v/np.linalg.norm(u)/np.linalg.norm(v),-1,1))))
    return min(a)
for img,r in d['muc3_raw']['bang2'].items():
    L=r['landmarks']
    for t in r['triplets']:
        ix=t['indices']; px=np.array([L[i]['pixel_uv'] for i in ix],float); g=np.array([L[i]['enu_m'][:2] for i in ix],float)
        m=t['methods']; dep=np.array([r['depth']['p24_late'][i] for i in ix])
        rows.append(dict(img=img,site=r['site'],diff=m['p24_late']['error']-m['hang']['error'],e24=m['p24_late']['error'],ec=m['hang']['error'],
          goc_matdat=ang(g),goc_anh=ang(px),be_ngang_anh=np.ptp(px[:,0])/r['size_wh'][0],chenh_do_sau=dep.max()/dep.min()))
def summ(sel):
    im={}
    for x in sel: im.setdefault(x['img'],[]).append(x)
    f=lambda k:np.mean([np.mean([y[k] for y in v]) for v in im.values()])
    return f"bo={len(sel):3d} anh={len(im):2d} de_xuat={f('e24'):6.2f} hang={f('ec'):6.2f} hieu={f('diff'):+6.2f}"
print("tat ca",summ(rows))
for k in ('goc_matdat','goc_anh','be_ngang_anh','chenh_do_sau'):
    v=np.array([x[k] for x in rows]); q=np.quantile(v,[1/3,2/3])
    print(k,"nguong",q.round(2))
    for name,c in (("thap",v<=q[0]),("giua",(v>q[0])&(v<=q[1])),("cao",v>q[1])):
        print("  ",name,summ([x for x,f in zip(rows,c) if f]))
print("theo vi tri")
for s in sorted({x['site'] for x in rows}): print(" ",s,summ([x for x in rows if x['site']==s]))
big=sorted(rows,key=lambda x:x['diff'])
tot=sum(x['diff'] for x in rows)
print("tong hieu",round(tot,1),"10 bo loi nhat",round(sum(x['diff'] for x in big[:10]),1))
print("so bo de xuat tot hon >1m",sum(x['diff']<-1 for x in rows),"kem hon >1m",sum(x['diff']>1 for x in rows))
