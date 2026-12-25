"""Create, reopen and render the editable campus models inside Blender 5.2."""
from pathlib import Path
import sys,os,time,json,argparse,base64,gzip
ROOT=Path(__file__).resolve().parents[1]
lib=ROOT.parent/'TYUT-Grand'/'.work'
for path in ('lib','blendlib'):
    if (lib/path).is_dir():sys.path.insert(0,str(lib/path))
import bpy
from mathutils import Vector,Matrix
from sitekit import *
import mx_site,yx_site
from mx_anchors import TEMPLE,CLOCK,view
from PIL import Image
MODEL=ROOT/'Blender'
REND=ROOT/'渲染'
CACHE=ROOT/'generated'
for p in (MODEL,REND,CACHE):p.mkdir(exist_ok=True)
NAME={'mx':'明向','yx':'迎西'}
LABEL={'gate':'南门','library':'明向图书馆','clock':'钟楼','bridge':'进强桥','arch':'大同坊','hall':'明向大讲堂','forum':'百年学坛','machine':'机械馆','office':'办公楼与南门','electric':'电机馆','oldlib':'迎西图书馆','arena':'体育场馆','gym':'体育馆'}
MATS='石材 玻璃 铺装 草坪 水面 瓦顶 沥青 砖面 莲叶 黄铜 灯具 木构 彩饰 标线 陶土 松针 墨 喷泉 立面 山地 混凝土 栏杆 叶片 远窗 体块 旗帜 跑道 灌木 铜像 树干 石灰 沥青 羽毛 时针 分针 外墙 树冠 地台 标识 跌水 球网'.split()
LABEL.update(mxgate='眀向庙',eastpav='东岸单檐六角亭',westpav='西岸重檐六角亭',stonebridge='湖东石桥')
CAMS={
'mx':{
    '湖畔总览':((204,428,216),(-10,73,13),40),
    '图书馆':((-83,-178,50),(0,0,32),36),
    '图书馆南广场':((-23,-170,3.57),(0,-5,35.37),33),
    '图书馆北立面':((13.47,107.74,2.98),(0,52.38,18.25),20),
    '体育馆':((-344,-217,6.2),(-430,-209,16.8),16),
    '眀向庙':view(TEMPLE,(2.2,-23.1,3.85),5.2,31),
    '门楼北面':view(TEMPLE,(-5.5,22.5,4.6),5.1,31),
    '西岸重檐亭':((-105.68,128.64,2.08),(-112.81,145.25,5.57),27),
    '东岸六角亭':((89.3,115.71,2.21),(77.25,124.37,4.71),25),
    '湖西游廊':((-68.36,178.61,4.08),(-47.71,178.82,4.48),20),
    '滨水步道':((24.48,173.06,2.19),(-12.89,174.05,4.87),24),
    '湖心对岸':((7,121.14,3.52),(5,185.91,8.35),22),
    '湖东石桥':((86.24,127.71,3.19),(98.14,141.27,1.71),28),
    '明向湖':((-68,86,32),(6,172,7.7),26),
    '明向大讲堂':((39,108.5,9),(2,178,10),35),
    '大同坊':((26,148,8.8),(0,111.3,8.9),43),
    '南门':((0,-615,7.02),(0,-570,5.21),22),
    '钟楼':view(CLOCK,(12,-75,17.2),29,21),
    '行思楼':((-55,-129,141),(-166,2,0),34),
    '西区宿舍':((-180.4,-152,114),(-326,-51,4),29),
    '东门大道':((406,6.7,7.6),(226,5.9,2.63),27),
    '图书馆环路':((35,199,144),(-6,8,7),27),
    '西门环岛':((-281,-154,104),(-257,-79,0),35),
    '东田径场':((399,209,3.2),(302,224,6.3),26),
    '进强桥':((-75,-509,17),(-2,-480.7,1.4),31),
    '全景':((695,-1250,1330),(-47,36,0),35,1710),
    '中轴':((60,-732,164),(0,-196,8),35),
    '正投影':((-48,40,1850),(-48,40,0),40,2470)
    },
'yx':{
    '清泽园总览':((191,-315,226),(-22,50,5),44),
    '机械馆':((-32,-16,11.4),(-99,-1,11),35),
    '图书馆':((-7,53,10.2),(-2,124,11.91),27),
    '百年学坛':((16,-28,7.6),(-2,-6,4.9),38),
    '南门':((38,-293,36),(0,-171,5.6),33),
    '体育场':((-10,88,112),(-136,248,8),35),
    '全景':((350,-820,936),(-35,164,0),35,1130),
    '正投影':((-44,162,1550),(-44,162,0),40,1570)
    }
}
def modelpath(code,white=True):
    return MODEL/(NAME[code]+'校区'+('·精细白模' if white else '·材质版')+'.blend')
