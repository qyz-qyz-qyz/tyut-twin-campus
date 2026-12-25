"""Downsample completed local Cycles renders for the browser. No external requests."""
from pathlib import Path
import json,os
from PIL import Image, ImageDraw, ImageOps
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'web'/'views'
CODES={'mx':'明向','yx':'迎西'}
def seal():
    im=Image.new('RGBA',(1024,1024),(7,73,131,0))
    pen=ImageDraw.Draw(im)
    for rings in json.loads((ROOT/'assets'/'seal.json').read_text('utf8'))['loops']:
        for j,line in enumerate(rings):
            pen.polygon([(512+x*499,512-y*499) for x,y in line],fill=(10,65,129,0 if j else 255))
    im.resize((192,192),Image.Resampling.LANCZOS).save(OUT/'seal.png')

def make():
    OUT.mkdir(exist_ok=True,parents=True)
    seal()
    for code,prefix in CODES.items():
        records=[]
        meta=json.loads((ROOT/'generated'/f'{code}.json').read_text('utf8'))
        labels=meta.get('cameras') or [p.stem.split('·')[1] for p in (ROOT/'渲染').glob(prefix+'·*.png') if '白模' not in p.name]
        for label in labels:
            rec={'label':label}
            for suffix,key in (('','color'),('·白模','clay')):
                name=f'{prefix}·{label}{suffix}.png'
                candidates=[ROOT/'渲染'/name,ROOT/'output'/'clay'/name]
                files=[p for p in candidates if p.is_file()]
                if not files:continue
                src=files[0]
                dest=OUT/f'{code}-{label}-{key}.webp'
                thumb=OUT/f'{code}-{label}-thumb.webp'
                if not dest.is_file() or dest.stat().st_mtime_ns<src.stat().st_mtime_ns or (key=='color' and not thumb.is_file()):
                    try:
                        with Image.open(src) as im:
                            im=im.convert('RGB')
                            im.thumbnail((2048,1152),Image.Resampling.LANCZOS)
                            im.save(dest,quality=90,method=5)
                            if key=='color':
                                im.thumbnail((384,216),Image.Resampling.LANCZOS)
                                im.save(thumb,quality=84,method=5)
                    except OSError:
                        print('Incomplete',src.name)
                        continue
                rec[key]=dest.name
                if key=='color':rec['thumb']=thumb.name
            if 'color' in rec:records.append(rec)
        (OUT/f'{code}.json').write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding='utf8')
        print(code,len(records),'rendered views',sum('clay' in r for r in records),'pairs')
    supplement('rooms','室内示意',[('school','教室'),('school','走廊'),('hall','讲堂'),('dining','食堂'),('reading','阅览室')])
    supplement('cars','小白龙',[('both','车队'),('train','火车头款'),('round','圆头款')])
    supplement_libraries()

def supplement(prefix,section,items):
    folder=ROOT/'渲染'/section
    records=[]
    for kind,label in items:
        rec={'vehicle' if prefix=='cars' else 'kind':kind,'label':label}
        for key,suffix in [('color',''),('clay','·白模')]:
            p=folder/(label+suffix+'.png')
            if not p.is_file():break
            with Image.open(p) as src:
                if src.size!=(3840,2160):break
                im=src.convert('RGB')
                im.thumbnail((2048,1152),Image.Resampling.LANCZOS)
                rec[key]=prefix+'-'+label+'-'+key+'.webp'
                im.save(OUT/rec[key],quality=93,method=5)
                if key=='color':
                    im.thumbnail((384,216),Image.Resampling.LANCZOS)
                    rec['thumb']=prefix+'-'+label+'-thumb.webp'
                    im.save(OUT/rec['thumb'],quality=87,method=5)
        if 'clay' in rec:records.append(rec)
    (OUT/(prefix+'.json')).write_text(json.dumps(records,ensure_ascii=False,indent=2),'utf8')
    print(section,len(records),'pairs')

def supplement_libraries():
    """Publish local Blender floor renders as compact, paired campus views."""
    index=json.loads((ROOT/'generated'/'libraries'/'index.json').read_text('utf8'))
    records=[]
    folder=ROOT/'渲染'/'室内示意'
    for site in ('mx','yx'):
        for meta in index[site]:
            label=meta['plate']
            rec={'site':site,'kind':'library','library':True,'level':meta['number'],'label':label}
            for key,suffix in [('color',''),('clay','·白模')]:
                src=folder/(label+suffix+'.png')
                if not src.is_file():raise FileNotFoundError(src)
                with Image.open(src) as im:
                    if im.size!=(3840,2160):raise ValueError((src,im.size))
                    view=im.convert('RGB')
                    view.thumbnail((2048,1152),Image.Resampling.LANCZOS)
                    dest=OUT/f'libraries-{site}-{meta["number"]}f-{key}.webp'
                    view.save(dest,quality=94,method=6)
                    if key=='color':
                        view.thumbnail((384,216),Image.Resampling.LANCZOS)
                        view.save(OUT/f'libraries-{site}-{meta["number"]}f-thumb.webp',quality=88,method=5)
                rec[key]=f'libraries-{site}-{meta["number"]}f-{key}.webp'
                if key=='color':rec['thumb']=f'libraries-{site}-{meta["number"]}f-thumb.webp'
            records.append(rec)
    (OUT/'libraries.json').write_text(json.dumps(records,ensure_ascii=False,indent=2),'utf8')
    print('library floor views',len(records),'4K pairs',flush=True)

if __name__=='__main__':make()
