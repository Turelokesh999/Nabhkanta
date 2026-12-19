import json,numpy as np,sys
from scipy import ndimage
sys.argv=['x','2018']; exec(open('evaluate.py').read().split('rng=np.random')[0])   # reuse loading (S, G)
print(f'{"site":22}{"acres":>7}{"dist_m":>8}{"in%":>6}')
res=[]
for slug,s in S.items():
    try: ps=np.load(f'cache/prob_{slug}_2018.npy').astype(np.float32)
    except FileNotFoundError: res.append((slug,s['acres'],None,0)); continue
    lab,n=ndimage.label(ps>0.5); idx=np.arange(1,n+1)
    mass=ndimage.sum(ps,lab,idx); size=ndimage.sum(np.ones_like(ps),lab,idx); keep=size>=20
    if not keep.any(): res.append((slug,s['acres'],None,0)); continue
    top=lab==idx[keep][np.argmax(mass[keep])]
    peak=np.unravel_index(np.argmax(np.where(top,ps,-1)),ps.shape)        # the single best spot of the top blob
    d=ndimage.distance_transform_edt(~s['inside'])*10
    res.append((slug,s['acres'],float(d[peak]),(top&s['inside']).sum()/top.sum()))
for r in sorted(res,key=lambda r:-r[1]): print(f'{r[0]:22}{r[1]:7.1f}{(str(round(r[2])) if r[2] is not None else "-"):>8}{r[3]*100:6.0f}')
ok=[r for r in res if r[2] is not None and r[2]<=100]
print(f'\nBest spot within 100 m of the real dump: {len(ok)}/{len(res)}')
for lim in (25,50):
    b=[r for r in res if r[1]>=lim]; print(f'  sites >= {lim} acres: {sum(1 for r in b if r[2] is not None and r[2]<=100)}/{len(b)}')
