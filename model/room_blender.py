"""Build, reopen and locally render the same schematic geometry used by web/interior.js."""
import argparse
import json
import sys
from pathlib import Path
from math import pi
from roomkit import ROOT,rooms
for directory in ('lib','blendlib'):
    sys.path.insert(0,str(ROOT.parent/'TYUT-Grand'/'.work'/directory))
import bpy
import bmesh
from mathutils import Vector,Matrix,Euler
from PIL import Image,ImageDraw,ImageFont
from io import BytesIO

B=ROOT/'Blender'
R=ROOT/'渲染'/'室内示意'
NAMES={'school':'教学楼','hall':'大讲堂','dining':'食堂','reading':'阅览室'}
MAT={}
COL={}
def path(clay):
    return B/('室内示意·'+('精细白模' if clay else '材质')+'.blend')
def linear(c):
    return tuple((int(c[i:i+2],16)/255)**2.2 for i in [0,2,4])+(1.,)
def material(c,kind,clay):
    if clay and kind not in ('lamp','window'):c='d9dbdc'
    key=kind+c
    if key in MAT:return MAT[key]
    m=bpy.data.materials.new(key)
    m.diffuse_color=linear(c)
    m.use_nodes=True
    tree=m.node_tree
    p=tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value=m.diffuse_color
    p.inputs['Roughness'].default_value=.72
    if kind in ('lamp','window'):
        p.inputs['Emission Color'].default_value=m.diffuse_color
        p.inputs['Emission Strength'].default_value=2.9 if kind=='lamp' else 1.16
    elif c in ('455966','8e9ca1','233346'):
        p.inputs['Metallic'].default_value=.51
        p.inputs['Roughness'].default_value=.384
    elif not clay:
        coord=tree.nodes.new('ShaderNodeTexCoord')
        scale=tree.nodes.new('ShaderNodeVectorMath')
        scale.operation='MULTIPLY'
        scale.inputs[1].default_value=(1.22,14,13) if c in ('c99a63','dec097','986039') else (14,14,14)
        noise=tree.nodes.new('ShaderNodeTexNoise')
        noise.inputs['Scale'].default_value=5.8
        noise.inputs['Detail'].default_value=3
        bump=tree.nodes.new('ShaderNodeBump')
        bump.inputs['Distance'].default_value=.005
        bump.inputs['Strength'].default_value=.23
        mix=tree.nodes.new('ShaderNodeMixRGB')
        mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.28
        mix.inputs[1].default_value=m.diffuse_color
        tree.links.new(coord.outputs['Object'],scale.inputs[0])
        tree.links.new(scale.outputs[0],noise.inputs['Vector'])
        tree.links.new(noise.outputs['Fac'],mix.inputs[2])
        tree.links.new(mix.outputs[0],p.inputs['Base Color'])
        tree.links.new(noise.outputs['Fac'],bump.inputs['Height'])
        tree.links.new(bump.outputs[0],p.inputs['Normal'])
    MAT[key]=m
    return m

def collection(name):
    if name not in COL:
        c=bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(c)
        COL[name]=c
    return COL[name]

def shape(kind):
    bm=bmesh.new()
    if kind=='rod':bmesh.ops.create_cone(bm,cap_ends=True,segments=24,radius1=.5,radius2=.5,depth=1.)
    elif kind=='oval':bmesh.ops.create_uvsphere(bm,u_segments=16,v_segments=10,radius=.5)
    else:bmesh.ops.create_cube(bm,size=1)
    bm.verts.index_update()
    v=[p.co.copy() for p in bm.verts]
    f=[tuple(p.index for p in face.verts) for face in bm.faces]
    bm.free()
    return v,f

