import * as T from './vendor/three.module.js'
import {names} from './catalog.js'
import {putDeck,onDeck,tracePlan} from './libraries.js'

// Outdoor arrival and nearby door areas are kept separate from estimated room coordinates.
export const doors={
  mx:{
    xingsi:['school',[-89,16],[-111,22],[-151,74]],
    hall:['hall',[0,225],[0,213],[0,173]],
    jingya:['dining',[-296,62],[-302,82],[-278,100]],
    library:['reading',[0,-105],[0,-75],[14,94],[0,83]]
  },
  yx:{
    machine:['school',[-58,4],[-70,0],[-103,-33]],
    boxue:['school',[140,144],[140,154]],
    oldlib:['reading',[0,74],[0,101],[0,108]],
    canteen:['dining',[10,266],[10,275]]
  }
}
const ink=new T.Color()
let data
export async function getRooms(){
  if(!data){
    const r=await fetch('./rooms.json')
    if(!r.ok)throw Error('室内数据载入失败')
    data=await r.json()
  }
  return data
}
export function entrance(w){
  if(!w.active||w.ride.active||w.room)return null
  const [x,y]=w.pos
  let nearest=13.5,building
  for(const [name,[kind,...spots]] of Object.entries(doors[w.engine.code])){
    for(const [u,v] of spots){
      const d=Math.hypot(u-x,v-y)
      if(d<nearest){nearest=d;building=name}
    }
  }
  return building?['enter','进入'+names[building],building]:null
}

function sign(root,record){
  const [text,x,y,z,w,h,c,bg,a,scale]=record
  const canvas=document.createElement('canvas')
  canvas.width=Math.min(2048,Math.max(384,Math.round(150*w/h)))
  canvas.height=150
  const ctx=canvas.getContext('2d')
  const onPanel=['244f79','1f4b42','ebebe3'].includes(bg)
  if(!onPanel){ctx.fillStyle='#'+bg;ctx.fillRect(0,0,canvas.width,canvas.height)}
  ctx.fillStyle='#'+c
  ctx.font='600 '+Math.round(150*scale)+'px "Microsoft YaHei UI",sans-serif'
  ctx.textBaseline='middle';ctx.textAlign='center'
  ctx.fillText(text,canvas.width*.5,76,canvas.width*.94)
  const tex=new T.CanvasTexture(canvas)
  tex.colorSpace=T.SRGBColorSpace;tex.anisotropy=4
  const m=new T.Mesh(new T.PlaneGeometry(w,h),new T.MeshBasicMaterial({map:tex,transparent:onPanel,depthWrite:!onPanel}))
  m.position.set(x,y,z)
  m.rotation.order='ZXY';m.rotation.set(Math.PI/2,0,a)
  root.add(m)
  return m
}

function geometry(kind){
  if(kind==='rod')return new T.CylinderGeometry(.5,.5,1,14).rotateX(Math.PI/2)
  if(kind==='oval')return new T.SphereGeometry(.5,10,7)
  return new T.BoxGeometry()
}

function material(kind){
  if(kind==='lamp')return new T.MeshBasicMaterial({color:0xffffef})
  if(kind==='window')return new T.MeshBasicMaterial({color:0xffffff})
  const mat=new T.MeshLambertMaterial()
  mat.onBeforeCompile=shader=>{
    shader.vertexShader='varying vec3 roomP;\n'+shader.vertexShader.replace('#include <project_vertex>',`
      #include <project_vertex>
      roomP=(modelMatrix*instanceMatrix*vec4(transformed,1.)).xyz;
    `)
    shader.fragmentShader='varying vec3 roomP;\n'+shader.fragmentShader.replace('#include <color_fragment>',`
      #include <color_fragment>
      vec2 grid=roomP.xy/vec2(.81,.81);
      vec2 dist=abs(fract(grid)-.5)/max(vec2(.001),fwidth(grid));
      float seam=1.-min(min(dist.x,dist.y),1.);
      float nearby=1.-smoothstep(1.,21.,length(cameraPosition-roomP));
      float wallFalloff=1.-.16*smoothstep(8.9,10.,abs(roomP.x));
      diffuseColor.rgb*=wallFalloff;
      ${kind==='floor'?'diffuseColor.rgb*=1.-.21*seam*nearby;':''}
      diffuseColor.rgb*=.934+.066*max(0.,sin(roomP.z*1.18));
    `)
  }
  mat.customProgramCacheKey=()=>'room-'+kind
  return mat
}

