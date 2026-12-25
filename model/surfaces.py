from botany import *
import bpy
from pathlib import Path
from mathutils import Vector
def atmosphere(sc):
    raw=np.array(Image.open(ROOT/'assets'/'afternoon.png').resize((2048,512)),dtype='f4')[:,:,:3]
    a=np.exp2(raw/25.5-6)-.015625
    a=np.minimum(3.,a)
    b=np.empty((1024,2048,4),'f4')
    b[:512,:,:3]=a
    b[512:,:,:3]=(a[-24:,:,:].mean((0,1))*.69)[None,None,:]
    b[:,:,3]=1
    env=bpy.data.images.new('Kloppenheim 06 · CC0',width=2048,height=1024,alpha=True,float_buffer=True)
    env.colorspace_settings.name='Non-Color'
    env.pixels.foreach_set(np.ascontiguousarray(b[::-1]).ravel())
    env.pack()
    nodes,links=sc.world.node_tree.nodes,sc.world.node_tree.links
    tex=nodes.new('ShaderNodeTexEnvironment');tex.image=env;tex.location=(-570,70)
    bg=nodes.get('Background')
    links.new(tex.outputs[0],bg.inputs['Color'])
    bg.inputs['Strength'].default_value=.89
    sc.view_settings.exposure=.09
    sc.cycles.transparent_max_bounces=10
    sc.cycles.max_bounces=4
    sc.cycles.diffuse_bounces=2
    sc.cycles.glossy_bounces=2
    sc.cycles.sample_clamp_indirect=4
    sc.view_settings.look='AgX - Medium High Contrast'
    bpy.data.objects['日光'].data.energy=3.82
    bpy.data.objects['日光'].data.angle=.047
def canopy(sc,code,mesh):
    leaf=leaf_bitmap()
    rgba=np.ones((*leaf.shape,4),'f4');rgba[:,:,3]=leaf.astype('f4')/255
    im=bpy.data.images.new('叶簇',width=128,height=128,alpha=True)
    im.pixels.foreach_set(rgba.ravel());im.pack()
    mat=bpy.data.materials.new('林木 · 叶片')
    mat.use_nodes=True
    mat.diffuse_color=(.21,.44,.089,1)
    nodes,links=mat.node_tree.nodes,mat.node_tree.links
    main=nodes['Principled BSDF']
    tx=nodes.new('ShaderNodeTexImage');tx.image=im;tx.location=(-773,-35)
    edge=nodes.new('ShaderNodeMath');edge.operation='GREATER_THAN';edge.inputs[1].default_value=.266;edge.location=(-365,-230)
    info=nodes.new('ShaderNodeObjectInfo');info.location=(-321,344)
    links.new(tx.outputs['Alpha'],edge.inputs[0])
    links.new(edge.outputs[0],main.inputs['Alpha'])
    links.new(info.outputs['Color'],main.inputs['Base Color'])
    main.inputs['Roughness'].default_value=.72
    main.inputs['Specular IOR Level'].default_value=.28
    bark=bpy.data.materials.new('林木 · 树皮')
    bark.use_nodes=True
    bark.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.158,.094,.051,1)
    bark.diffuse_color=(.158,.094,.051,1)
    memo={}
    palette=[['517d39','72963e','7c9336','649247','4c8546','8ba94c','91a436','408153','b18834','538547','7b9956'],
             ['79a040','70903b','8e9b37','73953e'],['7aa343','699039','548c3d'],['2d643e','3b6841','215843'],['76a043','76964a','507a39']]
    rr=random.Random(1902)
    for ob in list(bpy.data.objects):
        if 'species' not in ob:continue
        x,y=ob.location[:2]
        kind=ob['species']
        if code=='mx' and abs(x)<68 and -635<y<-540:ob.hide_render=True
        dist=sqrt((x+16)**2+(y-(108 if code=='mx' else 37))**2)
        far=dist>254
        k=make_tree(kind,rr.randrange(3),far)
        if k not in memo:
            v,f=MESH[k]
            me=mesh('枝叶 · %d %d %d'%k[1:],v[:,:3],f)
            me.materials.append(mat);me.materials.append(bark)
            me.polygons.foreach_set('material_index',(v[f[::3],7]<0).astype('i4'))
            uv=me.uv_layers.new(name='Leaf')
            uv.data.foreach_set('uv',np.ascontiguousarray(v[f,6:8],dtype='f4').ravel())
            me.update()
            memo[k]=me
        ob.data=memo[k]
        ob.color=tuple(q**2.2 for q in rgb(rr.choice(palette[kind])))+(1.,)
        ob.scale.x*=1.19
        ob.scale.y*=1.19
def finish(code,mesh):
    sc=bpy.context.scene
    atmosphere(sc)
    canopy(sc,code,mesh)
