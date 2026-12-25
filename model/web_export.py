"""Read Blender mesh data back, verify geometry and emit instanced web packets."""
from native import *
from collections import defaultdict
from math import atan2
import struct
from PIL import Image, ImageDraw,ImageFilter
from scipy.ndimage import gaussian_filter
def savepack(code):
    site=(mx_site if code=='mx' else yx_site).main()
    load(code,True)
    source={o['model_id']:o for o in bpy.data.objects if 'model_id' in o}
    sc=bpy.context.scene
    ref=json.loads(bpy.data.texts['观测点与总图.json'].as_string())
    assert ref['places'].keys()==site.places.keys()
    full=defaultdict(list)
    meshInfo={}
    orig={}
    extra=[]
    bulbs=[]
    deviations=0.
    counts=0
    landmark=set()
    profiles={}
    ids=[]
    for idx,((path,tag),group) in enumerate(shape_groups().items()):
        ob=source[idx]
        assert ob['path']==path
        coords=np.empty(len(ob.data.vertices)*3,'f4')
        ob.data.vertices.foreach_get('co',coords)
        coords=coords.reshape(-1,3)@np.array(ob.matrix_world)[:3,:3].T+np.array(ob.matrix_world)[:3,3]
        polys=np.empty(len(ob.data.loops),'i4')
        ob.data.loops.foreach_get('vertex_index',polys)
        slotNames=json.loads(ob.data['surface_slots'])
        mats=np.empty(len(ob.data.polygons),'i4')
        ob.data.polygons.foreach_get('material_index',mats)
        colors=np.array([list(bpy.data.materials[n]['rgb'])+[bpy.data.materials[n]['type_id']] for n in slotNames])
        nBase,triBase=0,0
        region=path.split('/')
        layer='build' if region[0] in ('地标','楼群') else 'field' if region[0]=='运动' else 'ground'
        groupname=region[1] if region[0]=='地标' else ''
        if groupname:landmark.add(groupname)
        for key,steps in group.items():
            v,f=MESH[key]
            n=len(steps)
            actual=coords[nBase:nBase+n*len(v)].reshape(n,-1,3)
            inds=polys[triBase:triBase+len(f)]-nBase
            assert np.array_equal(inds,f),(ob.name,key)
            a=np.asarray(steps,'f4')
            a[:,12:]=colors[mats[triBase//3:(triBase+len(f)*n)//3:len(f)//3]]
            trans=a[:,:12].reshape(-1,3,4)
            if tag not in ('时针','分针'):
                predicted=v[:,:3]@trans[:,:,:3].transpose(0,2,1)+trans[:,None,:,3]
                error=np.abs(predicted-actual).max()
                deviations=max(deviations,float(error))
                assert error<.00045,(path,tag,error)
                # Use exact Blender world-space centers, retaining canonical unit shapes.
                trans[:,:,3]+=(actual-predicted).mean(axis=1)
            counts+=len(actual.reshape(-1,3))
            nBase+=n*len(v);triBase+=n*len(f)
            if key not in meshInfo:
                meshInfo[key]=[v[:,:6],inds]
                orig[key]=len(orig)
            fam=key[0] if isinstance(key,tuple) else key
            if layer=='ground':
                bulbs.extend(trans[(a[:,15]==LAMP)&(trans[:,2,3]>2.4),:,3].round(3).tolist())
            dims=np.linalg.norm(trans[:,:,:3],axis=1)*np.ptp(v[:,:3],axis=0)
            dims=np.sort(dims,axis=1)
            lod=np.zeros(n,np.int32)
            if layer!='ground':
                lod[(dims[:,1]<.31)|(dims[:,2]<.71)]=1
                lod[(dims[:,1]<.098)|(dims[:,2]<.29)]=2
                if fam in ('type','TYUT 1902'):lod[:]=1
                if fam=='arc':lod[dims[:,2]<3.5]=1
                if fam=='tube' and groupname in ('arch','hall'):lod[dims[:,1]<.177]=2
                if fam=='sphere':lod[dims[:,2]<1.15]=1
                lod[(a[:,15]==STRIPE)&(dims[:,2]>1.7)]=0
                lod[(a[:,15]==WATER)]=0
            else:
                if fam in ('tube','sphere'):lod[dims[:,2]<.77]=1
                if fam=='sphere':lod[dims[:,2]<.27]=2
            # Bake complex one-off items; regular elements use the reconstructed GPU matrices.
            for tier in set(lod):
                take=np.where(lod==tier)[0]
                if fam in ('box','plane','face'):
                    for j in take:
                        u=a[j]
                        l='water' if int(u[15])==WATER else layer
                        pitch=100 if not tier else 80
                        large=not tier and dims[j,2]>8.7
                        # Repeated facades often originate in several hundred small Blender groups.
                        tile=(0,0) if (large or groupname or (layer!='build' and n<180)) else (int(u[3]//pitch)+100,int(u[7]//pitch)+100)
                        full[(key,l,groupname,int(tier),tile,int(u[15]))].append(u)
                else:
                    cohorts=defaultdict(list)
                    for j in take:
                        tile=None
                        if not groupname and (len(inds)*len(take)>4500 or layer=='build') and (tier or dims[j,2]<9):
                            tile=tuple(np.floor(trans[j,:2,3]/100).astype(int))
                        cohorts[int(a[j,15]),tile].append(j)
                    for (matid,tile),indices in cohorts.items():
                        l='water' if matid==WATER else layer
                        # The inverse transpose preserves normals under non-uniform scale.
                        matrix=trans[indices,:,:3];scale=np.linalg.norm(matrix,axis=1)**2
                        norm=v[:,3:6]@(matrix/np.maximum(1.e-9,scale[:,None,:])).transpose(0,2,1)
                        norm=norm/np.maximum(1.e-6,np.linalg.norm(norm,axis=2,keepdims=True))
                        vv=actual[indices].reshape(-1,3)
                        faces=(inds[None,:]+np.arange(len(indices))[:,None]*len(v)).ravel()
                        col=np.repeat(a[indices,12:],len(v),axis=0)
                        extra.append([l,groupname,int(tier),matid,tile,vv,norm.reshape(-1,3),col,faces])
        assert nBase==len(coords) and triBase==len(polys)
    buff=bytearray()
    def write(a):
        t=np.ascontiguousarray(a)
        p=len(buff)
        buff.extend(t.tobytes())
        buff.extend(b'\0'*(-len(buff)%4))
        return [p,t.size]
    primitives={}
    packets=[]
    for (key,layer,group,tier,tile,matid),arr in full.items():
        if key not in primitives:
            v,f=meshInfo[key]
            primitives[key]=[write(v.astype('<f4')),write(f.astype('<u4'))]
        a=np.asarray(arr,'<f4')
        centres=a[:,[3,7,11]]
        radii=np.linalg.norm(a[:,:12].reshape(-1,3,4)[:,:,:3],axis=2)*.87
        bounds=np.round(np.r_[(centres-radii).min(axis=0),(centres+radii).max(axis=0)],2)
        packets.append([layer,group,tier,key,matid,write(a),bounds.tolist(),tile!=(0,0)])
    batches=defaultdict(list)
    for l,name,tier,m,tile,*data in extra:batches[l,name,tier,m,tile].append(data)
    surface=[]
    for (l,name,tier,m,tile),items in batches.items():
        previous=0
        pos=[];nrm=[];col=[];ind=[]
        for vv,nn,cc,ff in items:
            pos.append(vv);nrm.append(nn);col.append(cc);ind.append(ff+previous)
            previous+=len(vv)
        c=np.concatenate(col)
        c[:,:3]*=255
        mbyte=np.full((len(c),1),255,dtype='u1')
        c=np.concatenate((c[:,:3],mbyte),axis=1)
        verts=np.concatenate(pos).astype('f4')
        # Positions stay in Blender meters. Normals and RGBA colors use bytes.
        u=write(verts)
        nm=write(np.rint(np.concatenate(nrm)*127).astype('i1'))
        cm=write(np.clip(np.rint(c),0,255).astype('u1'))
        tri=write(np.concatenate(ind).astype('<u4'))
        bounds=np.round(np.r_[verts.min(axis=0),verts.max(axis=0)],2)
        surface.append([l,name,tier,m,u,nm,cm,tri,bounds.tolist(),tile is not None])
    # Instance transforms are read from the saved model, one row per planted tree.
    trees=[]
    for o in bpy.data.objects:
        if 'species' in o:
            trees.append([*o.location[:2],o.scale.z,o['species'],o.rotation_euler.z,int(o.data.name.split(' ')[-1])])
    packet={'version':4,'source':modelpath(code).name,'positions':counts,'maxDeviation':deviations,'shapes':primitives,'packets':packets,'surfaces':surface,
            'trees':write(np.asarray(trees,'<f4')),'lamps':bulbs}
    manifest=json.dumps(packet,ensure_ascii=False,separators=(',',':')).encode('utf8')
    manifest+=b' '*(-len(manifest)%4)
    packed=gzip.compress(struct.pack('<I',len(manifest))+manifest+buff,6,mtime=0)
    (CACHE/(code+'.bin.gz')).write_bytes(packed)
    info=dict(bytes=len(packed),positions=counts,maximum_error_meters=deviations,batches=len(packets)+len(surface),mesh_objects=len(source),trees=len(trees))
    print(info,flush=True)
    (CACHE/(code+'-web.json')).write_text(json.dumps(info,indent=2),encoding='utf8')
    ao(site)
def ao(site):
    """Soft contact shadows from surveyed-outline proxies and tree crown locations."""
    size=2048
    left,bottom,right,top=site.boundary.bounds
    def local(x,y):
        return ((x-left)/(right-left)*size,(top-y)/(top-bottom)*size)
    density=size/(right-left)
    a=Image.new('L',(size,size))
    draw=ImageDraw.Draw(a)
    for key,geo in site.footprints:
        if (geo.area>9200 and not key) or geo.area>12600:continue
        draw.polygon([local(x,y) for x,y in geo.exterior.coords],fill=255)
    for x,y,h,kind in site.trees:
        px,py=local(x,y)
        r=max(1,density*h*.246)
        draw.ellipse((px-r,py-r,px+r,py+r),fill=142)
    layers=[]
    for d in (.98,3.5,14.1):
        layers.append(np.array(a.filter(ImageFilter.GaussianBlur(density*d)),dtype='f4'))
    image=Image.fromarray(np.clip(255-(layers[0]*.21+layers[1]*.32+layers[2]*.32),0,255).astype('u1'))
    image.save(CACHE/(site.code+'-ao.webp'),method=6,quality=90)
if __name__=='__main__':
    for c in sys.argv[1:] or ['mx','yx']:savepack(c)