function fitout(q,root){
  const meshTypes=new Map(),dummy=new T.Object3D()
  for(const solid of q.solids){
    const kind=solid[1]
    if(!meshTypes.has(kind))meshTypes.set(kind,[])
    meshTypes.get(kind).push(solid)
  }
  for(const [kind,items] of meshTypes){
    const inst=new T.InstancedMesh(geometry(kind),material(kind),items.length)
    for(const [i,[section,type,color,x,y,z,w,d,h,rx,ry,rz]] of items.entries()){
      dummy.position.set(x,y,z)
      dummy.rotation.order='ZYX';dummy.rotation.set(rx,ry,rz)
      dummy.scale.set(w,d,h);dummy.updateMatrix()
      inst.setMatrixAt(i,dummy.matrix)
      inst.setColorAt(i,ink.set('#'+color))
    }
    inst.name=kind;inst.receiveShadow=false
    root.add(inst)
  }
  for(const rec of q.text)sign(root,rec)
}
function softContacts(q,root){
  const [x0,y0,x1,y1]=q.bounds
  for(let floor=0;floor<(q.kind==='school'?2:1);floor++){
    if(q.kind==='hall')continue
    const c=document.createElement('canvas')
    c.width=c.height=768
    const ctx=c.getContext('2d')
    ctx.setTransform(768/(x1-x0),0,0,-768/(y1-y0),-768*x0/(x1-x0),768*y1/(y1-y0))
    ctx.filter='blur(6px)'
    ctx.fillStyle='#1f232c57'
    for(const [f,x,y,w,d] of q.blocks)if(f===floor)ctx.fillRect(x-w/2-.04,y-d/2-.04,w+.08,d+.08)
    if(floor)ctx.clearRect(7,0,3,7.08)
    const m=new T.Mesh(new T.PlaneGeometry(x1-x0,y1-y0),new T.MeshBasicMaterial({map:new T.CanvasTexture(c),transparent:true,depthWrite:false}))
    m.position.set((x0+x1)/2,(y0+y1)/2,floor*3.93+.008)
    root.add(m)
  }
}

