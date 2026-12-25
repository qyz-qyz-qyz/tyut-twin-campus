"""Render matched pairs in the local Cycles scene. Only finished 4K files enter the manifest."""
import hashlib, json, sys, subprocess, time, os
from pathlib import Path
from PIL import Image
root=Path(__file__).resolve().parents[1]
out=root/'渲染'
manifest=root/'output'/'导览校核'/'明向-修订渲染.json'
labels=list(json.loads((root/'generated/mx.json').read_text(encoding='utf8'))['cameras'])
first=['湖畔总览','图书馆南广场','眀向庙','钟楼','图书馆环路','东门大道','全景','正投影','门楼北面','行思楼','西区宿舍','湖东石桥','西门环岛','明向湖','图书馆北立面','东田径场']
order=list(dict.fromkeys(first+labels))
def digest(p):
    with p.open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
def persist():
    tmp=manifest.with_suffix('.tmp')
    tmp.write_text(json.dumps(data,ensure_ascii=False,indent=2),'utf8')
    os.replace(tmp,manifest)
if __name__=='__main__':
    data=json.loads(manifest.read_text('utf8')) if manifest.exists() else {}
    for i in range(0,len(order),2):
        for tinted,samples in [(False,48),(True,80)]:
            model=root/'Blender'/('明向校区·'+('材质版' if tinted else '精细白模')+'.blend')
            modelsha=digest(model)
            paths={label:out/('明向·'+label+('' if tinted else '·白模')+'.png') for label in order[i:i+2]}
            todo=[k for k,p in paths.items() if not (p.exists() and data.get(p.name,{}).get('model_sha256')==modelsha and data[p.name]['sha256']==digest(p))]
            if not todo:continue
            t=time.perf_counter()
            cmd=[sys.executable,'-X','utf8','-u','model/native.py','render','mx',*todo,'--width','3840','--samples',str(samples)]
            if tinted:cmd.append('--color')
            print('Batch',i//2+1,model.name,todo,time.strftime('%F %T'),flush=True)
            subprocess.run(cmd,check=True,cwd=root)
            for k in todo:
                path=paths[k]
                with Image.open(path) as im:
                    assert im.size==(3840,2160)
                    im.verify()
                data[path.name]={'model_sha256':modelsha,'sha256':digest(path),'samples':samples,'device':'Cycles CUDA','size':[3840,2160]}
                persist()
            print(f'completed {len(data)}/{2*len(order)} in batch {time.perf_counter()-t:.1f} s',flush=True)
    assert len(data)==2*len(order)
    subprocess.run([sys.executable,'-X','utf8','-u','tools/web_images.py'],cwd=root,check=True)