"""Trace the two gold inscriptions from the local enlarged DJI 0218 frame crops."""
import json
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT.parent/'TYUT-Grand'/'.work'/'lib'))
import numpy as np
from PIL import Image
from shapely import box, unary_union
p=ROOT/'实地补拍/校准索引/巡拍分镜/plaques.jpg'
out={}
with Image.open(p) as im:
    for side, bounds in [('0218-220',(255,54,394,131)),('0218-244',(256,265,394,346))]:
        rgb=np.asarray(im.crop(bounds).convert('RGB'),dtype=np.float32)
        r,g,b=rgb.transpose(2,0,1)
        keep=(r>145)&(g>107)&(b+.13*r<r)&(r>b*1.145)
        shapes=[]
        for y,line in enumerate(keep):
            edges,=np.where(np.diff(np.r_[False,line,False]))
            for x,x1 in edges.reshape(-1,2):
                shapes.append(box(x,-y-1,x1,-y))
        shape=unary_union(shapes).buffer(.6).buffer(-.52).simplify(.69)
        out[side]=[[[[round((x-69)/196,5),round((y+40)/196,5)] for x,y in list(ring.coords)[:-1]]
                    for ring in [a.exterior,*a.interiors]] for a in getattr(shape,'geoms',[shape]) if a.area>4]
        print(side,len(out[side]),int(keep.sum()))
(ROOT/'model/field_glyphs.json').write_text(json.dumps(out,separators=(',',':')),encoding='utf8')

