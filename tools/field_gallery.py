"""Build local-only evidence cards from preselected ground-level views."""
from review_footage import ROOT,INDEX,sources,grab,REVIEW
from pathlib import Path
from PIL import Image,ImageFilter
import hashlib,json
from datetime import datetime,timezone,timedelta

WEB=ROOT/'web'/'field'
VIEWS=[
 ('0216',76,'arena','体育馆','体育馆折板立面','银灰外壳、入口平台和玻璃幕墙'),
 ('0216',364,'library','图书馆南广场','图书馆南广场','七开间入口及上部五列竖窗'),
 ('0218',220,'mxgate','门楼北面','眀向庙与村记碑','题额与《小南庄村记》'),
 ('0218',232,'mxgate','眀向庙','眀向庙拱洞','拱券、墙身与石材基座'),
 ('0218',244,'mxgate','眀向庙','眀向庙正立面','三开间楼阁、十字形镂空花墙与灯笼'),
 ('0218',424,'stonebridge','湖东石桥','石桥踏步','两侧石栏和桥面高差'),
 ('0218',460,'eastpav','东岸六角亭','东岸单檐亭','彩绘斗拱和单层屋檐'),
 ('0218',472,'eastpav','东岸六角亭','亭内仰视','梁架、挂落与藻井'),
 ('0218',484,'lake','明向湖','东岸望明向湖','湖面与对岸大讲堂'),
 ('0218',568,'arch','大同坊','大同坊与湖岸','牌坊的石座、台阶与三间分布'),
 ('0218',580,'arch','大同坊','大同坊檐下','彩画、额枋和匾额'),
 ('0218',604,'hall','湖心对岸','明向大讲堂','中央重檐与两翼高差'),
 ('0218',628,'library','图书馆北立面','图书馆北立面','弧形阅览室与中央大拱窗'),
 ('0218',736,'westpav','西岸重檐亭','西岸重檐亭','六角攒尖顶与台基'),
 ('0218',772,'westpav','西岸重檐亭','重檐亭梁架','仰视六角形木构'),
 ('0218',796,'westpav','西岸重檐亭','西岸亭前','方灯与亭前小径'),
 ('0218',880,'gallery','湖西游廊','湖西游廊','梁下格栅与通长靠背座椅'),
 ('0218',892,'gallery','湖西游廊','廊中石桌','石桌、方凳与木构'),
 ('0218',1120,'hall','明向大讲堂','侧殿近景','廊下立柱和砖石台基'),
 ('0218',1144,'promenade','滨水步道','滨水步道','上层白石栏板、下层灰石栏板'),
 ('0218',1192,'promenade','滨水步道','游廊下的石阶','栏板、石阶和青砖驳岸'),
 ('0220',76,'','','明泽苑宿舍街景','宿舍入口与楼间距，具体观察点待核'),
 ('0220',136,'','','宿舍区行道树','黄色中线、白色边线和铺砖人行道'),
 ('0220',148,'','','教学区路口','方向箭头、过街线和路缘排水口'),
 ('0220',232,'easttrack','东田径场','田径场北侧','教学楼与跑道的位置关系'),
 ('0220',328,'easttrack','东田径场','田径场看台','红色顶棚与多色看台座席'),
 ('0220',412,'easttrack','东田径场','运动场入口','跑道外圈与教学区路面的连接'),
 ('0220',520,'east','东门大道','东门向西','中央绿化带、白色虚线和黄色路边线'),
 ('0220',558,'','正投影','东门导览牌','道路与楼宇相对位置的补充依据')]
LEGACY={
 'mx-main-road':('axis','中轴','教学区道路','道路走向与沿街建筑'),
 'mx-academic-facade':('library','图书馆','教学楼立面','窗组及外墙饰面，具体楼号待核'),
 'mx-academic-street':('axis','中轴','教学区街景','铺装与路侧绿化'),
 'mx-campus-square':('library','图书馆南广场','南广场入口','广场、台阶与主楼'),
 'mx-pavilion-front':('gallery','湖西游廊','湖西游廊外侧','青砖驳岸、分段廊顶与下岸石阶'),
 'mx-pavilion-roof':('westpav','西岸重檐亭','亭檐细部','翼角与彩绘'),
 'mx-lakeside-corridor':('gallery','湖西游廊','廊内巡拍','木构和湖岸关系')
}
def make():
    base=json.loads((WEB/'manifest.json').read_text('utf8'))
    old={Path(a['file']).stem:a for a in base['assets']}
    src={Path(r['path']).stem.split('_')[-2]:r for r in sources()}
    assets=[]
    for key,t,landmark,view,title,note in VIEWS:
        name=f'mx-{key}-{t:04}.jpg'
        source=ROOT/src[key]['path']
        target=WEB/name
        if not target.exists() or source.stat().st_mtime_ns>target.stat().st_mtime_ns:
            grab(source,t,target,1920,2)
            boxes={('0216',76):[(0,288,895,504)],('0218',628):[(284,336,801,375)],
                   ('0220',76):[(645,292,895,405)],('0220',520):[(0,136,110,427),(440,179,668,320),(704,253,896,441)]}.get((key,t),[])
            if boxes:
                with Image.open(target) as im:
                    image=im.convert('RGB')
                for box in boxes:
                    r=tuple(round(x*image.width/896) for x in box)
                    image.paste(image.crop(r).filter(ImageFilter.GaussianBlur(17)),r)
                image.save(target,quality=93)
        assets.append(dict(file=name,width=1920,height=1080,source_video=src[key]['path'],
                     source_time_s=t,source_timecode=f'{t//60:02}:{t%60:02}',source_resolution=[3840,2160],
                     sha256=hashlib.sha256(target.read_bytes()).hexdigest(),clip=key,place=landmark,
                     camera=view,title=title,note=note,match='外观核对'))
    for key,info in LEGACY.items():
        if key not in old:continue
        rec=old[key].copy()
        rec.update(dict(zip(['place','camera','title','note'],info)))
        rec['clip']=Path(rec['source_video']).stem.split('_')[-2]
        rec['match']='局部参考'
        if key in ('mx-academic-facade','mx-academic-street','mx-main-road'):
            rec['camera']=''
            rec['place']=''
        assets.append(rec)
    assets.sort(key=lambda a:(a['clip'],a['source_time_s']))
    base.update(assets=assets,generated_at=datetime.now(timezone(timedelta(hours=8))).isoformat(timespec='seconds'))
    (WEB/'manifest.json').write_text(json.dumps(base,ensure_ascii=False,indent=2),encoding='utf8')
    print(len(assets),'local photographs')
if __name__=='__main__':make()
