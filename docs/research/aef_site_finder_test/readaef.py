import csv, numpy as np, rasterio, time
from rasterio.windows import Window
from rasterio.transform import Affine
from pyproj import Transformer
ROWS=list(csv.DictReader(open('india.csv')))
ENV=dict(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR', GDAL_HTTP_MULTIRANGE='YES', GDAL_HTTP_MERGE_CONSECUTIVE_RANGES='YES', GDAL_CACHEMAX=512)
def read(lon,lat,year,half_m):
    """Unit-length 64-d embeddings, north-up, for a square of side 2*half_m around (lon,lat).
    Returns v (H,W,64) float32 with NaN where masked, north-up Affine, crs."""
    for r in ROWS:
        if int(r['year'])!=year or not (float(r['w'])<=lon<=float(r['e']) and float(r['s'])<=lat<=float(r['n'])): continue
        crs=r['crs']; x,y=Transformer.from_crs('EPSG:4326',crs,always_xy=True).transform(lon,lat)
        if not (float(r['utm_west'])+half_m<=x<=float(r['utm_east'])-half_m and float(r['utm_south'])+half_m<=y<=float(r['utm_north'])-half_m): continue
        p='/vsicurl/'+r['path'].replace('s3://us-west-2.opendata.source.coop/','https://data.source.coop/')
        with rasterio.Env(**ENV), rasterio.open(p) as ds:
            t=ds.transform; assert t.e>0  # bottom-up file
            c0=int((x-half_m-t.c)//t.a); r0=int((y-half_m-t.f)//t.e); n=int(2*half_m//10)
            raw=ds.read(window=Window(c0,r0,n,n)).astype(np.float32)[:, ::-1, :]   # flip to north-up
        north=t.f+(r0+n)*t.e; west=t.c+c0*t.a
        raw=np.moveaxis(raw,0,-1); bad=raw[...,0]==-128
        v=np.sign(raw)*(raw/127.5)**2; v[bad]=np.nan
        return v, Affine(10,0,west,0,-10,north), crs
    raise LookupError((lon,lat,year))
if __name__=='__main__':
    t=time.time(); v,tr,crs=read(77.3285,28.6238,2018,1500); print(v.shape,crs,tr.c,tr.f,round(time.time()-t,1),'s norm',np.nanmean(np.linalg.norm(v,axis=-1)))