def parts(q,dx,clay):
    groups={}
    for row in q.solids:
        section,kind,c,*vals=row
        groups.setdefault((section,kind,c),[]).append(vals)
    for (section,kind,c),items in groups.items():
        name=NAMES[q.kind]+' · '+section
        pos=[];faces=[]
        v,f=shape(kind)
        for x,y,z,w,d,h,rx,ry,rz in items:
            m=Matrix.Translation((x+dx,y,z))@Euler((rx,ry,rz),'XYZ').to_matrix().to_4x4()@Matrix.Diagonal((w,d,h,1))
            offset=len(pos)
            pos.extend(m@p for p in v)
            faces.extend(tuple(i+offset for i in face) for face in f)
        me=bpy.data.meshes.new(name+' · '+kind)
        me.from_pydata(pos,[],faces)
        me.materials.append(material(c,kind,clay))
        obj=bpy.data.objects.new(name+' · '+c,me)
        collection(name).objects.link(obj)
        obj['part_count']=len(items)
        if kind in ('box','floor'):
            mod=obj.modifiers.new('圆角','BEVEL')
            mod.width=.006;mod.segments=2
            mod.limit_method='ANGLE'
            mod.harden_normals=True
            obj.modifiers.new('加权法线','WEIGHTED_NORMAL')

def placard(rec,dx,name):
    text,x,y,z,w,h,ink,bg,a,size=rec
    cw=max(256,min(3072,round(256*w/h)))
    plain=bg in ['244f79','1f4b42','ebebe3']
    im=Image.new('RGBA',(cw,256),(0,0,0,0) if plain else '#'+bg)
    d=ImageDraw.Draw(im)
    font=ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc',round(256*size))
    if d.textlength(text,font=font)>cw*.94:font=font.font_variant(size=int(256*size*cw*.94/d.textlength(text,font=font)))
    d.text((cw/2,128),text,font=font,anchor='mm',fill='#'+ink)
    stream=BytesIO();im.save(stream,'PNG')
    pic=bpy.data.images.new('标识 '+text,width=cw,height=256)
    pic.filepath_raw='//室内标识/'+pic.name+'.png'
    pic.pack(data=stream.getvalue(),data_len=stream.tell())
    pic.source='FILE'
    mat=bpy.data.materials.new('标识 '+text)
    mat.use_nodes=True
    tex=mat.node_tree.nodes.new('ShaderNodeTexImage');tex.image=pic
    p=mat.node_tree.nodes['Principled BSDF']
    mat.node_tree.links.new(tex.outputs[0],p.inputs['Base Color'])
    if plain:mat.node_tree.links.new(tex.outputs[1],p.inputs['Alpha'])
    if name=='大讲堂':
        mat.node_tree.links.new(tex.outputs[0],p.inputs['Emission Color'])
        p.inputs['Emission Strength'].default_value=.23
    me=bpy.data.meshes.new(text)
    me.from_pydata([(-w/2,0,-h/2),(w/2,0,-h/2),(w/2,0,h/2),(-w/2,0,h/2)],[],[(0,1,2,3)])
    uv=me.uv_layers.new()
    for i,pair in enumerate([(0,0),(1,0),(1,1),(0,1)]):uv.data[i].uv=pair
    me.materials.append(mat)
    obj=bpy.data.objects.new(text,me)
    obj.location=(x+dx,y,z)
    obj.rotation_euler[2]=a
    collection(name+' · 标识').objects.link(obj)

