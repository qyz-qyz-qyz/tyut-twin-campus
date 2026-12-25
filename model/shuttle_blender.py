"""Prepare local, editable white and color versions of both TYUT shuttle silhouettes."""
import sys,json,gzip
from io import BytesIO
from room_blender import ROOT,B,bpy,collection,COL,MAT,material,linear,Image,ImageFont,ImageDraw

from mathutils import Vector

def emblem(tag):
    im=Image.new('RGBA',(1024,160) if tag=='侧面校名' else (512,512),(52,61,131,255) if tag=='门徽' else (0,0,0,0))
    d=ImageDraw.Draw(im)
    if tag=='侧面校名':
        d.text((512,80),'太原理工大学',font=ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc',108),anchor='mm',fill='#232961')
    else:
        if tag=='车头':
            f=ImageFont.truetype('C:/Windows/Fonts/georgiab.ttf',68)
            d.text((256,81),'TYUT',font=f,anchor='mm',fill='#232961')
        size={'门徽':432,'车头':201,'校徽':510}[tag]
        im2=Image.open(ROOT/'web/views/seal.png').convert('RGBA').resize((size,size),Image.Resampling.LANCZOS)
        if tag=='门徽':
            mask=im2.getchannel('A')
            im2=Image.new('RGBA',(size,size),'white');im2.putalpha(mask)
        im.alpha_composite(im2,((512-size)//2,(512-size)//2))
    s=BytesIO();im.save(s,'PNG')
    pic=bpy.data.images.new(tag,width=im.width,height=im.height,alpha=True)
    pic.filepath_raw='//车体标识/'+tag+'.png'
    pic.pack(data=s.getvalue(),data_len=s.tell());pic.source='FILE'
    m=bpy.data.materials.new(tag)
    m.use_nodes=True
    tree=m.node_tree
    img=tree.nodes.new('ShaderNodeTexImage');img.image=pic
    p=tree.nodes['Principled BSDF']
    tree.links.new(img.outputs[0],p.inputs['Base Color'])
    tree.links.new(img.outputs[1],p.inputs['Alpha'])
    return m

def build(white):
    COL.clear();MAT.clear()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    sc.name='太理小白龙 · '+('白模' if white else '材质')
    sc['来源']='太原理工大学后勤保障处 2023 年出行服务配图。尺寸、驾驶室和座椅为外观估计。'
    sc['参考网址']='https://houqin.tyut.edu.cn/info/1018/4295.htm'
    sc.unit_settings.system='METRIC'
    glass=bpy.data.materials.new('车窗')
    glass.use_nodes=True
    p=glass.node_tree.nodes['Principled BSDF']
    p.inputs['Roughness'].default_value=.095
    p.inputs['Base Color'].default_value=(.62,.77,.875,1.)
    p.inputs['Transmission Weight'].default_value=.82
    p.inputs['Alpha'].default_value=.55
    marks={}
    rows=json.loads(gzip.decompress((ROOT/'output/小白龙网格.json.gz').read_bytes()).decode('utf8'))
    for row in rows:
        graphic=row.get('graphic')
        if graphic and white:continue
        name=row['name']
        me=bpy.data.meshes.new(name)
        me.from_pydata(row['vertices'],[],row['faces'])
        if graphic:
            if graphic not in marks:marks[graphic]=emblem(graphic)
            me.materials.append(marks[graphic])
            uv=me.uv_layers.new()
            for i,v in enumerate(row['uv']):uv.data[i].uv=v
        elif row.get('glass') and not white:me.materials.append(glass)
        elif white:me.materials.append(material('dddddd','car',True))
        else:
            slots={}
            for face,c in zip(me.polygons,row['colors']):
                if c not in slots:
                    slots[c]=len(slots)
                    m=material(c,'car',False)
                    p=m.node_tree.nodes['Principled BSDF']
                    p.inputs['Roughness'].default_value=.337
                    me.materials.append(m)
                face.material_index=slots[c]
        obj=bpy.data.objects.new(name,me)
        collection(row['model']).objects.link(obj)
    bpy.ops.mesh.primitive_plane_add(size=400,location=(0,0,-.004))
    floor=bpy.context.object;floor.name='展示台'
    floor.data.materials.append(material('c7cdd1','floor',False))
    sc.world=bpy.data.worlds.new('天光');sc.world.use_nodes=True
    sc.world.node_tree.nodes['Background'].inputs['Strength'].default_value=.71
    for pos,energy,size in [((-4,5,6),940,4.7),((4,3,5),550,5.1),((1,-4,6),980,5.7)]:
        src=bpy.data.lights.new('柔光','AREA')
        src.size=size;src.energy=energy
        lamp=bpy.data.objects.new('柔光',src)
        lamp.location=pos
        lamp.rotation_euler=(Vector((0,0,.96))-Vector(pos)).to_track_quat('-Z','Y').to_euler()
        collection('布光').objects.link(lamp)
    for name,loc,look,mm in [('车队',(-7.2,9.64,3.66),(0,.36,1.03),47),('火车头款',(-6.43,5.86,1.59),(-1.225,.58,1.035),43),('圆头款',(5.98,6.57,1.86),(1.27,.135,1.015),46)]:
        c=bpy.data.cameras.new(name);c.lens=mm
        ob=bpy.data.objects.new(name,c)
        ob.location=loc
        ob.rotation_euler=(Vector(look)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
        collection('摄影机').objects.link(ob)
    # Keep camera and visible objects bound to the same timeline frame in the editable file.
    sc.frame_end=3
    for frame,name in enumerate(('车队','火车头款','圆头款'),1):
        sc.timeline_markers.new(name,frame=frame).camera=bpy.data.objects[name]
        for model in ('火车头款','圆头款'):
            for ob in bpy.data.collections['小白龙 · '+model].objects:
                ob.hide_render=ob.hide_viewport=frame!=1 and model!=name
                ob.keyframe_insert('hide_render',frame=frame)
                ob.keyframe_insert('hide_viewport',frame=frame)
    sc.frame_set(1)
    sc.camera=bpy.data.objects['车队']
    sc.render.engine='CYCLES';sc.cycles.samples=64
    sc.cycles.use_denoising=True
    sc.cycles.denoising_use_gpu=False
    sc.cycles.max_bounces=6;sc.cycles.diffuse_bounces=3
    sc.view_settings.view_transform='AgX'
    sc.view_settings.look='AgX - Medium High Contrast'
    sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB'
    sc.render.resolution_x=3840;sc.render.resolution_y=2160;sc.render.resolution_percentage=100
    sc.render.filepath='//../渲染/小白龙/'
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                v=area.spaces.active
                v.region_3d.view_perspective='CAMERA'
                v.overlay.show_overlays=False;v.shading.color_type='MATERIAL'
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(B/(sc.name+'.blend')),compress=True)
    print(sc.name,len(sc.objects),'objects',flush=True)

def render(white,quick=False):
    path=B/('太理小白龙 · '+('白模' if white else '材质')+'.blend')
    bpy.ops.wm.open_mainfile(filepath=str(path))
    sc=bpy.context.scene
    target=ROOT/'output/室内试渲' if quick else ROOT/'渲染/小白龙'
    target.mkdir(parents=True,exist_ok=True)
    if quick:
        sc.render.resolution_percentage=25;sc.cycles.samples=8
        sc.render.threads_mode='FIXED';sc.render.threads=3
    else:
        prefs=bpy.context.preferences.addons['cycles'].preferences
        prefs.compute_device_type='CUDA';prefs.refresh_devices()
        for d in prefs.devices:d.use=d.type=='CUDA'
        sc.cycles.device='GPU'
    for frame,key in enumerate(('车队','火车头款','圆头款'),1):
        if ('--singles' in sys.argv and frame==1) or (quick and '--singles' not in sys.argv and frame!=1):continue
        sc.frame_set(frame)
        sc.camera=bpy.data.objects[key]
        for model in ('火车头款','圆头款'):
            assert all(ob.hide_render==(frame!=1 and model!=key) for ob in bpy.data.collections['小白龙 · '+model].objects)
        print('Rendering',key,frame,flush=True)
        sc.render.filepath=str(target/(key+('·白模' if white else '')+'.png'))
        bpy.ops.render.render(write_still=True)

if __name__=='__main__':
    if 'render' in sys.argv:
        for w in [True,False]:render(w)
    else:
        for w in [True,False]:build(w)
        render(False,True)
