import * as T from './vendor/three.module.js'
import {Joint} from './student.js'
import {campusPaths,footPaths} from './routes.js'
import {shuttle} from './shuttle.js'

const steel=0x6c7d82,ink=0x192637,warm=0xf3e9d5,skin=0xd69c76,lemon=0xffba47,white=0xf5f6f4
const pi=Math.PI
let contact
function shadow(root,w,d){
  if(!contact){
    const c=document.createElement('canvas')
    c.width=c.height=64
    const ctx=c.getContext('2d'),g=ctx.createRadialGradient(32,32,4,32,32,31)
    g.addColorStop(0,'#121827ae');g.addColorStop(.49,'#181c2777');g.addColorStop(1,'#10152b00')
    ctx.fillStyle=g;ctx.fillRect(0,0,64,64)
    contact=new T.MeshBasicMaterial({map:new T.CanvasTexture(c),transparent:true,depthWrite:false})
  }
  const m=new T.Mesh(new T.PlaneGeometry(w,d),contact)
  m.position.z=.046
  root.add(m)
}


function character(color,index,role){
  const rider=role==='rider',guard=role==='guard'
  const root=new T.Group(),a=new Joint(root)
  const hf=guard?0x142f4b:color,pants=index%2?0x293746:0x43536e
  const z=rider?.826:.925,y=rider?-.17:0
  a.tube(hf,0,y,z+.256,.217,.183,.462,.68)
  a.oval(hf,0,y,z+.463,.224,.136,.08)
  a.oval(pants,0,y,z,.176,.125,.122)
  a.tube(skin,0,y,z+.522,.075,.075,.128)
  a.oval(skin,0,y+.01,z+.663,.106,.118,.143)
  a.oval(0x2b2323,0,y-.02,z+.735,.119,.127,.096)
  a.oval(0x2b2323,0,y-.074,z+.657,.099,.053,.106)
  for(const s of [-1,1]){
    a.oval(ink,s*.044,y+.123,z+.673,.008,.006,.011)
    a.oval(hf,s*.218,y,z+.434,.075,.084,.097)
  }
  if(guard){
    a.tube(0xafe12b,0,y,z+.29,.226,.198,.344,.689)
    a.tube(white,0,y,z+.309,.228,.226,.048,.69)
    a.pack(ink,0,y+.16,z+.369,.246,.022,.094,.008)
    a.box(white,0,y+.177,z+.37,.173,.013,.022)
    a.tube(ink,0,y,z+.774,.133,.119,.072,.99)
    a.oval(ink,0,y+.097,z+.744,.123,.097,.014)
    a.oval(lemon,0,y+.117,z+.787,.02,.017,.026)
  }else{
    a.pack(index%2?0x72453a:0x1c374a,0,y-.164,z+.239,.305,.131,.389,.048)
    a.pack(0x9f9584,0,y-.229,z+.23,.228,.043,.118,.024)
  }
  if(rider){
    a.oval(white,0,y,z+.762,.146,.148,.115)
    a.oval(ink,0,y,z+.713,.149,.15,.025)
    a.pack(color,0,-.342,.514,.363,.682,.267,.089)
    a.pack(ink,0,-.351,.69,.35,.663,.094,.036)
    a.pack(ink,0,.181,.177,.381,.691,.11,.028)
    a.pack(color,0,.517,.583,.318,.143,.781,.063)
    a.oval(color,0,.511,1.03,.161,.111,.139)
    a.oval(0xffeda2,0,.594,1.04,.11,.045,.081)
    a.pack(0xbf3424,0,-.683,.54,.22,.048,.079,.025)
    a.tube(ink,0,.399,1.067,.028,.028,.694,1,0,pi/2)
    for(const s of [-1,1]){
      a.tube(ink,0,s*.56,.22,.225,.225,.097,1,0,pi/2)
      a.tube(steel,0,s*.56,.22,.136,.136,.105,1,0,pi/2)
      a.line(hf,.066,[s*.222,y,z+.441],[s*.252,.07,1.064],[s*.253,.379,1.078])
      a.oval(skin,s*.26,.389,1.074,.043,.068,.052)
      a.line(pants,.075,[s*.09,y,z],[s*.15,.189,.661],[s*.16,.182,.324])
      a.oval(warm,s*.16,.212,.272,.071,.147,.061)
    }
  }else{
    const joints=[]
    for(const s of [-1,1]){
      const leg=new Joint(a,s*.089,0,z)
      leg.tube(pants,0,0,-.39,.084,.055,.79)
      leg.oval(warm,0,.042,-.832,.073,.144,.086)
      const arm=new Joint(a,s*.226,0,z+.413)
      arm.tube(hf,0,0,-.22,.072,.054,.467)
      arm.oval(skin,0,.037,-.51,.047,.06,.104,.26)
      joints.push({s,arm,leg})
    }
    root.motion=t=>{
      for(const {s,arm,leg} of joints){
        leg.rotation.x=s*Math.sin(t)*.41
        arm.rotation.x=-leg.rotation.x+.08
      }
    }
  }
  a.finish()
  shadow(root,1.19,rider?2.53:.853)
  root.scale.setScalar(guard?1.057:1-(index%4)*.023)
  return root
}

