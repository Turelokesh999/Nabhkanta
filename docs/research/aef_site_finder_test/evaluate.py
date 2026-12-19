"""Leave-one-site-out: can a linear probe on AlphaEarth embeddings find a known dump inside a 6 km box?"""
import json, sys, numpy as np
from pyproj import Transformer
from rasterio.features import rasterize
from rasterio.transform import Affine
from scipy import ndimage
from sklearn.linear_model import LogisticRegression
YEAR=int(sys.argv[1]) if len(sys.argv)>1 else 2018
G={f['properties']['slug']:f for f in json.load(open('boundaries.geojson',encoding='utf-8'))['features']}
def reproj(geom,crs):
    T=Transformer.from_crs('EPSG:4326',crs,always_xy=True)
    def w(c): return [T.transform(*c)] if False else (list(T.transform(c[0],c[1])) if isinstance(c[0],(int,float)) else [w(x) for x in c])
    return {'type':geom['type'],'coordinates':w(geom['coordinates'])}
S={}
for slug in G:
    try: z=np.load(f'cache/{slug}_{YEAR}.npz',allow_pickle=True)
    except FileNotFoundError: continue
    v=z['v'].astype(np.float32); tr=Affine(*z['tr']); crs=str(z['crs'])
    inside=rasterize([reproj(G[slug]['geometry'],crs)],out_shape=v.shape[:2],transform=tr).astype(bool)
    d=ndimage.distance_transform_edt(~inside)*10
    ok=~np.isnan(v[...,0])
    S[slug]=dict(v=v,inside=inside&ok,ring=(d>200)&(d<1000)&ok,ok=ok,acres=inside.sum()*100/4046.86)
print(len(S),'sites loaded')
rng=np.random.default_rng(0)
def sample(m,k):
    i=np.flatnonzero(m.ravel()); return rng.choice(i,min(k,len(i)),replace=False)
rows=[]
for slug,s in S.items():
    X=[];y=[]
    for o,t in S.items():
        if o==slug: continue
        flat=t['v'].reshape(-1,64)
        a=sample(t['inside'],2000); b=sample(t['ring'],2000)
        X+= [flat[a],flat[b]]; y+=[np.ones(len(a)),np.zeros(len(b))]
    clf=LogisticRegression(max_iter=2000,C=1.0).fit(np.vstack(X),np.concatenate(y))
    flat=np.nan_to_num(s['v'].reshape(-1,64)); p=clf.predict_proba(flat)[:,1].reshape(s['v'].shape[:2]); p[~s['ok']]=0
    ps=ndimage.uniform_filter(p,5)
    lab,n=ndimage.label(ps>0.5)
    if n==0: rows.append((slug,False,None,0,0,s['acres'],s['inside'].mean())); continue
    idx=np.arange(1,n+1); mass=ndimage.sum(ps,lab,idx); size=ndimage.sum(np.ones_like(ps),lab,idx)
    keep=size>=20; order=idx[keep][np.argsort(-mass[keep])]
    hit_rank=None
    for k,c in enumerate(order,1):
        if (s['inside']&(lab==c)).any(): hit_rank=k; break
    top=lab==order[0] if len(order) else np.zeros_like(s['inside'])
    iou=(top&s['inside']).sum()/max(1,(top|s['inside']).sum())
    rows.append((slug,hit_rank==1,hit_rank,len(order),round(iou,2),round(s['acres'],1),round(s['inside'].mean(),4)))
    np.save(f'cache/prob_{slug}_{YEAR}.npy',ps.astype(np.float16))
print(f'{"site":14}{"top1":>6}{"rank":>6}{"blobs":>7}{"IoU":>6}{"acres":>8}{"chance":>8}')
for r in sorted(rows,key=lambda r:(r[2] is None, r[2] or 0)): print(f'{r[0]:14}{str(r[1]):>6}{str(r[2]):>6}{r[3]:>7}{r[4]:>6}{r[5]:>8}{r[6]:>8}')
t1=sum(r[1] for r in rows); t3=sum(1 for r in rows if r[2] and r[2]<=3)
print(f'\nTop-1 hits: {t1}/{len(rows)}   in top 3: {t3}/{len(rows)}   mean chance a random spot is on the dump: {np.mean([r[6] for r in rows]):.3%}')
