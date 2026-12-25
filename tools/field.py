from PIL import Image, ImageDraw,ImageFont
from pathlib import Path
root=Path(__file__).resolve().parents[1]
out=root/'实地补拍'
out.mkdir(exist_ok=True)
(out/'明向原片').mkdir(exist_ok=True)
im=Image.new('RGB',(1080,1920),'#f2f5f8')
d=ImageDraw.Draw(im)
blue='#154eac'
dark='#10283d'
def tt(x,y,msg,size,b=False,fill=dark):
    f=ImageFont.truetype('C:/Windows/Fonts/msyh'+('bd' if b else '')+'.ttc',size)
    d.text((x,y),msg,font=f,fill=fill,anchor='lt')
    assert x+d.textlength(msg,font=f)<1060,msg
d.rectangle((0,0,1080,289),fill=blue)
tt(62,59,'TYUT    /    双校区数字孪生',33,True,'#c1defe')
tt(58,139,'明向校区 · 补拍清单',78,True,'white')
tt(60,345,'先拍第 1 段就很有用',46,True)
tt(60,421,'主拍建筑和路口，保留先后关系。',36,False,'#49627c')
rows=[
('01','东门 → 钟楼 → 图书馆东侧','确认钟楼在路口的哪一侧，沿途建筑分别叫什么。','在路口停下慢转一圈，拍到楼牌和相邻地标。'),
('02','图书馆北侧 → 湖畔 → 大讲堂','拍清弧形后翼、两侧转角和大同坊的平台。','沿一侧湖岸走，带到小桥和讲堂背面。'),
('03','南门内侧 → 进强桥 → 中轴广场','有余力再拍。桥两端、环岛、广场铺装各停一次。','从侧面拍双楼裙房，带到中间通道和树列。')]
for i,(n,h,a,b) in enumerate(rows):
    y=533+276*i
    d.line((61,y-25,1018,y-25),fill='#c9d5e0',width=2)
    tt(62,y+20,n,47,True,blue)
    tt(157,y+19,h,46,True)
    tt(61,y+108,a,36,False,'#314c60')
    tt(61,y+173,b,36,False,'#314c60')
d.rounded_rectangle((51,1366,1028,1775),22,fill='white')
tt(91,1412,'手机横拍  ·  主摄 1×',45,True,blue)
tt(91,1501,'4K 30 帧优先，1080p 60 帧也可以。',37)
tt(91,1574,'每处停 3 秒，慢走，别用数码变焦。',37)
tt(91,1646,'避开人脸和车牌，只拍允许进入的公共区。',37)
tt(60,1830,'发原片即可，拍到哪段就用哪段。',35,True,blue)
im.save(out/'明向补拍清单.png')
