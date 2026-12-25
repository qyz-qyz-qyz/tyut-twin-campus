from native import *
from PIL import Image
def check(code,label):
    load(code,True)
    sc=bpy.context.scene
    cam=camera(code,label)
    ctx=bpy.context
    ctx.view_layer.update()
    deps=ctx.evaluated_depsgraph_get()
    a=np.asarray(Image.open(ROOT/'output'/'clay'/(NAME[code]+'·'+label+'·白模.png')))
    ys,xs=np.where(a[:,:,:3].max(axis=2)<10)
    print(label,len(xs))
    w,h=a.shape[1],a.shape[0]
    hits=Counter()
    for j in np.linspace(0,len(xs)-1,min(74,len(xs))).astype(int):
        x,y=xs[j],ys[j]
        pos=cam.matrix_world.translation
        direction=cam.matrix_world.to_3x3()@Vector(((x+.5-w/2)/(w*cam.data.lens/36),(h/2-y-.5)/(w*cam.data.lens/36),-1))
        hit,loc,nrm,index,obj,mt=sc.ray_cast(deps,pos,direction)
        if not hit:continue
        k=obj.name
        if not hits[k] or hits[k]==4:
            poly=obj.data.polygons[index]
            v=[(mt@obj.data.vertices[i].co)[:] for i in poly.vertices]
            print((x,y),k,index,'normal',tuple(round(v,3) for v in nrm),'normals',[tuple(round(z,2) for z in obj.data.vertices[i].normal) for i in poly.vertices],'mi',poly.material_index,'smooth',poly.use_smooth,'verts',np.round(v,3).tolist())
        hits[k]+=1
    print(hits)
check('mx','大同坊')
check('yx','清泽园总览')
