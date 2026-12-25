from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import sys, json
root=Path(__file__).resolve().parents[1]
folder=root/sys.argv[1]
imgs=[p for p in sorted(folder.glob(sys.argv[2])) if p.is_file() and not p.name.startswith('__')]
font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',16)
w=int(sys.argv[3]) if len(sys.argv)>3 else 520
h=int(w*.563)+26
num=int(sys.argv[4]) if len(sys.argv)>4 else 3
sheet=Image.new('RGB',(w*num,((len(imgs)+num-1)//num)*h),'#283139')
d=ImageDraw.Draw(sheet)
for i,p in enumerate(imgs):
    a=Image.open(p).convert('RGB')
    a.thumbnail((w-2,h-26),Image.Resampling.LANCZOS)
    sheet.paste(a,((i%num)*w,(i//num)*h))
    d.text((i%num*w+6,i//num*h+h-25),p.name,font=font)
sheet.save(folder/'__sheet.jpg',quality=92)
