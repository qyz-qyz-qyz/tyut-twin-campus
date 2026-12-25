"""Use the same contours and instances in the offline twin and in editable Cycles files."""
import argparse,sys,json,math
from pathlib import Path
import room_blender as rb
from room_blender import bpy,Vector,ROOT,collection,material
from libraries import floors
import numpy as np, mapbox_earcut as earcut
from mathutils import Vector
from math import pi
def file(clay):
    return ROOT/'Blender'/('两馆楼层·'+('精细白模' if clay else '材质')+'.blend')
def deck(q,dx,clay):
    for ceiling in [False,True]:
        typ='顶棚' if ceiling else '水磨石地面'
        mat=material('eeeae0' if ceiling else ('ddd5c4' if q.site=='mx' else 'e1d2b7'),'box' if ceiling else 'floor',clay)
        if not ceiling:
            p=mat.node_tree.nodes['Principled BSDF']
            p.inputs['Roughness'].default_value=.46
            if not clay and 'Floorgrid' not in mat.node_tree.nodes:
                tree=mat.node_tree
                tex=tree.nodes.new('ShaderNodeTexBrick')
                tex.name='Floorgrid';tex.offset=0
                tex.inputs['Scale'].default_value=1.
                tex.inputs['Brick Width'].default_value=.91
                tex.inputs['Row Height'].default_value=.91
                tex.inputs['Mortar Size'].default_value=.0021
                tex.inputs['Mortar Smooth'].default_value=.52
                tex.inputs['Color1'].default_value=rb.linear('dfd9cc')
                tex.inputs['Color2'].default_value=rb.linear('e5dfd3')
                tex.inputs['Mortar'].default_value=rb.linear('95897a')
                coord=tree.nodes.new('ShaderNodeTexCoord')
                tree.links.new(coord.outputs['Object'],tex.inputs['Vector'])
                tree.links.new(tex.outputs[0],p.inputs['Base Color'])
        z=q.height if ceiling else 0
        dz=.15 if ceiling else -.15
        verts=[];tris=[]
        for body in q.polygons:
            pts=np.array([p for r in body for p in r],dtype=np.float64)
            ends=np.cumsum([len(r) for r in body],dtype=np.uint32)
            first=len(verts);n=len(pts)
            verts.extend([(dx+x,y,z+a) for a in [0,dz] for x,y in pts])
            for tri in earcut.triangulate_float64(pts,ends).reshape(-1,3):
                row=[first+int(v) for v in tri]
                if ceiling:row.reverse()
                tris.append(row);tris.append([v+n for v in row[::-1]])
            for r in body:
                for i in range(len(r)):
                    a,b=first+i,first+(i+1)%len(r)
                    tris.append((a,b,b+n,a+n) if ceiling else (b,a,a+n,b+n))
                first+=len(r)
        mesh=bpy.data.meshes.new(typ);mesh.from_pydata(verts,[],tris);mesh.materials.append(mat)
        obj=bpy.data.objects.new(q.plate+' · '+typ,mesh)
        collection(q.plate+' · 建筑').objects.link(obj)

def light(name,position,dimensions,power,collection_name):
    src=bpy.data.lights.new(name,'AREA')
    src.shape='RECTANGLE';src.size,src.size_y=dimensions;src.energy=power
    src.color=(1.,.944,.884)
    obj=bpy.data.objects.new(name,src);obj.location=position;collection(collection_name).objects.link(obj)

