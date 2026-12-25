"""Trace the university's posted crest into the south plaza stonework."""
from geo import *
import mapbox_earcut
import json

source='https://www.tyut.edu.cn/__local/3/CE/C1/B23BD5E11CC416EDD7AB78C50DA_3DE5AEBE_54AB3.jpg'
asset=ROOT/'assets'/'seal.json'

def trace():
    from skimage.measure import find_contours
    from scipy.ndimage import gaussian_filter
    from shapely import Polygon, symmetric_difference_all
    from PIL import Image
    import requests,io
    src=ROOT/'.work'/'visual'/'school-emblem.jpg'
    if not src.is_file():
        r=requests.get(source,timeout=30)
        r.raise_for_status()
        src.parent.mkdir(parents=True,exist_ok=True)
        src.write_bytes(r.content)
    a=np.asarray(Image.open(src).convert('L'),float)
    loops=find_contours(gaussian_filter(a,.52),149)
    s=symmetric_difference_all([Polygon(np.column_stack(((s[:,1]-421.45)/355.25,(417.5-s[:,0])/355.25))).buffer(0)
                                for s in loops if len(s)>4]).simplify(.00084,preserve_topology=True)
    records=[]
    for g in s.geoms:
        if g.area<.000008:continue
        records.append([np.array(l.coords[:-1]).round(6).tolist() for l in [g.exterior,*g.interiors]])
    asset.write_text(json.dumps({'source':source,'loops':records},separators=(',',':')),encoding='utf8')
    print('Contours',len(loops),'stone pieces',len(records),'points',sum(len(c) for p in records for c in p))

def pavement():
    with loc(0,-22,.048,name='South gate seal'):
        r=10.47
        cyl(0,0,.012,r+.42,.022,'e4ddcf',CONC,n=320)
        ring(0,0,.024,r+.412,.095,.023,'ad8955',BRASS,n=320)
        mesh=Surface()
        for chain in json.loads(asset.read_text(encoding='utf8'))['loops']:
            points=np.concatenate([np.array(c)*r for c in chain],axis=0)
            ends=np.cumsum(list(map(len,chain))).astype('u4')
            tris=mapbox_earcut.triangulate_float64(points,ends)
            off=len(mesh.v)
            mesh.v.extend((x,y,.047,0.,0.,1.,0.,0.) for x,y in points)
            mesh.i.extend(off+int(i) for i in tris)
            start=0
            for end in ends:
                for i in range(start,end):
                    x,y=points[i]
                    a,b=points[i+1 if i+1<end else start]
                    mesh.quad((x,y,.024),(a,b,.024),(a,b,.047),(x,y,.047))
                start=end
        put(mesh.build('TYUT 1902'),0,0,0,1,1,1,'253952',INK)
if __name__=='__main__':trace()
