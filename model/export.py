"""Pack the ten TYUT landmarks for the WebGL viewer, using east/north/up."""
from pathlib import Path
import json, struct, gzip, sys, base64
import numpy as np
here = Path(__file__).resolve().parents[1]
lib = here.parent/'TYUT-Grand'/'.work'/'lib'
if lib.exists(): sys.path.insert(0,str(lib))
from mingxiang import south_gate, bridge, library, clocktower
from lakeside import datong, great_hall
from yingxi import mechanic, oldlibrary, qingze, admin
from geo import INST, MESH, clear, GLASS, LAMP, ROOF, RAIL, WATER, PAVING

# The source film uses compressed scene coordinates. Make each group local.
models = [
    ('gate',south_gate,0,0),('bridge',bridge,0,87),
    ('library',library,0,468),('arch',datong,0,563),
    ('hall',great_hall,0,648),('clock',clocktower,287,466),
    ('machine',mechanic,-99,0),('forum',qingze,0,-4),
    ('oldlib',oldlibrary,0,126),('office',admin,0,-140)
]
def pack():
    mesh, pieces, buff, report = {}, [], bytearray(), {}
    def write(a):
        arr=np.ascontiguousarray(a)
        p=len(buff)
        buff.extend(arr.tobytes())
        return [p, arr.size]
    for name,create,cx,cy in models:
        clear()
        create()
        count=0
        far=0
        for k, data in INST.items():
            verts,ids = MESH[k]
            # Four rows of four floats. Last row holds albedo and material.
            a=np.array(data,'<f4')
            a[:,3]-=cx
            a[:,7]-=cy
            geom=np.ptp(verts[:,:3],axis=0)
            dims=np.linalg.norm(a[:,:12].reshape(-1,3,4)[:,:,:3],axis=1)*geom
            order=np.sort(dims,axis=1)
            tier=np.zeros(len(data),np.uint8)
            tier[(order[:,1]<.18)|(order[:,2]<.57)]=1
            if k=='TYUT 1902' or (isinstance(k,tuple) and k[0]=='type'):tier[:]=1
            if isinstance(k,tuple) and k[0]=='arc':
                tier[(order[:,2]<2.5)]=1
            tier[(order[:,2]<.255)|(order[:,1]<.089)]=2
            tier[a[:,15]==WATER]=0
            if name in ('arch','hall') and isinstance(k,tuple) and k[0]=='tube':
                tier[dims[:,0]<.17]=2
            if k not in mesh:
                mesh[k]=[write(verts[:,:6].astype('<f4')),write(ids.astype('<u4'))]
            for lod in (0,1,2):
                batch=a[tier==lod]
                if len(batch):
                    pieces.append([name,lod,list(mesh).index(k),write(batch)])
                    count+=len(batch)*len(ids)//3
                    if not lod:far+=len(batch)*len(ids)//3
        report[name]=[sum(len(v) for v in INST.values()),count,far]
    manifest=json.dumps([list(mesh.values()),pieces],separators=(',',':')).encode('ascii')
    manifest+=b' '*(-len(manifest)%4)
    result=gzip.compress(struct.pack('<I',len(manifest))+manifest+buff,7,mtime=0)
    (here/'generated'/'landmarks.bin.gz').write_bytes(result)
    (here/'generated'/'landmarks.json').write_text(json.dumps(report,indent=2),encoding='utf8')
    print(report, 'compressed bytes',len(result))
if __name__=='__main__':pack()
