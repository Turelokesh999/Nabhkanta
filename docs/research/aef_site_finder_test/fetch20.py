import json, numpy as np, os, sys
from concurrent.futures import ThreadPoolExecutor
from readaef import read
G=json.load(open('boundaries.geojson',encoding='utf-8'))['features']
YEAR=int(sys.argv[1]) if len(sys.argv)>1 else 2018
rng=np.random.default_rng(7)
def centroid(g):
    pts=[]; 
    def walk(c):
        if isinstance(c[0],(int,float)): pts.append(c)
        else: [walk(x) for x in c]
    walk(g['coordinates']); a=np.array(pts); return a[:,0].mean(), a[:,1].mean()
jobs=[]
for f in G:
    lon,lat=centroid(f['geometry']); dx,dy=rng.uniform(-1,1,2)*0.018   # up to ~2 km off-centre
    jobs.append((f['properties']['slug'],lon+dx,lat+dy))
json.dump(jobs,open('centres.json','w'))
def go(j):
    slug,lon,lat=j; out=f'cache/{slug}_{YEAR}.npz'
    if os.path.exists(out): return slug+' cached'
    try:
        v,tr,crs=read(lon,lat,YEAR,3000)
        np.savez_compressed(out,v=v.astype(np.float16),tr=np.array(tr)[:6],crs=crs); return slug+' ok'
    except Exception as e: return slug+' FAIL '+repr(e)[:120]
os.makedirs('cache',exist_ok=True)
with ThreadPoolExecutor(5) as ex:
    for m in ex.map(go,jobs): print(m,flush=True)
