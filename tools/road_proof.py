"""Generate a local side-by-side of ground plan geometry and the supplied school sign."""
from footprints import *
from zipfile import ZipFile
from PIL import Image,ImageDraw,ImageFont,ImageOps
from shapely.geometry import box
from compare_plan import OUT,rectify

def face(n,b=False):
    return ImageFont.truetype('C:/Windows/Fonts/msyh'+('bd' if b else '')+'.ttc',n)
def shape(p):
    x,y=p
    return 610+x/1.045,690-y/1.045
def geometry(source):
    layers={}
    for k,coords,*holes in source['polys']:
        geo=Polygon([shape(p) for p in coords],[[shape(p) for p in line] for line in holes]).buffer(0)
        layers.setdefault(k,[]).append(geo)
    streets=unary_union(layers['road'])
    houses=layers['house']
    layers['overlap']=[a.intersection(streets) for a in houses]+[g.intersection(h) for i,g in enumerate(houses) for h in houses[:i] if g.intersects(h)]
    return layers
def paint(meta,region,w,overlay=None,scale=2):
    x0,y0,x1,y1=region
    s=w/(x1-x0)*scale
    size=(w*scale,round((y1-y0)*s))
    if overlay:
        page=overlay.crop(region).resize(size,Image.Resampling.LANCZOS).convert('RGBA')
    else:page=Image.new('RGBA',size,'#e5ead7')
    def local(ring):
        return [((x-x0)*s,(y-y0)*s) for x,y in ring.coords]
    clip=box(*region)
    for k,tint in [('grass','#d3e0c7'),('water','#84bec4'),('paving','#f4f2e7'),('walk','#fffefd'),('field','#99bd88'),('court','#91b8ae'),('road','#4b6275'),('house','#be9573'),('overlap','#df4324')]:
        if overlay and k not in ('road','house'):continue
        layer=Image.new('RGBA',size)
        pen=ImageDraw.Draw(layer)
        for g0 in meta.get(k,[]):
            if not g0.intersects(clip):continue
            geom=g0.intersection(clip)
            for g in getattr(geom,'geoms',[geom]):
                if not hasattr(g,'exterior') or g.is_empty:continue
                fill=tint
                line={'house':'#9a7659','road':'#fbfaf4','overlap':'#c82e19'}.get(k)
                if overlay:
                    fill=(255,197,72,147) if k=='road' else (12,188,217,76)
                    line='#ffc548' if k=='road' else '#5ee9ff'
                pen.polygon(local(g.exterior),fill,outline=line,width=max(1,scale))
                for ring in g.interiors:
                    pen.polygon(local(ring),(0,0,0,0),outline=line,width=max(1,scale))
        page=Image.alpha_composite(page,layer)
    return page.convert('RGB').resize((w,round(size[1]/scale)),Image.Resampling.LANCZOS)
def board():
    now=json.loads((BASE/'generated/mx.json').read_text('utf8'))
    source=BASE/'output/导览牌修订前-工程.zip'
    if not source.exists():source=Path('D:/TYUT-20261219/双校区数字孪生')/source.name
    with ZipFile(source) as archive:
        prev=json.loads(archive.read('generated/mx.json'))
    result=analyze(now,'after')
    assert not result['intersections'] and not result['overlap']
    old=geometry(prev);new=geometry(now)
    plan=rectify()
    paint(new,(90,0,1040,1340),1600,plan).save(OUT/'道路叠合.jpg',quality=96)
    newplan=paint(new,(90,0,1040,1340),2460)
    newplan.save(OUT/'明向路网.png')
    im=Image.new('RGB',(1848,1704),'#f6f8f9')
    d=ImageDraw.Draw(im)
    d.text((36,30),'明向校区   道路与建筑校核',font=face(40,True),fill='#103654')
    d.text((1810,53),'太原理工大学     /     本地模型',font=face(22),fill='#476982',anchor='rm')
    d.text((36,99),'校内导览牌经透视校正，三列按同一范围裁切。红色表示建筑与车道或其他建筑相交。',font=face(21),fill='#435e72')
    for j,title in enumerate(['东门导览牌','修订前','修订后']):
        d.text((36+597*j,157),title,font=face(25,True),fill='#173c5e')
    for j,(region,caption) in enumerate([((342,554,576,767),'行思楼   ·   斜翼退出车道，保留通往图书馆的斜向道路'),((214,657,424,848),'西区宿舍   ·   合并重复楼体，西门大道与环岛贯通')]):
        y=213+672*j
        for i,m in enumerate([None,old,new]):
            tile=paint(m,region,580) if m else plan.crop(region).resize((580,528),Image.Resampling.LANCZOS)
            im.paste(tile,(36+597*i,y))
        d.text((36,y+553),caption,font=face(25,True),fill='#143b57')
        d.line((36,y+622,1812,y+622),fill='#d1dde2',width=2)
    d.text((36,1548),'模型检查',font=face(22,True),fill='#194d6d')
    d.text((181,1548),'明向的建筑平面轮廓无相交，车道未检出穿楼。单独检查台阶、栏杆与桥面通行。',font=face(21),fill='#254963')
    d.text((36,1614),'位置、路宽和未拍摄的标线仍为估算。导览牌为示意图，不能用于实地测距。',font=face(20),fill='#526c7b')
    im.save(OUT/'道路对照.jpg',quality=96)
    im.thumbnail((1100,1100),Image.Resampling.LANCZOS)
    im.save(OUT/'道路对照-小.jpg',quality=92)
if __name__=='__main__':board()