export function guardModel(){return character(ink,1,'guard')}

const coats=[0x176885,0xdc743f,0x507c6e,0x984559,0xd8b14b,0x61689b,0x2b3751]
export class Traffic{
  constructor(walk){
    this.walk=walk
    this.root=new T.Group()
    this.root.name='校园模拟交通'
    this.actors=[]
    this.last=0
    this.clock=0
    walk.engine.scene.add(this.root)
  }
  prepare(){
    const code=this.walk.engine.code
    this.root.visible=true
    this.last=0
    if(this.code===code)return
    this.code=code
    this.actors=[]
    this.root.traverse(m=>{
      if(m.isMesh){
        m.geometry.dispose()
        if(m.material.map&&m.material!==contact)m.material.dispose()
      }
    })
    this.root.clear()
    for(const [i,route] of campusPaths(code).entries()){
      if(i===0||code==='mx')for(const train of [true,false]){
        this.actors.push({type:'bus',train,route,d:train?17+i*71:route.length*(.54+i*.041),speed:5.1-i*.15})
      }
      for(let j=0;j<3;j++)this.actors.push({type:'rider',route,d:route.length*(.176+j/3),speed:4.3+i*.37})
    }
    for(const [j,segment] of footPaths(code).entries()){
      const [x,y,u,v]=segment
      const length=Math.hypot(u-x,v-y)
      const n=Math.max(1,Math.ceil(length/77))
      for(let i=0;i<n;i++)this.actors.push({type:'pedestrian',segment,d:length*((i+.39)/n+(i%2)),length,speed:1.16+.11*(j%4)})
    }
    this.buses=this.actors.filter(a=>a.type==='bus')
  }
  tick(now){
    const w=this.walk
    if(!w.active||w.room){this.root.visible=false;this.last=0;return false}
    this.root.visible=true
    const moving=!document.hidden&&!document.querySelector('dialog[open]')&&(!w.engine.climate.motion.matches||w.trip.active)
    const dt=this.last&&moving?Math.min((now-this.last)*.001,1):0
    this.last=now
    this.clock+=dt
    let busy=false
    const [px,py]=w.pos
    for(const [i,a] of this.actors.entries()){
      const bus=a.type==='bus',ped=a.type==='pedestrian'
      const dx=px-a.x,dy=py-a.y,side=dx*Math.cos(a.a)-dy*Math.sin(a.a),front=dx*Math.sin(a.a)+dy*Math.cos(a.a)
      const gap=bus?7.5:ped?1.46:4.86
      const inLane=Math.abs(side)<(bus?1.64:.82)&&front>0
      const free=!(bus&&w.trip.bus===a)&&inLane?Math.min(a.speed*dt,Math.max(0,front-gap)):a.speed*dt
      let distance=w.trip.bus===a?w.trip.drive(dt):free
      if(!ped&&distance>0){
        for(const other of this.buses){
          if(other===a||a.route!==other.route)continue
          const length=a.route.length,between=((other.d-a.d)%length+length)%length
          const buffer=bus?8.9:4.7
          distance=Math.min(distance,Math.max(0,between-buffer))
        }
        if(w.trip.bus===a&&w.trip.aboard&&dt>0)w.trip.velocity=distance/dt
      }
      a.d+=distance
      if(a.route)Object.assign(a,a.route.orient(a.d))
      else{
        const [x,y,u,v]=a.segment
        const step=a.d/a.length%2,t=step>1?2-step:step
        a.x=x+(u-x)*t;a.y=y+(v-y)*t
        a.a=Math.atan2(u-x,v-y)+(step>1?Math.PI:0)
      }
      const near=Math.hypot(a.x-px,a.y-py)<(bus?185:ped?56:97)
      if(!near){if(a.model)a.model.visible=false;continue}
      if(!a.model){
        a.model=bus?shuttle(a.train):character(coats[i%coats.length],i,a.type)
        if(bus){
          shadow(a.model,3.8,7.1)
          for(const wheel of a.model.wheels){
            const m=new T.Mesh(new T.PlaneGeometry(.774,1.269),contact)
            m.position.set(wheel.position.x,wheel.position.y,.037)
            a.model.add(m)
          }
        }
        this.root.add(a.model)
      }
      const z=w.surface.heightAt(a.x,a.y)
      a.model.visible=Number.isFinite(z)
      const cam=w.engine.camera.position
      if(bus)for(const wheel of a.model.wheels)wheel.rotation.x-=distance/.329
      if(w.trip.bus===a&&w.trip.aboard)a.model.visible=true
      else if(Math.hypot(cam.x-a.x,cam.y-a.y)<(bus?2.74:ped?.64:1.12))a.model.visible=false
      if(!a.model.visible)continue
      a.model.position.set(a.x,a.y,z+.012)
      a.model.rotation.z=-a.a
      if(ped)a.model.motion(a.d*4.6)
      busy=true
    }
    return moving&&busy
  }
}
