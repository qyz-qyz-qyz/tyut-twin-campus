"""Fit the flat web plan to the user's annotated screenshot, in pixel centres.
No latitude / longitude, survey scale or terrain accuracy is inferred.
"""
import json, math, sys
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy import ndimage
root=Path(__file__).resolve().parents[1]
out=root/'output'/'导览校核'
img=Image.open(root/'refs'/'明向-用户红框.png').convert('RGB')
meta=json.loads((root/'generated'/'mx.json').read_text('utf8'))
r,g,b=np.asarray(img,dtype=np.int32).transpose(2,0,1)
def components(mask,minimum):
    lab,count=ndimage.label(mask)
    result=[]
    for i,part in enumerate(ndimage.find_objects(lab),1):
        if (lab[part]==i).sum()>=minimum:
            result.append(ndimage.center_of_mass(mask,lab,i)[::-1])
    return np.array(result)
dots=components((b-r>95)&(b-g>28)&(r<35),26)
rect=components((r>210)&(g<110)&(b<110),30)
# This image has two empty red squares and two labels to their right.
red=sorted([p for p in rect if 385<p[0]<420],key=lambda p:p[1])
assert len(red)==2
# Match the 38 other labelled blue pins. Only their order in the original
# image is used, so changing a model coordinate can never move a red target.
order=('northdorm borui arts garden westtrack easttrack hall gallery promenade - lake '
       'westpav stonebridge activity eastpav westdorm arch jingya xingmian xingyuan '
       'xingsi library - east xingzhi auditorium west xingdorm xingyi eastdorm axis '
       'arena archives twins tech pool circle tennis bridge gate').split()
assert len(order)==len(dots)
# The two track markers lie under the user's red lettering. Use them as
# independent check points, not as controls.
holdout={'westtrack','easttrack'}
keys=[k for k in order if k!='-' and k not in holdout]
a=[];v=[]
for tag,(u,t) in zip(order,dots):
    if tag=='-' or tag in holdout:continue
    x,y=meta['places'][tag][:2]
    a.extend([[1,0,x],[0,1,-y]]);v.extend([u,t])
ox,oy,s=np.linalg.lstsq(a,v,rcond=None)[0]
def project(x,y,*z):return np.array([ox+s*x,oy-s*y])
errors=np.linalg.norm((np.array(a)@[ox,oy,s]-v).reshape(-1,2),axis=1)
report=dict(controls=len(keys),offset=[ox,oy],pixels_per_model_metre=s,rmse_px=float(np.sqrt(np.mean(errors**2))),max_error_px=float(errors.max()),targets={})
report['track_validation_px']={k:float(np.linalg.norm(project(*meta['places'][k])-pos)) for k,pos in zip(order,dots) if k in holdout}
print('largest residuals',sorted(zip(np.round(errors,3).tolist(),keys),reverse=True)[:6])
for key,(u,t) in zip(['mxgate','clock'],red):
    x,y=(u-ox)/s,(oy-t)/s
    pt=project(*meta['places'][key])
    report['targets'][key]=dict(red_px=[u,t],target_world_m=[x,y],target_plan_px=[610+x/1.045,690-y/1.045],actual_px=pt.tolist(),residual_px=math.hypot(u-pt[0],t-pt[1]))
print(json.dumps(report,ensure_ascii=False,indent=2))
if '--report' in sys.argv:
    assert report['rmse_px']<.4 and errors.max()<.8
    assert all(t['residual_px']<.18 for t in report['targets'].values())
    (out/'红框复核.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),'utf8')
    im=img.resize((img.width*3,img.height*3),Image.Resampling.LANCZOS)
    d=ImageDraw.Draw(im)
    f=ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc',35)
    small=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',26)
    for k,t in zip(['眀向庙','钟楼'],report['targets'].values()):
        x,y=[int(round((v+.5)*3)) for v in t['actual_px']]
        d.ellipse((x-13,y-13,x+13,y+13),'#047354','white',4)
        d.line((x+9,y-9,x+95,y-75,x+342,y-75),'#06583f',5)
        d.rounded_rectangle((x+76,y-140,x+461,y-69),12,fill='#06583f')
        d.text((x+94,y-131),k+'  ·  新模型中心',font=f,fill='white')
    proof=Image.new('RGB',(im.width,im.height+150),'#f4f6f2')
    proof.paste(im,(0,0))
    d=ImageDraw.Draw(proof)
    d.text((85,im.height+20),'红框为用户标注，绿色圆点为新模型坐标在原截图中的投影。其余蓝点为旧版截图，供对照。',font=f,fill='#122e42')
    d.text((85,im.height+83),f'以 {len(keys)} 个未移动地标拟合平面图。像素误差只反映与截图的吻合程度，实际位置和建筑朝向需实测。',font=small,fill='#385465')
    proof.resize((1302,1499),Image.Resampling.LANCZOS).save(out/'红框复核.png')