def scope(path):
    if not path:return bpy.context.scene.collection
    if path not in COLS:
        head,_,last=path.rpartition('/')
        c=bpy.data.collections.new(LABEL.get(last,last))
        scope(head).children.link(c)
        COLS[path]=c
    return COLS[path]
COLS={}
def color(c):
    return tuple(float(k)**2.2 for k in c)+(1.,)
@lru_cache(None)
def material(m,c):
    mat=bpy.data.materials.new(MATS[int(m)]+' · '+'%02X%02X%02X'%tuple(round(k*255) for k in c))
    mat.use_nodes=True
    mat.diffuse_color=color(c)
    nodes=mat.node_tree.nodes
    links=mat.node_tree.links
    main=nodes.get('Principled BSDF')
    main.inputs['Base Color'].default_value=mat.diffuse_color
    main.inputs['Roughness'].default_value={GLASS:.195,WATER:.139,ROOF:.5,BRASS:.34,RAIL:.44,GRASS:.88,BARK:.93}.get(m,.68)
    main.inputs['Metallic'].default_value={GLASS:.55,RAIL:.43,BRASS:.64,COPPER:.4,WATER:.24}.get(m,.0)
    if m==LAMP or m==FOIL:
        main.inputs['Emission Color'].default_value=(1,.68,.35,1) if m==LAMP else (.55,.8,.93,1)
        main.inputs['Emission Strength'].default_value=.77
    mat['type_id']=int(m)
    mat['rgb']=list(c)
    return mat
def detail_materials():
    for mat in bpy.data.materials:
        if 'type_id' not in mat:continue
        m=mat['type_id']
        nodes,links=mat.node_tree.nodes,mat.node_tree.links
        main=nodes.get('Principled BSDF')
        if main is None:continue
        if m in (ROOF,GRASS,ROAD,PAVING,WATER,BRICK,HEDGE,CONC,STONE,CROWN):
            tex=nodes.new('ShaderNodeTexCoord');tex.location=(-1190,240)
            mapping=nodes.new('ShaderNodeMapping');mapping.location=(-991,212)
            links.new(tex.outputs['Object'],mapping.inputs['Vector'])
            source=nodes.new('ShaderNodeTexNoise');source.location=(-745,179)
            links.new(mapping.outputs['Vector'],source.inputs['Vector'])
            source.inputs['Scale'].default_value={GRASS:.61,WATER:2.83,ROAD:5,BRICK:1.82,CROWN:9}.get(m,2.12)
            source.inputs['Detail'].default_value=3.4
            source.inputs['Roughness'].default_value=.63
            if m==WATER:mapping.inputs['Scale'].default_value=(.21,1.18,.22)
            ramp=nodes.new('ShaderNodeValToRGB');ramp.location=(-462,255)
            ca=mat.diffuse_color
            lo,hi={GRASS:(.49,1.12),WATER:(.48,1.34),HEDGE:(.62,1.27),CROWN:(.42,1.41),BRICK:(.75,1.06),ROOF:(.71,1.08)}.get(m,(.87,1.07))
            for i,f in enumerate((lo,hi)):
                el=ramp.color_ramp.elements[i]
                el.position=(.21,.77)[i]
                el.color=tuple(min(1.,v*f) for v in ca[:3])+(1.,)
            links.new(source.outputs['Fac'],ramp.inputs[0])
            links.new(ramp.outputs['Color'],main.inputs['Base Color'])
            bump=nodes.new('ShaderNodeBump');bump.location=(-294,-121)
            links.new(source.outputs['Fac'],bump.inputs['Height'])
            bump.inputs['Strength'].default_value=.19 if m!=WATER else .31
            bump.inputs['Distance'].default_value=.078 if m!=WATER else .115
            links.new(bump.outputs['Normal'],main.inputs['Normal'])
        if m==GLASS:
            main.inputs['Coat Weight'].default_value=.45
        if m==CROWN:
            main.inputs['Subsurface Weight'].default_value=.052
            main.inputs['Subsurface Scale'].default_value=.024
