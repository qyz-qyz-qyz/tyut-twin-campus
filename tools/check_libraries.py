"""Check signed floor rings, avatar clearance, camera positions and zones."""
from pathlib import Path
import sys, json,gzip
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT.parent/'TYUT-Grand'/'.work'/'lib'))
import numpy as np
from scipy import ndimage
from shapely.geometry import Polygon,Point
from shapely.ops import unary_union
from PIL import Image,ImageDraw,ImageFont
out=ROOT/'output'/'导览校核'
source=ROOT/'generated'/'libraries'
sheet=Image.new('RGB',(1660,5*571),'#edeee8')
font=ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc',21)
fmt=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',15)
summary={};errs=[]
for j,p in enumerate(sorted(source.glob('*.gz'))):
    q=json.loads(gzip.decompress(p.read_bytes()))
    x0,y0,x1,y1=q['bounds']
    polygons=[Polygon(border[0],border[1:]) for border in q['polygons']]
    k=10
    shape=(int((x1-x0)*k)+4,int((y1-y0)*k)+4)
    pt=lambda x,y:(round(2+(x-x0)*k),round(2+(y1-y)*k))
    mask=Image.new('L',shape,0)
    draw=ImageDraw.Draw(mask)
    im=Image.new('RGB',shape,'#d7e6e8');d=ImageDraw.Draw(im)
    for poly in q['polygons']:
        for i,arr in enumerate(poly):
            points=[pt(*v) for v in arr]
            draw.polygon(points,fill=int(i==0))
            d.polygon(points,fill='#f9f7ee' if i==0 else '#d7e6e8',outline='#284655',width=3)
    nav=ndimage.distance_transform_edt(np.asarray(mask))>=.38*k
    for _,u,v,w,h,tall in q['blocks']:
        a,b=pt(u-w/2,v+h/2);c,e=pt(u+w/2,v-h/2)
        d.rectangle([a,b,c,e],fill='#936249' if tall else '#cbb180')
        nav[max(0,b-2):e+3,max(0,a-2):c+3]=False
    labels,count=ndimage.label(nav)
    reachable=set()
    def check(title,x,y,r=0,origin=False):
        a,b=pt(x,y)
        t=int(labels[b,a])
        if t and origin:reachable.add(t)
        color='#127562'
        if not t or t not in reachable:
            yy,xx=np.where(np.isin(labels,list(reachable)) if not origin else nav)
            dist=np.hypot(xx-a,yy-b)/k;ind=np.argmin(dist)
            if dist[ind]>r:
                near=[round(x+(xx[ind]-a)/k,2),round(y-(yy[ind]-b)/k,2)]
                errs.append((q['plate'],title,[x,y],t,near,round(float(dist[ind]),2)))
                color='#e32e18'
        if title not in ('sit','book','levels','exit'):
            d.ellipse([a-6,b-6,a+6,b+6],fill=color,outline='white')
    check('start',*q['start'][:2],origin=True)
    for entry in q['zones']:
        check(entry['name'],entry['x'],entry['y'],origin=entry['name']=='报告厅')
    check('camera',*q['views'][q['plate']][0][:2])
    for action in q['actions']:
        check(action[1],action[2],action[3],action[4])
    summary[q['plate']]=dict(nav_area_est=round(float(np.isin(labels,list(reachable)).sum())/(k*k),1),islands=len(reachable),outlines=len(polygons),holes=sum(len(g.interiors) for g in polygons),zones=len(q['zones']),objects=len(q['solids']),actions=len(q['actions']))
    im.thumbnail((800,512),Image.Resampling.LANCZOS)
    x=(j%2)*830;y=(j//2)*571
    sheet.paste(im,(x+(830-im.width)//2,y+46))
    ImageDraw.Draw(sheet).text((x+36,y+13),q['plate']+'   '+q['title'],font=font,fill='#203f48')
print('Errors:',len(errs))
for r in errs:print(r)
print('Objects',sum(v['objects'] for v in summary.values()),'zones',sum(v['zones'] for v in summary.values()))
(out/'两馆楼层复核.json').write_text(json.dumps(dict(floors=summary,errors=errs),ensure_ascii=False,indent=2),'utf8')
sheet.save(out/'两馆楼层复核.jpg',quality=94)
sheet.thumbnail((1170,1700));sheet.save(out/'两馆楼层缩略.jpg',quality=90)
if errs:sys.exit(1)