def build(clay):
    rb.MAT.clear();rb.COL.clear()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    s.name='图书馆 · 楼层分解'
    s['用途']='校方馆藏布局图提供楼层功能和大致轮廓。门、桌椅、楼高和比例为推定，各层沿 X 分开展示。'
    s.unit_settings.system='METRIC'
    s.world=bpy.data.worlds.new('白昼散射')
    s.world.use_nodes=True
    s.world.node_tree.nodes['Background'].inputs['Strength'].default_value=.33
    s.render.engine='CYCLES'; s.cycles.samples=96
    s.cycles.max_bounces=5;s.cycles.diffuse_bounces=3;s.cycles.glossy_bounces=2
    s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.denoising_use_gpu=False
    s.cycles.adaptive_threshold=.019;s.cycles.use_adaptive_sampling=True
    s.render.resolution_x=3840;s.render.resolution_y=2160;s.render.resolution_percentage=100
    s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
    s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
    s.view_settings.exposure=.2 if clay else .84
    s.render.filepath='//../渲染/室内示意/'
    for i,q in enumerate(floors()):
        dx=i*120
        name=rb.NAMES[q.kind]=q.plate
        print('Building',name,len(q.solids),flush=True)
        rb.parts(q,dx,clay)
        deck(q,dx,clay)
        if not clay:
            for rec in q.text:rb.placard(rec,dx,name)
        for obj in list(bpy.data.objects):
            if obj.type=='MESH' and obj.name.startswith(name+' · ') and obj.get('part_count',0)>900:
                for mod in list(obj.modifiers):obj.modifiers.remove(mod)
        for row in q.solids:
            _,kind,c,x,y,z,w,d,h,*rest=row
            if kind=='lamp' and z>3.55 and w>2 and d<.1 and y%1>.5:
                light(name+' 顶灯',(x+dx,y+.24,z-.04),(w,1.09),104 if clay else 135,name+' · 照明')
        eye,target,lens=q.views[name]
        cam=bpy.data.cameras.new(name)
        cam.lens=lens;cam.clip_start=.05;cam.clip_end=160
        obj=bpy.data.objects.new(name,cam);obj.location=Vector(eye)+Vector((dx,0,0))
        obj.rotation_euler=(Vector(target)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
        collection('漫游机位').objects.link(obj)
        obj['馆藏布局']=q.source;obj['楼层']=q.title
        marker=s.timeline_markers.new(name,frame=i+1);marker.camera=obj
        group=bpy.data.collections.new(name)
        s.collection.children.link(group)
        for section,child in rb.COL.items():
            if section.startswith(name+' · '):
                group.children.link(child)
                s.collection.children.unlink(child)
    s.frame_start=1;s.frame_end=10;s.camera=bpy.data.objects['明向馆2F'];s.frame_set(2)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                sp=area.spaces.active
                sp.region_3d.view_perspective='CAMERA'
                sp.overlay.show_overlays=False
                sp.shading.color_type='MATERIAL';sp.clip_end=2400
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(file(clay)),compress=True)
    print('SAVED',file(clay),flush=True)
def render(args,clay):
    bpy.ops.wm.open_mainfile(filepath=str(file(clay)))
    s=bpy.context.scene
    pref=bpy.context.preferences.addons['cycles'].preferences
    pref.compute_device_type='CUDA';pref.refresh_devices()
    for dev in pref.devices:dev.use=dev.type=='CUDA'
    used=[dev.name for dev in pref.devices if dev.use];print('CUDA',used,flush=True)
    if not used:raise RuntimeError('CUDA not available')
    s.cycles.device='GPU';s.cycles.samples=args.samples or (56 if clay else 96)
    s.render.resolution_x=args.width;s.render.resolution_y=round(args.width*9/16)
    out=ROOT/'渲染'/'室内示意' if args.width==3840 else ROOT/'output'/'楼层试渲'
    out.mkdir(exist_ok=True)
    for marker in sorted(s.timeline_markers,key=lambda m:m.frame):
        name=marker.name
        if args.levels and marker.frame not in args.levels:continue
        s.frame_set(marker.frame);s.camera=marker.camera
        for child in s.collection.children:child.hide_render=child.name not in (name,'漫游机位')
        s.render.filepath=str(out/(name+('·白模' if clay else '')+'.png'))
        print('Rendering',s.camera.name,s.render.filepath,flush=True)
        bpy.ops.render.render(write_still=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('task',choices=['build','render','all'])
    p.add_argument('--width',type=int,default=3840);p.add_argument('--samples',type=int)
    p.add_argument('--mode',choices=['white','color','both'],default='both')
    p.add_argument('--levels',nargs='+',type=int)
    args=p.parse_args()
    for clay in [True,False]:
        if args.mode!='both' and clay!=(args.mode=='white'):continue
        if args.task in ('build','all'):build(clay)
        if args.task in ('render','all'):render(args,clay)