export class RoomSurface{
  constructor(q){
    this.q=q
    this.floor=0
    this.radius=q.kind==='hall'?17:10.4
    this.blocks=[0,1].map(i=>q.blocks.filter(r=>r[0]===i))
    this.library=!!q.polygons
  }
  inStairs(x,y){
    return this.q.kind==='school'&&x>7.05&&y>=0&&y<=7.084
  }
  obstacle(x,y,cam=false){
    if(this.library&&!onDeck(this.q,x,y,cam?.25:.51))return true
    const [l,b,r,t]=this.q.bounds,margin=cam?.164:.366
    if(x<l+margin||x>r-margin||y<b+margin||y>t-margin)return true
    if(this.inStairs(x,y)){
      if(this.floor&&y<.28)return true
      return x<7.42||x>9.6
    }
    for(const [,u,v,w,d,tall] of this.blocks[this.floor]){
      if(cam&&!tall)continue
      const gap=cam?.16:.23
      if(Math.abs(x-u)<w*.5+gap&&Math.abs(y-v)<d*.5+gap)return true
    }
    return false
  }
  heightAt(x,y){
    if(this.obstacle(x,y))return NaN
    if(this.library)return 0
    if(this.inStairs(x,y))return Math.min(23,Math.floor(y/.308)+1)*3.93/23
    let z=this.floor*3.93
    for(const [f,u,v,w,d,h] of this.q.decks)if(f===this.floor&&Math.abs(x-u)<=w*.5+.004&&Math.abs(y-v)<=d*.5+.004)z=Math.max(z,this.floor*3.93+h)
    return z
  }
  cameraBlocked(x,y){return this.obstacle(x,y,true)}
  nearest(x,y,max=9){
    if(!this.obstacle(x,y))return [x,y,0]
    let best=null,dist=max
    for(let r=.25;r<=max;r+=.25)for(let i=0;i<Math.ceil(2*Math.PI*r/.22);i++){
      const a=i*.22/r,u=x+r*Math.cos(a),v=y+r*Math.sin(a),d=Math.hypot(u-x,v-y)
      if(d>=dist||this.obstacle(u,v))continue
      best=[u,v,0];dist=d
    }
    return best
  }
  track(p){
    if(this.inStairs(...p))this.floor=Number(p[2]>1.97)
  }
  map(ctx,x,y,k,point){
    const [a,b,c,d]=this.q.bounds
    ctx.fillStyle='#e2ddd0';ctx.fillRect((a-x)*k,(y-d)*k,(c-a)*k,(d-b)*k)
    if(this.library){
      tracePlan(ctx,this.q.polygons,u=>(u-x)*k,v=>(y-v)*k)
      ctx.fillStyle='#faf7ee';ctx.fill('evenodd');ctx.lineWidth=Math.max(1,k*.38);ctx.strokeStyle='#274b5d';ctx.stroke()
      for(const [,u,v,w,h,tall] of this.q.blocks){ctx.fillStyle=tall?'#617c82':'#b49369';ctx.fillRect((u-w/2-x)*k,(y-v-h/2)*k,w*k,h*k)}
      for(const [i,zone] of this.q.zones.entries()){
        point(zone.x,zone.y,zone.kind==='lift'?'#f3b54b':zone.kind==='door'?'#d45236':'#128c7c',zone.kind==='read'?5:7)
        ctx.fillStyle='white';ctx.font='700 11px Arial';ctx.textAlign='center';ctx.textBaseline='middle'
        ctx.fillText(String(i+1),(zone.x-x)*k,(y-zone.y)*k)
      }
      return
    }
    for(const [,u,v,w,h,tall] of this.blocks[this.floor]){
      ctx.fillStyle=tall?'#536976':'#b79873'
      ctx.fillRect((u-w/2-x)*k,(y-v-h/2)*k,w*k,h*k)
    }
    if(this.q.kind==='school'){
      ctx.fillStyle='#a6b2bc'
      for(let i=0;i<12;i++)ctx.fillRect((7.1-x)*k,(y-.574*i-.538)*k,k*2.8,k*.42)
    }
    for(const [f,kind,u,v] of this.q.actions){
      if(f===this.floor)point(u,v,kind==='exit'?'#d65b31':kind==='floor'?'#2461ab':'#187664',kind==='sit'?6:9)
    }
  }
}

