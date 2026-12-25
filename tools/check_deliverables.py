"""Verify local Cycles pairs, web data and SHA-256 of curated photographs; assemble contact proofs."""
from PIL import Image,ImageDraw,ImageFont,ImageOps,ImageStat
from pathlib import Path
import json,hashlib,math,os
from urllib.request import urlopen,Request
from urllib.parse import quote
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'output'
URL=os.environ.get('TYUT_BASE','http://127.0.0.1:8765/')
fonts='C:/Windows/Fonts/'
def font(sz,bold=False):return ImageFont.truetype(fonts+('msyhbd.ttc' if bold else 'msyh.ttc'),sz)
def read(path):return json.loads((ROOT/path).read_text('utf8'))
def hashfile(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def check(url):
    with urlopen(Request(URL+quote(url),method='HEAD'),timeout=10) as res:assert res.status==200
def preview(ims,out,cols,w):
    h=w*9//16
    sheet=Image.new('RGB',(cols*(w+6)+6,math.ceil(len(ims)/cols)*(h+34)+5),'#f3f7f8')
    draw=ImageDraw.Draw(sheet)
    ft=font(16,True)
    for i,(label,img) in enumerate(ims):
        x=6+i%cols*(w+6);y=6+i//cols*(h+34)
        sheet.paste(ImageOps.fit(img,(w,h),Image.Resampling.LANCZOS),(x,y))
        draw.text((x+7,y+h+4),label,font=ft,fill='#102f4b')
    sheet.save(OUT/out,quality=92)
def proof():
    records={};normal=[];white=[];keys={}
    for site,campus in [('mx','明向'),('yx','迎西')]:
        scene=read('generated/'+site+'.json')
        shots=read('web/views/'+site+'.json')
        stats=read('generated/'+site+'-stats.json')
        web=read('generated/'+site+'-web.json')
        assert set(scene['cameras'])=={x['label'] for x in shots}
        assert stats['trees']==web['trees']
        print(site,stats,web,flush=True)
        for variant in ('精细白模','材质版'):
            saved=ROOT/'Blender'/f'{campus}校区·{variant}.blend'
            assert saved.stat().st_size>5000000
        for x in shots:
            k=x['label']
            for v,clay in [('color',''),('clay','·白模')]:
                rel=f'渲染/{campus}·{k}{clay}.png'
                check(rel)
                p=ROOT/rel
                im=Image.open(p);im.load()
                assert im.size==(3840,2160),rel
                im.thumbnail((718,404),Image.Resampling.LANCZOS)
                std=round(ImageStat.Stat(im.convert('L')).stddev[0],2)
                assert std>4,rel
                records[rel]={'size':p.stat().st_size,'resolution':[3840,2160],'brightness_std':std,'sha256':hashfile(p)}
                (white if clay else normal).append((campus+' · '+k,im.copy()))
                keys[campus+k+clay]=im.copy()
                small='web/views/'+x[v]
                check(small)
                with Image.open(ROOT/small) as view:assert view.size==(2048,1152),small
                im.close()
    extra=[]
    for folder,index,count in [('室内示意','rooms',5),('小白龙','cars',3),('室内示意','libraries',10)]:
        pairs=read('web/views/'+index+'.json')
        assert len(pairs)==count
        for row in pairs:
            for view,suffix in [('color',''),('clay','·白模')]:
                rel='渲染/'+folder+'/'+row['label']+suffix+'.png'
                check(rel)
                p=ROOT/rel
                with Image.open(p) as im:
                    assert im.size==(3840,2160)
                    im.thumbnail((670,377),Image.Resampling.LANCZOS)
                    std=round(ImageStat.Stat(im.convert('L')).stddev[0],2)
                    assert std>5
                    extra.append((row['label']+suffix,im.copy()))
                    records[rel]={'size':p.stat().st_size,'resolution':[3840,2160],'brightness_std':std,'sha256':hashfile(p)}
                check('web/views/'+row[view])
                with Image.open(ROOT/'web/views'/row[view]) as im:assert im.size==(2048,1152)
    preview(extra,'室内与小白龙.jpg',4,420)
    assert len(records)==108
    preview(extra[-20:],'图书馆十层同机位.jpg',4,410)
    for f in read('web/field/manifest.json')['assets']:
        p=ROOT/'web'/'field'/f['file']
        assert hashfile(p)==f['sha256'].lower(),str(p)
        check('web/field/'+f['file'])
    print(len(records),'verified 4K PNGs')
    (OUT/'4k-manifest.json').write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding='utf8')
    preview(normal,'双校区全机位.jpg',5,350)
    preview(white,'双校区全机位-白模.jpg',5,350)
    poster=Image.new('RGB',(1860,1646),'#fafcfd')
    d=ImageDraw.Draw(poster)
    d.text((36,21),'太原理工大学   /   双校区数字孪生',font=font(38,True),fill='#0c3659')
    d.text((1816,52),f'Blender Cycles     /     3840 × 2160     /     {len(normal)} 组机位',font=font(21),fill='#425f76',anchor='ra')
    for i,(label,key) in enumerate([('明向校区  ·  明向湖与图书馆','明向湖畔总览'),('迎西校区  ·  清泽园与机械馆','迎西清泽园总览')]):
        with Image.open(ROOT/'web/views'/('mx-湖畔总览-color.webp' if not i else 'yx-清泽园总览-color.webp')) as img:
            poster.paste(img.resize((888,500),Image.Resampling.LANCZOS),(36+i*899,99))
        d.text((36+899*i,609),label,font=font(23,True),fill='#0e3459')
    picks=[('眀向庙','明向眀向庙'),('东门大道','明向东门大道'),('行思楼','明向行思楼'),('明向图书馆北立面','明向图书馆北立面'),('迎西机械馆','迎西机械馆'),('迎西图书馆','迎西图书馆')]
    for i,(label,k) in enumerate(picks):
        x,y=36+(i%3)*600,673+(i//3)*387
        im=keys[k].resize((588,331),Image.Resampling.LANCZOS)
        neutral=keys[k+'·白模'].resize((588,331),Image.Resampling.LANCZOS)
        im.paste(neutral.crop((0,0,170,331)),(0,0))
        poster.paste(im,(x,y))
        d.line((x+170,y,x+170,y+330),fill='white',width=2)
        d.text((x,y+340),label,font=font(21,True),fill='#133d5a')
    d.line((36,1460,1821,1460),fill='#c9d5df',width=1)
    d.text((36,1494),'左侧为白模，右侧为同机位材质渲染。',font=font(24,True),fill='#123959')
    d.text((36,1541),'外观参考明向校区地面巡拍与学校公开资料。建筑尺度、位置和未拍摄立面待实测核对。',font=font(22),fill='#5c7182')
    d.text((36,1583),'本地预览    http://127.0.0.1:8765/web/',font=font(18),fill='#0c579a')
    poster.save(OUT/'成果预览.jpg',quality=94)
    poster.thumbnail((1060,980),Image.Resampling.LANCZOS)
    poster.save(OUT/'成果预览-小.jpg',quality=90)
if __name__=='__main__':proof()