def mesh(name,vertices,faces):
    me=bpy.data.meshes.new(name)
    p=np.ascontiguousarray(vertices,dtype='f4')
    f=np.ascontiguousarray(faces,dtype='i4').reshape(-1,3)
    me.vertices.add(len(p))
    me.vertices.foreach_set('co',p.ravel())
    me.loops.add(f.size)
    me.loops.foreach_set('vertex_index',f.ravel())
    me.polygons.add(len(f))
    me.polygons.foreach_set('loop_start',np.arange(0,f.size,3,dtype='i4'))
    me.update(calc_edges=True)
    return me
def shape_groups():
    result=defaultdict(lambda:defaultdict(list))
    for key,steps in INST.items():
        for a,path in zip(steps,NAMES[key]):
            if path.startswith('地标/'):
                tag='题字' if isinstance(key,tuple) and key[0]=='type' else MATS[int(a[15])]
            elif path.startswith('楼群/'):tag='门窗' if a[15] in (GLASS,RAIL) else '主体'
            else:tag=MATS[int(a[15])]
            result[path,tag][key].append(a)
    return result
def architecture():
    for idx,((path,tag),group) in enumerate(shape_groups().items()):
        folder=scope(path)
        name=folder.name+' · '+tag
        values,faces,slots,lookup=[],[],[],{}
        count=0
        for key,steps in group.items():
            v,f=MESH[key]
            transf=np.asarray(steps,'f4')[:,:12].reshape(-1,3,4).copy()
            if tag in ('时针','分针'):
                for tm in transf:
                    hour=tag=='时针'
                    angle=(10.25*pi/6 if hour else pi*.5)
                    tm[:,:3]=tm[:,:3]@rot(angle,1)
                    tm[:,3]+=tm[:,2]*(.303 if hour else .368)
            pos=v[:,:3]@transf[:,:,:3].transpose(0,2,1)+transf[:,None,:,3]
            tri=f[None,:]+np.arange(len(steps),dtype='i4')[:,None]*len(v)+count
            count+=pos.size//3
            values.append(pos.reshape(-1,3))
            faces.append(tri.reshape(-1,3))
            ids=[]
            for st in steps:
                sig=(int(st[15]),tuple(round(float(c),3) for c in st[12:15]))
                if sig not in lookup:lookup[sig]=len(lookup)
                ids.append(lookup[sig])
            slots.append(np.repeat(np.array(ids,'i4'),len(f)//3))
        vertices=np.concatenate(values)
        center=(vertices.min(axis=0)+vertices.max(axis=0))*.5
        me=mesh(name,vertices-center,np.concatenate(faces))
        for slot in lookup:me.materials.append(material(*slot))
        me.polygons.foreach_set('material_index',np.concatenate(slots))
        obj=bpy.data.objects.new(name,me)
        obj.location=center
        obj['path']=path
        obj['model_id']=idx
        obj['component_count']=sum(map(len,group.values()))
        folder.objects.link(obj)
def botany(site):
    from mathutils import noise
    # Seven irregular crown profiles, clusters of small boughs, forked trunks.
    lib={}
    rand=site.rng
    for j in range(17):
        kind=0 if j<7 else 1 if j<10 else 2 if j<13 else 3 if j<15 else 4
        clear()
        cs=['72964b','80a852','95b85f','92a341','6da160','679659','aec365','72995c','94b46b','638750','80a452','699a54','88ad5a','3d7153','487f64','73a150','a7b54a']
        c=cs[j]
        h=.404 if kind!=4 else .1
        radius=[.345,.19,.39,.174,.46][kind]*rand.uniform(.89,1.14)
        cyl(0,0,h*.68,.022,h*1.36,'725a43',BARK,n=8,top=.52)
        if kind==3:
            for k in range(5):
                cyl(0,0,.33+k*.139,radius*(1-k*.124),.364,tone(c,.77+.066*k),CROWN,n=11,top=.065)
        else:
            dz=[.31,.37,.29,.4,.46][kind]
            z=1-dz
            ball(0,0,z,radius*.84,radius*.84,dz,tone(c,.925),CROWN,n=11)
            for k in range(15 if kind!=4 else 7):
                u=tau*.382*k
                t=rand.uniform(-.53,.68)
                side=radius*sqrt(1-t*t)*rand.uniform(.54,.8)
                a=cos(u)*side;b=sin(u)*side
                cen=z+dz*t
                l=radius*rand.uniform(.27,.55)
                if k<6 and kind!=4:bar((0,0,h*.7),(a,b,cen),.011,'7f6048',BARK,n=5,top=.34)
                ball(a,b,cen,l,l*rand.uniform(.78,1.22),(.51 if kind==2 else .46)*dz*rand.uniform(.73,1.18),tone(c,rand.uniform(.86,1.14)+.066*t),CROWN,n=7)
                if kind==2:
                    ball(a*1.26,b*1.26,cen-.152,.061,.058,.271,tone(c,.89),CROWN,n=6)
        vertices,faces,slots=[],[],[]
        offset=0;palette={}
        for key,steps in INST.items():
            v,f=MESH[key]
            for st in steps:
                trans=np.array(st[:12]).reshape(3,4)
                vv=(v[:,:3]@trans[:,:3].T)+trans[:,3]
                if st[15]==CROWN:
                    phase=vv@np.array([[11.,9.,-17.],[8.,10.,15.],[18.,-19.,3.]])+j
                    vv+=.0101*np.sin(phase)+.0045*np.sin(2.81*phase)
                vertices.append(vv)
                faces.append(f+offset)
                offset+=len(v)
                col=(int(st[15]),tuple(round(v,2) for v in st[12:15]))
                if col not in palette:palette[col]=len(palette)
                slots.extend([palette[col]]*(len(f)//3))
        nm=('行道乔木','杨树','水岸垂柳','常绿针叶','灌木')[kind]+' %02d'%j
        me=mesh(nm,np.concatenate(vertices),np.concatenate(faces))
        for col in palette:me.materials.append(material(*col))
        me.polygons.foreach_set('material_index',np.array(slots,'i4'))
        lib[j]=me
    for x,y,h,kind in site.trees:
        j=rand.choice([range(7),range(7,10),range(10,13),range(13,15),range(15,17)][kind])
        tree=bpy.data.objects.new(lib[j].name,lib[j])
        tree.scale=(h,h,h)
        tree.rotation_euler.z=rand.uniform(-pi,pi)
        tree.location=(x,y,.003)
        tree['species']=kind
        scope('植被/'+lib[j].name).objects.link(tree)
def camera(code,label):
    sc=bpy.context.scene
    obj=bpy.data.objects.get('镜头 · '+label)
    if obj is None:
        data=bpy.data.cameras.new('镜头 · '+label)
        data.clip_start=.15;data.clip_end=4900
        data.sensor_fit='HORIZONTAL'
        obj=bpy.data.objects.new(data.name,data)
        scope('摄影机与照明').objects.link(obj)
    position,target,lens,*extra=CAMS[code][label]
    obj.location=position
    obj.rotation_euler=(Vector(target)-Vector(position)).to_track_quat('-Z','Y').to_euler()
    obj.data.lens=lens
    if extra:obj.data.type='ORTHO';obj.data.ortho_scale=extra[0]
    sc.camera=obj
    return obj
def illumination(white=True):
    sc=bpy.context.scene
    sc.world=bpy.data.worlds.new('自然天空') if sc.world is None else sc.world
    sc.world.use_nodes=True
    bg=sc.world.node_tree.nodes.get('Background')
    bg.inputs['Color'].default_value=(.78,.865,1.,1.) if white else (.57,.753,1.,1.)
    bg.inputs['Strength'].default_value=.43 if white else .73
    sun=bpy.data.objects.get('日光')
    if not sun:
        key=bpy.data.lights.new('日光','SUN')
        sun=bpy.data.objects.new('日光',key)
        scope('摄影机与照明').objects.link(sun)
    sun.data.energy=3.98 if white else 4.18
    sun.data.angle=radians(5.4 if white else 3.6)
    sun.data.color=(1.,.914,.806) if white else (1.,.87,.69)
    sun.location=(230,-310,520)
    direction=Vector((-.95,.73,-.89)) if white else Vector((-.69,-.6,-.925))
    sun.rotation_euler=direction.to_track_quat('-Z','Y').to_euler()
    sc.view_settings.view_transform='AgX'
    sc.view_settings.look='AgX - Medium High Contrast'
    sc.view_settings.exposure=-.29 if white else .49
    sc.render.engine='CYCLES'
    sc.cycles.samples=48
    sc.cycles.max_bounces=4
    sc.cycles.diffuse_bounces=2
    sc.cycles.glossy_bounces=2
    sc.cycles.use_denoising=True
    sc.cycles.use_adaptive_sampling=True
    sc.cycles.adaptive_threshold=.03
    sc.render.resolution_percentage=100
    sc.render.resolution_x=3840
    sc.render.resolution_y=2160
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGB'
    sc.render.image_settings.compression=20
    sc.render.filepath='//../渲染/'
    if white:
        clay=bpy.data.materials.new('精细白模 · 漫反射石膏')
        clay.diffuse_color=(.722,.741,.755,1.)
        clay.use_nodes=True
        p=clay.node_tree.nodes['Principled BSDF']
        p.inputs['Base Color'].default_value=clay.diffuse_color
        p.inputs['Roughness'].default_value=.81
        # Assign directly so the saved scene is clay in material preview as well.
        for me in bpy.data.meshes:
            codes=[m.name for m in me.materials]
            for m in me.materials:m.use_fake_user=True
            me['surface_slots']=json.dumps(codes,ensure_ascii=False)
            for i in range(len(me.materials)):me.materials[i]=clay
    else:
        bpy.context.view_layer.material_override=None
        for me in bpy.data.meshes:
            for i,slot in enumerate(json.loads(me['surface_slots'])):
                me.materials[i]=bpy.data.materials[slot]
def save(file):
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(file),compress=True)
    print('Saved',file.name,file.stat().st_size,flush=True)
def model(code):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    site=(mx_site if code=='mx' else yx_site).main()
    sc=bpy.context.scene
    sc.name=NAME[code]+'校区 · 白模'
    sc.unit_settings.system='METRIC'
    sc['model_coordinate']='X 东 Y 北 Z 上 · 局部模拟尺度，非工程测绘'
    sc['reference']='https://www.tyut.edu.cn/xxgk1/xydl.htm'
    sc['profile']=code
    architecture()
    botany(site)
    illumination()
    for label in CAMS[code]:camera(code,label)
    camera(code,next(iter(CAMS[code])))
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                sp=area.spaces.active
                sp.clip_end=7000;sp.clip_start=.12
                sp.overlay.show_overlays=False
                sp.shading.color_type='SINGLE'
                sp.shading.single_color=(.89,.89,.89)
                sp.shading.show_cavity=True
                sp.shading.cavity_type='BOTH'
                sp.region_3d.view_perspective='CAMERA'
    data=site.meta()
    data['cameras']=CAMS[code]
    meta=json.dumps(data,ensure_ascii=False,separators=(',',':'))
    bpy.data.texts.new('观测点与总图.json').write(meta)
    (CACHE/(code+'.json')).write_text(meta,encoding='utf8')
    stats={'campus':code,'places':len(site.places),'trees':len(site.trees),
        'objects':len(bpy.data.objects),'meshes':len(bpy.data.meshes),'faces_unique':sum(len(m.polygons) for m in bpy.data.meshes),
        'faces_evaluated':sum(len(o.data.polygons) for o in bpy.data.objects if o.type=='MESH'),
        'landscape_components':int(sum(o.get('component_count',0) for o in bpy.data.objects))}
    print(stats,flush=True)
    (CACHE/(code+'-stats.json')).write_text(json.dumps(stats,indent=2),encoding='utf8')
    save(modelpath(code))
def load(code,white):
    bpy.ops.wm.open_mainfile(filepath=str(modelpath(code,white)))
    assert bpy.context.scene['profile']==code
def paint(code):
    load(code,True)
    sc=bpy.context.scene
    sc.name=NAME[code]+'校区 · 材质'
    illumination(False)
    detail_materials()
    import surfaces
    surfaces.finish(code,mesh)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':area.spaces.active.shading.color_type='MATERIAL'
    save(modelpath(code,False))
def render(code,args):
    white=not args.color
    load(code,white)
    sc=bpy.context.scene
    pre=bpy.context.preferences.addons['cycles'].preferences
    if args.device!='CPU':
        pre.compute_device_type=args.device
        pre.refresh_devices()
        for device in pre.devices:device.use=device.type==args.device
        print('Active rendering devices',[(d.name,d.type) for d in pre.devices if d.use],flush=True)
        sc.cycles.device='GPU'
    else:
        sc.cycles.device='CPU';sc.render.threads_mode='FIXED';sc.render.threads=12
    sc.cycles.samples=args.samples
    sc.cycles.adaptive_threshold=.014 if args.samples>=80 else .021 if args.samples>=32 else .053
    sc.render.resolution_x=args.width
    sc.render.resolution_y=round(args.width*9/16)
    sc.render.use_persistent_data=False
    sc.cycles.use_auto_tile=True
    sc.cycles.tile_size=768
    sc.cycles.denoiser='OPENIMAGEDENOISE'
    sc.cycles.denoising_use_gpu=False
    if code=='yx' and not white:
        bpy.data.objects['日光'].rotation_euler=Vector((-.81,.67,-.9)).to_track_quat('-Z','Y').to_euler()
    folder=(REND if args.width>=1920 else ROOT/'output'/'clay')
    folder.mkdir(parents=True,exist_ok=True)
    for label in (args.shots or [next(iter(CAMS[code]))]):
        camera(code,label)
        if not white:
            sc.view_settings.exposure=.55 if label=='湖西游廊' else .09
            sc.world.node_tree.nodes.get('Background').inputs['Strength'].default_value=1.17 if label=='湖西游廊' else .89
        if code=='mx' and label in ('大同坊','湖畔总览','门楼北面','图书馆北立面','体育馆'):
            bpy.data.objects['日光'].rotation_euler=Vector((-.81,-.67,-.9)).to_track_quat('-Z','Y').to_euler()
        elif code=='mx' and label=='明向大讲堂':
            bpy.data.objects['日光'].rotation_euler=Vector((-.91,.81,-.79)).to_track_quat('-Z','Y').to_euler()
        elif code=='mx':
            bpy.data.objects['日光'].rotation_euler=Vector((.83,.64,-.96)).to_track_quat('-Z','Y').to_euler()
        out=folder/(NAME[code]+'·'+label+('·白模' if white else '')+'.png')
        sc.render.filepath=str(out)
        print('Rendering',out,flush=True)
        t0=time.time()
        bpy.ops.render.render(write_still=True)
        print('Rendered',out.name,'in',round(time.time()-t0,2),'s',flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('action',choices=['model','paint','render'])
    p.add_argument('code',choices=['mx','yx','all'])
    p.add_argument('--color',action='store_true')
    p.add_argument('--width',type=int,default=1280)
    p.add_argument('--samples',type=int,default=6)
    p.add_argument('--device',default='CUDA')
    p.add_argument('shots',nargs='*')
    args=p.parse_intermixed_args()
    for code in (['mx','yx'] if args.code=='all' else [args.code]):
        COLS.clear();material.cache_clear()
        if args.action=='model':model(code)
        if args.action=='paint':paint(code)
        if args.action=='render':render(code,args)
