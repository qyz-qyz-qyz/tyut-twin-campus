"""Local plan rectification and before/after overlays. Not a ground control survey."""
import numpy as np,json,sys
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'output'/'导览校核'
OUT.mkdir(exist_ok=True,parents=True)
# Four perimeter guides at the inner roads. Source is the supplied photo, 1280 x 1707.
def rectify():
    src=Image.open(ROOT/'refs/778666b87878dba4e8ba09c2fd9acb37.jpg').convert('RGB')
    print('Source',src.size)
    dest=[(104,278),(1023,278),(1023,1283),(104,1283)]
    orig=[(73,583),(1139,592),(1052,1570),(149,1561)]
    A=[];b=[]
    for (x,y),(u,v) in zip(dest,orig):
        A.extend([[x,y,1,0,0,0,-u*x,-u*y],[0,0,0,x,y,1,-v*x,-v*y]])
        b.extend([u,v])
    coeff=np.linalg.solve(A,b)
    return src.transform((1137,1380),Image.Transform.PERSPECTIVE,coeff,Image.Resampling.BICUBIC)
def px(p):return (round(610+p[0]/1.045),round(690-p[1]/1.045))
def overlay(src,tag):
    meta=json.loads(((OUT/'draft.json') if tag=='draft' else ROOT/'generated'/'mx.json').read_text('utf8'))
    im=src.copy()
    d=ImageDraw.Draw(im,'RGBA')
    for k,*paths in meta['polys']:
        if k not in ('house','field','court','road'):continue
        for path in paths:
            d.polygon(list(map(px,path)),fill=(30,205,251,58) if k!='road' else (242,146,20,119),outline=(0,255,255,255) if k!='road' else (255,219,118,230))
    for path in meta['roads']:d.line(list(map(px,path)),fill=(255,50,20),width=2)
    for k,pos in meta['places'].items():
        x,y=px(pos)
        d.ellipse((x-4,y-4,x+4,y+4),fill='white',outline='black')
    im.save(OUT/(tag+'.jpg'),quality=96)
def grid(src):
    d=ImageDraw.Draw(src,'RGBA')
    font=ImageFont.truetype('C:/Windows/Fonts/consola.ttf',13)
    for x in range(100,1100,25):
        d.line((x,0,x,1380),fill=(35,239,204,170 if x%100==0 else 66))
        if x%50==0:
            for y in range(0,1361,200):d.text((x+1,y+1),str(x),font=font,fill='white',stroke_width=1,stroke_fill='black')
    for y in range(0,1381,25):
        d.line((0,y,1137,y),fill=(255,224,60,170 if y%100==0 else 70))
        if y%50==0:
            for x in range(50,1101,250):d.text((x,y-14),str(y),font=font,fill='white',stroke_width=1,stroke_fill='black')
    src.save(OUT/'grid.jpg',quality=97)
if __name__=='__main__':
    src=rectify()
    src.save(OUT/'plan.jpg',quality=97)
    overlay(src,sys.argv[1] if len(sys.argv)>1 else 'before')
    grid(src)
