"""Incremental local survey register. Files are never moved or uploaded."""
import sys,hashlib,json,os,subprocess
from pathlib import Path
from datetime import datetime
from PIL import Image,ImageOps
from review_footage import ROOT,MEDIA,INDEX,grab,sheet,BIN
VIDEO={'.mp4','.mov','.m4v','.mkv','.avi','.insv','.mts'}
PHOTO={'.jpg','.jpeg','.heic','.heif','.dng','.webp','.png','.tif','.tiff','.avif'}
CACHE=INDEX/'素材清册.json'
PENDING=INDEX/'待核对'
def signature(p):
    info=p.stat()
    return [info.st_size,info.st_mtime_ns]
def inspect_new(p,item):
    folder=PENDING/item['sha256'][:16]
    folder.mkdir(exist_ok=True,parents=True)
    if p.suffix.lower() in VIDEO:
        cmd=[str(BIN/'ffprobe.exe'),'-v','error','-show_format','-show_streams','-of','json',str(p)]
        meta=json.loads(subprocess.check_output(cmd))
        track=next(x for x in meta['streams'] if x.get('codec_type')=='video')
        duration=float(meta['format'].get('duration',track.get('duration',0)))
        item.update(duration_s=duration,resolution=[track['width'],track['height']])
        samples=[]
        for i in range(12):
            sec=max(0,min(duration-.25,(i+.5)*duration/12))
            out=folder/f'view-{i:02}.jpg'
            grab(p,round(sec,3),out,896)
            samples.append((out,f'{int(sec)//60:02}:{int(sec)%60:02}'))
        sheet(samples,folder/'overview.jpg')
    else:
        with Image.open(p) as im:
            item['resolution']=list(im.size)
            out=ImageOps.exif_transpose(im).convert('RGB')
            out.thumbnail((1536,1120),Image.Resampling.LANCZOS)
            out.save(folder/'overview.jpg',quality=92)
    item['preview']=str((folder/'overview.jpg').relative_to(ROOT))
    item['status']='待核对'
def scan(extra):
    intake=[MEDIA/'明向原片',MEDIA/'迎西原片',MEDIA/'新素材',Path('F:/校园')]
    for folder in intake[:3]:folder.mkdir(exist_ok=True,parents=True)
    intake.extend(Path(arg).resolve() for arg in extra)
    current=json.loads((INDEX/'manifest.json').read_text('utf8'))
    accepted={(ROOT/x['path']).resolve():x for x in current['source_files']}
    old=json.loads(CACHE.read_text('utf8')).get('files',[]) if CACHE.is_file() else []
    seen={r['path']:r for r in old if 'sha256' in r}
    register=[];hashes={};visited=set();errors=[]
    for folder in intake:
        if not folder.exists():continue
        for file in sorted(folder.rglob('*') if folder.is_dir() else [folder]):
            if file.suffix.lower() not in VIDEO|PHOTO or not file.is_file():continue
            p=file.resolve()
            if p in visited or p.is_relative_to(INDEX):continue
            visited.add(p)
            name=str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p)
            try:
                sig=signature(p)
                cached=seen.get(name,{})
                same=cached.get('signature')==sig
                if same:
                    digest=cached['sha256']
                else:
                    print('Hashing',p.name,flush=True)
                    with p.open('rb') as src:digest=hashlib.file_digest(src,'sha256').hexdigest()
                    if signature(p)!=sig:raise OSError('File is changing')
                record={'path':name,'signature':sig,'sha256':digest}
                if digest in hashes:record.update(status='重复文件',same_as=hashes[digest])
                elif p in accepted and sig[0]==accepted[p]['bytes'] and (not cached or cached.get('sha256')==digest):
                    x=accepted[p]
                    record.update(status='已索引',duration_s=x['duration_s'],resolution=x['resolution'],gps=x.get('dji_telemetry',{}).get('gps_fix_count'))
                elif same and 'preview' in cached and (ROOT/cached['preview']).is_file():
                    record=cached
                else:
                    try:inspect_new(p,record)
                    except Exception as err:
                        record.update(status='需手工核对',reason=str(err));errors.append([name,str(err)])
                if digest not in hashes:hashes[digest]=name
                register.append(record)
                print(record['status'],name,flush=True)
            except OSError as err:errors.append([name,str(err)])
    result={'updated':datetime.now().astimezone().isoformat(timespec='seconds'),'unique':len(hashes),
            'duplicates':len(register)-len(hashes),'files':register,'errors':errors}
    tmp=CACHE.with_suffix('.tmp')
    tmp.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
    os.replace(tmp,CACHE)
    print(result['unique'],'unique,',result['duplicates'],'duplicate,',len(errors),'issues')
    return result
if __name__=='__main__':scan(sys.argv[1:])