def build(clay):
    MAT.clear();COL.clear()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    sc.name='室内示意 · '+('精细白模' if clay else '材质')
    sc['data_note']='根据校园建筑类型设计的室内示意，暂无室内测绘或实拍校准。'
    sc.unit_settings.system='METRIC'
    sc.world=bpy.data.worlds.new('室内散射')
    sc.world.use_nodes=True
    sc.world.node_tree.nodes['Background'].inputs['Strength'].default_value=.32
    sc.render.engine='CYCLES'
    sc.cycles.samples=64
    sc.cycles.max_bounces=5
    sc.cycles.diffuse_bounces=3
    sc.cycles.glossy_bounces=2
    sc.cycles.use_denoising=True
    sc.cycles.denoiser='OPENIMAGEDENOISE'
    sc.cycles.denoising_use_gpu=False
    sc.cycles.use_adaptive_sampling=True
    sc.cycles.adaptive_threshold=.024
    sc.render.resolution_x=3840;sc.render.resolution_y=2160
    sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGB'
    sc.view_settings.view_transform='AgX'
    sc.view_settings.look='AgX - Medium High Contrast'
    sc.view_settings.exposure=-.15 if clay else .42
    sc.render.filepath='//../渲染/室内示意/'
    raw=rooms()
    for i,q in enumerate(raw):
        name=NAMES[q.kind]
        dx=i*34
        parts(q,dx,clay)
        if not clay:
            for rec in q.text:placard(rec,dx,name)
        for k,(eye,target,lens) in q.views.items():
            cam=bpy.data.cameras.new(k)
            cam.lens=lens;cam.clip_start=.047;cam.clip_end=80
            obj=bpy.data.objects.new(k,cam)
            obj.location=Vector(eye)+Vector((dx,0,0))
            obj.rotation_euler=(Vector(target)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
            collection('相机').objects.link(obj)
        for row in q.solids:
            _,kind,_,x,y,z,w,d,h,*_=row
            if kind!='lamp' or z<2.4 or h>.1:continue
            src=bpy.data.lights.new(name,'AREA')
            src.shape='RECTANGLE';src.size=w;src.size_y=d
            src.energy=23*w*d if q.kind=='school' else 51*w*d if q.kind=='hall' else 21*w*d
            src.color=(1,.939,.867)
            obj=bpy.data.objects.new('顶灯',src)
            obj.location=(x+dx,y,z-.036)
            collection(name+' · 照明').objects.link(obj)
        if q.kind=='hall':
            for row in [-8.5,-2,3]:
                src=bpy.data.lights.new('观众席补光','AREA')
                src.shape='RECTANGLE';src.size=16;src.size_y=5;src.energy=240
                src.color=(.87,.924,1)
                obj=bpy.data.objects.new('观众席补光',src)
                obj.location=(dx,row,7.62)
                collection(name+' · 照明').objects.link(obj)
            for u in [-5,0,5]:
                src=bpy.data.lights.new('台口面光','AREA')
                src.size=3.21;src.energy=183
                obj=bpy.data.objects.new('舞台照明',src)
                obj.location=(dx+u,6.868,6.8)
                obj.rotation_euler=Vector((0,3.6,-3.7)).to_track_quat('-Z','Y').to_euler()
                collection(name+' · 照明').objects.link(obj)
    sc.camera=bpy.data.objects['教室']
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                view=area.spaces.active
                view.region_3d.view_perspective='CAMERA'
                view.overlay.show_overlays=False
                view.shading.color_type='MATERIAL'
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(path(clay)),compress=True)
    print(sc.name,len(sc.objects),sum(o.get('part_count',0) for o in sc.objects),flush=True)

def render(args,clay):
    bpy.ops.wm.open_mainfile(filepath=str(path(clay)))
    sc=bpy.context.scene
    if args.device!='CPU':
        pre=bpy.context.preferences.addons['cycles'].preferences
        pre.compute_device_type=args.device;pre.refresh_devices()
        for d in pre.devices:d.use=d.type==args.device
        print([(d.name,d.type) for d in pre.devices if d.use],flush=True)
        sc.cycles.device='GPU'
    else:
        sc.render.threads_mode='FIXED';sc.render.threads=4
    sc.render.resolution_x=args.width;sc.render.resolution_y=round(args.width*9/16)
    sc.cycles.samples=args.samples
    folder=R if args.width>=3840 else ROOT/'output'/'室内试渲'
    folder.mkdir(parents=True,exist_ok=True)
    for k in args.views or ['教室','走廊','讲堂','食堂','阅览室']:
        sc.camera=bpy.data.objects[k]
        sc.render.filepath=str(folder/(k+('·白模' if clay else '')+'.png'))
        print('Rendering',sc.render.filepath,flush=True)
        bpy.ops.render.render(write_still=True)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('task',choices=['build','render'])
    p.add_argument('--mode',choices=['white','color','both'],default='both')
    p.add_argument('--width',type=int,default=3840)
    p.add_argument('--samples',type=int,default=64)
    p.add_argument('--views',nargs='+')
    p.add_argument('--device',default='CUDA')
    args=p.parse_args()
    for clay in [True,False]:
        if args.mode!='both' and clay!=(args.mode=='white'):continue
        if args.task=='build':build(clay)
        else:render(args,clay)
