"""Bake a walk surface directly from the saved Blender geometry. Units are model metres."""
from native import *
from PIL import ImageDraw
from scipy import ndimage
from shapely.geometry import Polygon
from shapely.ops import unary_union
from collections import Counter

# Codes 1..254 denote 2 cm steps from -0.2 m, 0 denotes a void, 255 a wall.
CELL=.18
def bake(code):
    load(code,True)
    data=json.loads(bpy.data.texts['观测点与总图.json'].as_string())
    x0,y0,x1,y1=data['bounds']
    width=int(np.ceil((x1-x0)/CELL))+1
    height=int(np.ceil((y1-y0)/CELL))+1
    def xy(x,y):
        return (round((x-x0)/CELL),round((y1-y)/CELL))
    def offset(a,b):
        return [round(float(x0+a*CELL),2),round(float(y1-b*CELL),2)]
    floors=Image.new('L',(width,height))
    walls=Image.new('L',(width,height))
    roads=Image.new('1',(width,height))
    roof=Image.new('L',(width,height))
    wall=ImageDraw.Draw(walls)
    sky=ImageDraw.Draw(roof)
    plane=ImageDraw.Draw(floors)
    street=ImageDraw.Draw(roads)
    for shape in [unary_union([Polygon(ext,holes).buffer(0) for k,ext,*holes in data['polys'] if k=='road'])]:
        for poly in getattr(shape,'geoms',[shape]):
            street.polygon([xy(*p) for p in poly.exterior.coords],fill=1)
            for hole in poly.interiors:
                street.polygon([xy(*p) for p in hole.coords],fill=0)
    paths=['']
    horizontal=[]
    # Horizontal facets form a height buffer. Vertical panels are projected at ankle-to-head height.
    for obj in bpy.data.objects:
        if 'model_id' not in obj:continue
        path=obj['path']
        mesh=obj.data
        vv=np.empty(3*len(mesh.vertices),np.float32)
        mesh.vertices.foreach_get('co',vv)
        mat=np.asarray(obj.matrix_world,dtype='f4')
        vv=vv.reshape(-1,3)@mat[:3,:3].T+mat[:3,3]
        if vv[:,2].min()>5.2 or vv[:,2].max()<-.18:continue
        ids=np.empty(len(mesh.loops),np.int32)
        mesh.loops.foreach_get('vertex_index',ids)
        ids=ids.reshape(-1,3)
        if len(ids)!=len(mesh.polygons):raise ValueError(obj.name)
        z=vv[:,2][ids]
        hi=z.max(1);lo=z.min(1)
        vv[:,:2]=np.rint((vv[:,:2]-[x0,y1])/[CELL,-CELL])
        # Use the accessible deck, not the undersides of canopies, vaults or overhanging roofs.
        margin=2.25 if '石拱桥与踏步' in path else 2.05 if '上下岸石阶' in path else .39 if '拱券与台基' in path else 1.75
        level=(lo>=-.1)&(hi<margin)&(hi-lo<.092)
        if np.any(level):
            pts=vv[ids[level],:2].reshape(-1,6)
            heights=np.rint(z[level].mean(1)*50+11)
            horizontal.append(np.c_[heights,pts].astype(np.int32))
        solid=(lo<2.04)&(hi>.37)&(hi-lo>.293)
        high=(lo<4.9)&(hi>1.86)&(hi-lo>.425)
        if '石拱桥与踏步' in path:
            # Intermediate risers are sides of full-depth solids. Keep handrails at the edges.
            x,y,_=data['places']['stonebridge']
            angle=np.deg2rad(76)
            across=(vv[:,1]*-CELL+y1-y)*np.cos(angle)-(vv[:,0]*CELL+x0-x)*np.sin(angle)
            rim=np.abs(across[ids].mean(axis=1))>1.19
            solid&=rim
            high&=rim
        elif '上下岸石阶' in path:
            solid&=(lo>.26)|(hi>2.04)
        elif '拱券与台基' in path:
            high[:]=False
        if path not in paths:paths.append(path)
        slot=paths.index(path)
        if slot>254:raise ValueError('Too many obstacle groups')
        for p in vv[ids[solid],:2].reshape(-1,6).astype(np.int32).tolist():
            wall.polygon(p,fill=slot)
        for p in vv[ids[high],:2].reshape(-1,6).astype(np.int32).tolist():
            sky.polygon(p,fill=255)
    floorlist=np.concatenate(horizontal)
    for val,*pts in floorlist[floorlist[:,0].argsort()].tolist():
        plane.polygon(pts,fill=val)
    del horizontal,floorlist
    paths.append('树干')
    for x,y,h,k in data['trees']:
        u,v=xy(x,y)
        r=max(1,round(h*(.12 if k==4 else .021)/CELL))
        wall.ellipse([u-r,v-r,u+r,v+r],fill=len(paths)-1)
    arr=np.array(floors)
    colliders=np.array(walls)
    if code=='mx':
        # Resolve the elevated crossing separately from the bank beneath it. Match the
        # parabolic deck and the actual tread sequence in field_details.field_bridge.
        x,y,_=data['places']['stonebridge']
        a,b=xy(x,y)
        angle=np.deg2rad(76)
        rows,cols=np.mgrid[b-64:b+65,a-64:a+65]
        u=x0+cols*CELL-x
        v=y1-rows*CELL-y
        along=np.abs(u*np.cos(angle)+v*np.sin(angle))
        across=np.abs(-u*np.sin(angle)+v*np.cos(angle))
        mid=(across<1.24)&(along<6.127+10*.371)
        deck=2.185-.01606*along**2
        steps=.11+1.476*(1-np.floor((along-6.127)/.371)/10)
        idx=(rows[mid],cols[mid])
        surface=np.where(along<6.127,deck,steps)[mid]
        arr[idx]=np.rint(11+50*surface).astype('u1')
        colliders[idx]=0
        sky.line([xy(x-9.6*np.cos(angle),y-9.6*np.sin(angle)),xy(x+9.6*np.cos(angle),y+9.6*np.sin(angle))],fill=0,width=12)
    mask=np.asarray(roads)
    # Detect both vertical incursions and projecting entrance stairs on the street.
    issues={}
    for field,kind in ((colliders,'obstacles'),(np.where((arr>=23)&mask,1,0),'steps'),(arr==0,'voids')):
        labels,n=ndimage.label((field!=0)&mask)
        report=[]
        for j,(ys,xs) in enumerate(ndimage.find_objects(labels),start=1):
            region=labels[ys,xs]==j
            count=int(region.sum())
            if count<4:continue
            source=Counter(field[ys,xs][region].tolist()).most_common(1)[0][0]
            report.append(dict(source=paths[source] if kind=='obstacles' else kind,
                 size=round(count*CELL**2,2),start=offset(xs.start,ys.start),end=offset(xs.stop,ys.stop)))
        issues[kind]=sorted(report,key=lambda x:-x['size'])
        print(kind,len(report),issues[kind][:6],flush=True)
        del labels
    # Unmapped interiors and disconnected islands are unreachable from the main outdoor surface.
    arr[(colliders>0)|(arr==0)]=255
    # 0.25 m radius, including an extra half-cell beyond vertical facets.
    block=ndimage.maximum_filter(arr==255,size=3)
    arr[block]=255
    regions,n=ndimage.label(arr!=255)
    main=int(np.bincount(regions.ravel())[1:].argmax()+1)
    arr[regions!=main]=255
    del regions
    info={'code':code,'cell':CELL,'width':width,'height':height,'left':x0,'top':y1,'geometry':modelpath(code).name,
          'reachable_m2':round(float((arr!=255).sum()*CELL**2),1)}
    # Byte plane followed by one bit per cell for third-person camera occlusion.
    header=json.dumps(info,ensure_ascii=False).encode('utf8')+b'\n'
    packet=gzip.compress(header+arr.tobytes()+np.packbits(np.asarray(roof)>0,bitorder='little').tobytes(),6,mtime=0)
    (CACHE/f'{code}-nav.bin.gz').write_bytes(packet)
    info.update(bytes=len(packet),audit=issues)
    (ROOT/'output'/'导览校核'/f'nav-{code}.json').write_text(json.dumps(info,ensure_ascii=False,indent=2),'utf8')
    print(code,width,height,info['reachable_m2'],len(packet),'bytes',flush=True)
if __name__=='__main__':
    for code in sys.argv[1:] or ['mx','yx']:bake(code)