export class Interior extends RoomSurface{
  constructor(w,k,q){
    super(q)
    this.w=w;this.k=k
    this.root=new T.Group()
    this.root.name=names[k]+' · 室内示意'
    if(this.library)this.root.name=q.plate+' · 建筑模型'
    this.initial={pos:w.pos.slice(),pitch:w.pitch,yaw:w.yaw,first:w.first,distance:w.distance}
    if(this.library)putDeck(q,this.root)
    fitout(q,this.root)
    if(!this.library)softContacts(q,this.root)
    this.root.add(new T.HemisphereLight(0xfff9ee,0xe8d4bb,2.13))
    const lamp=new T.DirectionalLight(0xfff6eb,1.15)
    lamp.position.set(-6,1,8)
    this.root.add(lamp)
    w.engine.scene.add(this.root)
  }
  get title(){
    return this.library?this.q.plate+' · '+this.q.title:names[this.k]+(this.q.kind==='school'?' '+(this.floor+1)+'F':'')
  }
  teleport(x,y,yaw=0,floor=0){
    this.floor=floor
    const w=this.w,z=this.heightAt(x,y)
    if(!Number.isFinite(z))throw Error('室内落点不可达 '+[x,y])
    w.stopMotion()
    w.pos=[x,y,z];w.groundZ=z
    w.yaw=yaw;w.pitch=w.first?-.05:-.153
    w.avatar.rotation.z=-yaw
    w.radius=w.distance
    w.engine.queue()
  }
  enter(){
    const w=this.w,e=w.engine
    w.ride.toggle(false)
    w.room=this;w.surface=this
    e.root.visible=false;e.sun.visible=e.sky.visible=false
    w.first=true;w.distance=2.51
    this.teleport(...this.q.start)
    this.lighting()
  }
  lighting(){
    const e=this.w.engine
    const light=e.climate.uniforms.day.value
    for(const m of this.root.children){
      if(m.name==='window')m.material.color.set(0x203048).lerp(new T.Color(0xffffff),light)
      if(m.isHemisphereLight)m.intensity=1.85+.64*light
    }
    e.climate.sky.visible=e.climate.snow.visible=e.climate.rain.visible=false
    e.scene.fog.density=0
  }
  leave(){
    const w=this.w,e=w.engine
    this.dispose()
    e.root.visible=true;e.sun.visible=e.sky.visible=true
    w.room=null;w.surface=e.surface
    w.stopMotion()
    Object.assign(w,this.initial)
    w.avatar.rotation.z=-w.yaw
    w.radius=w.distance
    w.groundZ=w.pos[2]
    w.shadowX=NaN
    e.climate.set()
    e.queue(true)
  }
  dispose(){
    this.root.removeFromParent()
    this.root.traverse(m=>{
      if(m.isInstancedMesh)m.dispose()
      m.geometry?.dispose();m.material?.map?.dispose();m.material?.dispose()
    })
  }
  nearby(){
    if(this.seated)return ['stand','起身']
    if(this.ceremony)return ['finish','结束典礼']
    const [x,y]=this.w.pos
    let closest=Infinity,action=null
    for(const [level,type,u,v,r,title,...data] of this.q.actions){
      if(level!==this.floor)continue
      const d=Math.hypot(u-x,v-y)
      if(d>r||d>=closest)continue
      action=[type,title,...data]
      closest=d
    }
    return action
  }
  sit(dest){
    const w=this.w
    this.seated={pos:w.pos.slice(),first:w.first,yaw:w.yaw,pitch:w.pitch}
    w.stopMotion()
    w.first=true
    w.pos=dest.slice(0,3);w.groundZ=dest[2]
    w.yaw=dest[3];w.pitch=.016
    w.engine.queue()
  }
  stand(){
    const w=this.w
    Object.assign(w,this.seated)
    w.groundZ=w.pos[2];w.avatar.rotation.z=-w.yaw
    this.seated=null
    w.stopMotion()
  }
  celebrate(on){
    this.ceremony=on
    if(!this.banner){
      this.banner=new T.Group()
      this.root.add(this.banner)
      sign(this.banner,['毕 业 快 乐',0,11.96,5.48,14.98,2.26,'ffe8ac','852333',0,.67])
      sign(this.banner,['太 原 理 工 大 学',0,11.96,3.35,14.98,2.035,'fff0cf','852333',0,.41])
      sign(this.banner,['求 实 创 新',0,11.96,2.091,14.98,.832,'ffe5af','852333',0,.49])
      const lamp=new T.PointLight(0xffc66e,62,16)
      lamp.position.set(0,8.06,4.75)
      this.banner.add(lamp)
    }
    this.banner.visible=on
    this.w.engine.queue()
  }
  changeBoard(x,y,z){
    if(this.board)this.board.visible=!this.board.visible
    else this.board=sign(this.root,['E = ½ m v²',x,y-.026,z+.18,3.067,.899,'f5deb1','1b4a41',0,.62])
    this.w.engine.queue()
  }
}
