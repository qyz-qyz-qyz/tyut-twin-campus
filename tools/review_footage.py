"""Generate local, timecoded review sheets. Never includes original footage in the website."""
import json
import subprocess
import math
import sys
import hashlib
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps
ROOT = Path(__file__).resolve().parents[1]
MEDIA = ROOT/'实地补拍'
INDEX = MEDIA/'校准索引'
BIN = ROOT.parent/'TYUT-Grand'/'.work'/'bin'
REVIEW = INDEX/'巡拍分镜'
FONT = ImageFont.truetype('C:/Windows/Fonts/consola.ttf',16)

def grab(source, time, dest, width, quality=2):
    dest.parent.mkdir(parents=True,exist_ok=True)
    if dest.exists() and dest.stat().st_mtime_ns > source.stat().st_mtime_ns:
        return
    args=[str(BIN/'ffmpeg.exe'),'-hide_banner','-v','error','-nostdin','-ss',str(time),
          '-hwaccel','cuda','-threads','3','-i',str(source),'-an','-frames:v','1',
          '-vf',f'scale={width}:-2:flags=lanczos','-q:v',str(quality),'-y',str(dest)]
    if subprocess.run(args).returncode:
        pos=args.index('-hwaccel')
        del args[pos:pos+2]
        subprocess.run(args,check=True)

def sheet(entries,dest,cols=4,w=350):
    h = round(w*9/16)
    result=Image.new('RGB',(w*cols,(h+25)*math.ceil(len(entries)/cols)),(21,32,38))
    pen=ImageDraw.Draw(result)
    for i,(frame,caption) in enumerate(entries):
        x,y=(i%cols)*w,(h+25)*(i//cols)
        with Image.open(frame) as im:
            result.paste(ImageOps.fit(im,(w-2,h),method=Image.Resampling.LANCZOS),(x+1,y))
        pen.text((x+7,y+h+3),caption,font=FONT,fill='#ffffff')
    result.save(dest,quality=90)

def sources():
    return json.loads((INDEX/'manifest.json').read_text(encoding='utf8'))['source_files']

def scan():
    for rec in sources():
        source=ROOT/rec['path']
        key=source.stem.split('_')[-2]
        entries=[]
        for at in range(4,math.ceil(rec['duration_s']-.5),12):
            dest=REVIEW/key/f'{at:04d}.jpg'
            grab(source,at,dest,896,4)
            entries.append((dest,f'{key}    {at//60:02d}:{at%60:02d}    {at}s'))
            if len(entries)==20 or at+12>=rec['duration_s']-.5:
                out=REVIEW/f'{key}-{at//240:02d}.jpg'
                sheet(entries,out)
                print(out.name,flush=True)
                entries=[]
if __name__=='__main__':
    scan()

