import * as T from './vendor/three.module.js'
import {Student} from './student.js'
import {Ride} from './ride.js'
import {Traffic} from './traffic.js'
import {Chase} from './chase.js'
import {ShuttleTrip} from './shuttle_trip.js'

const {clamp,damp}=T.MathUtils
const spawn={
  mx:{
    library:[0,-105,0],lake:[18,92,-.31],arch:[0,91,0],hall:[0,225,Math.PI],
    stonebridge:[95.55,130.33,.24435],
    eastpav:[83,114,-.53],westpav:[-105.68,128.64,-.41],
    gallery:[-66,178.65,1.57],promenade:[23.8,173.06,-1.57],
    bridge:[3,-541,0],gate:[0,-601,0],circle:[33,-402,-.84],axis:[0,-260,0],
    east:[405,6.9,-Math.PI/2],west:[-512,-77.5,Math.PI/2],
    xingsi:[-89,16,-1.13],xingyi:[-168,-79,Math.PI],xingdorm:[-297,-79,-2.8],jingya:[-296,62,-.15],
    easttrack:[390,219,-1.5],westtrack:[231,208,-1.35],arena:[-350,-209,-1.57],
    garden:[41,251,.64],pool:[-438,-306,Math.PI],
    activity:[-331,148,2],eastdorm:[294,-135,1.53],westdorm:[-352,96,-1.1]
  },
  yx:{forum:[0,-44,0],qingze:[0,29,0],machine:[-58,4,-1.57],electric:[51,0,1.47],
    office:[2,-180,0],ygate:[2,-228,0],oldlib:[0,74,0],statue:[0,86,0],
    gym:[-222,187,0],yfield:[-98,229,-.76],square:[-197,-35,-1.57],boxue:[140,144,0],canteen:[10,266,0]}
}
const commands=new Set(['KeyW','KeyA','KeyS','KeyD','ArrowUp','ArrowLeft','ArrowDown','ArrowRight','ShiftLeft','ShiftRight','KeyQ','KeyE','Space','KeyR'])
export class Surface{
  constructor(raw){
    const bytes=new Uint8Array(raw)
    const n=bytes.indexOf(10)
    if(n<0||n>1024)throw Error('通行数据头不完整')
    Object.assign(this,JSON.parse(new TextDecoder().decode(bytes.subarray(0,n))))
    const count=this.width*this.height
    this.ground=bytes.subarray(n+1,n+1+count)
    this.tall=bytes.subarray(n+1+count)
    if(this.tall.length!==Math.ceil(count/8))throw Error('通行数据大小异常')
  }
  index(x,y){
    const u=Math.round((x-this.left)/this.cell),v=Math.round((this.top-y)/this.cell)
    return u<0||v<0||u>=this.width||v>=this.height?-1:u+v*this.width
  }
  heightAt(x,y){
    const b=this.ground[this.index(x,y)]
    return b===255||!b?NaN:(b-11)*.02
  }
  cameraBlocked(x,y){
    const i=this.index(x,y)
    return i<0||!!(this.tall[i>>3]&(1<<(i&7)))
  }
  nearest(x,y,max=65){
    const free=(u,v)=>{
      const z=this.heightAt(u,v)
      if(!Number.isFinite(z)||this.cameraBlocked(u,v))return null
      for(let k=0;k<8;k++){
        const h=this.heightAt(u+.47*Math.cos(k*.7854),v+.47*Math.sin(k*.7854))
        if(!Number.isFinite(h)||Math.abs(h-z)>.35)return null
      }
      return [u,v,z]
    }
    let p=free(x,y)
    for(let r=.4;!p&&r<max;r+=.4){
      const n=Math.ceil(2*Math.PI*r/.45)
      for(let i=0;i<n&&!p;i++){
        const a=i*2*Math.PI/n
        p=free(x+r*Math.sin(a),y-r*Math.cos(a))
      }
    }
    return p
  }
}
export async function loadSurface(code){
  const r=await fetch('../generated/'+code+'-nav.bin.gz')
  if(!r.ok)throw Error('未找到通行数据')
  let raw=await r.arrayBuffer()
  if(new Uint8Array(raw)[0]===31)raw=await new Response(new Blob([raw]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()
  const surface=new Surface(raw)
  if(surface.code!==code)throw Error('通行数据与校区不匹配')
  return surface
}

export class Walk{
  constructor(engine){
    this.engine=engine
    this.avatar=new Student()
    this.ride=new Ride(this)
    this.traffic=new Traffic(this)
    this.chase=new Chase(this)
    this.trip=new ShuttleTrip(this)
    this.airBudget=.145
    this.air=0
    this.vz=0
    this.avatar.visible=false
    this.keys=new Set()
    this.active=false
    this.first=false
    this.run=false
    this.stick=[0,0]
    this.distance=4.55
    this.frameTime=0
    engine.scene.add(this.avatar)
    const hold=e=>{
      if(!this.active||!commands.has(e.code))return
      if(e.type==='keyup'){
        if(this.keys.has(e.code)){
          this.simulate(performance.now())
          this.keys.delete(e.code)
          this.wake()
        }
        return
      }
      if(e.defaultPrevented||e.ctrlKey||e.metaKey||e.altKey||/INPUT|TEXTAREA|SELECT/.test(e.target.tagName)||document.querySelector('dialog[open]'))return
      if(e.code==='Space'&&!this.ride.active){
        e.preventDefault()
        if(!e.repeat)this.jump()
        return
      }
      e.preventDefault()
      if(!this.keys.has(e.code)){this.simulate(performance.now());this.keys.add(e.code);this.wake()}
    }
    addEventListener('keydown',hold)
    addEventListener('keyup',hold)
    addEventListener('blur',()=>this.stopMotion())
    document.addEventListener('visibilitychange',()=>this.stopMotion())
  }
  wake(){
    if(!this.active)return
    this.engine.queue()
  }
  setStick(x,y){
    if(!this.active)return
    this.simulate(performance.now())
    this.stick=[x,y];this.wake()
  }
  stopMotion(){
    this.keys.clear()
    this.stick=[0,0]
    this.velocity=0
    this.air=this.vz=0
    this.ride.reset()
    this.rotating=false
    this.frameTime=0;this.lastStep=0
    this.wake()
  }
  jump(){
    if(!this.active||this.air>0||this.vz||this.ride.active||this.room?.seated||this.trip.active)return
    this.simulate(performance.now())
    this.vz=3.58
    this.wake()
  }
  place(k='',point=null,shot=''){
    const e=this.engine
    let start=spawn[e.code][k]
    if(e.code==='mx'&&(k==='clock'||k==='mxgate'||shot==='门楼北面')){
      const north=shot==='门楼北面',tower=k==='clock'
      const [x,y]=e.site.places[tower?'clock':'mxgate']
      start=tower?[x,y-48,0]:[x,y+(north?16:-16),north?Math.PI:0]
    }
    if(shot==='图书馆北立面')start=[14,94,-2.83]
    if(shot==='湖心对岸')start=[6,119,-.08]
    if(shot==='图书馆环路')start=[0,85.2,1.55]
    if(!start&&k&&e.site.places[k]){
      const [x,y]=e.site.places[k]
      start=[x,y-27,0]
    }
    if(point)start=[...point,this.yaw||0]
    if(!start)start=e.code==='mx'?spawn.mx.library:spawn.yx.forum
    const p=e.surface.nearest(start[0],start[1],point?32:65)
    if(!p)return false
    this.room?.leave()
    this.trip.leave()
    this.ride.toggle(false)
    this.stopMotion()
    this.pos=p
    this.groundZ=p[2]
    this.yaw=start[2];this.pitch=this.first?.035:-.164
    this.avatar.rotation.z=-this.yaw
    this.radius=this.distance
    this.travelled=0
    this.shadowX=NaN
    this.engine.queue(true)
    return true
  }
  enter(surface,k,point,shot){
    const e=this.engine
    if(this.active)return this.place(k,point,shot)
    this.surface=surface
    this.saved={camera:e.camera,orbit:{...e.orbit},top:e.projectionTop}
    if(!this.place(k,point,shot)){this.saved=null;return false}
    this.active=true
    this.traffic.prepare()
    e.anim=null
    e.camera=e.perspective
    e.camera.aspect=e.canvas.clientWidth/e.canvas.clientHeight
    e.projectionTop=false
    e.orbit={...e.orbit}
    e.resize()
    return true
  }
  exit(){
    if(!this.active)return
    this.room?.leave()
    this.trip.leave()
    this.ride.toggle(false)
    this.stopMotion()
    this.active=false
    this.avatar.visible=false
    this.traffic.root.visible=false
    const e=this.engine
    e.orbit=this.saved.orbit;e.camera=this.saved.camera;e.projectionTop=this.saved.top
    this.saved=null
    e.resize()
  }
  pov(first){
    if(this.room?.seated)return
    this.first=first
    if(this.trip.aboard)this.trip.offset=first?0:.67
    this.pitch=this.trip.aboard?(first?-.044:-.282):first?.035:-.164
    this.wake()
  }
  look(dx,dy){
    if(this.trip.aboard)this.trip.offset+=dx*.0048
    else if(this.ride.active){
      this.ride.offset=clamp(this.ride.offset+dx*.0048,-Math.PI,Math.PI)
      this.yaw=this.ride.axis+this.ride.offset
    }else this.yaw+=dx*.0048
    this.pitch=clamp(this.pitch-dy*.0041,this.first?-1.29:-.95,this.first?1.34:.47)
    this.wake()
  }
  move(dx,dy){
    const p=this.pos
    const attempt=(x,y)=>{
      const h=this.surface.heightAt(p[0]+x,p[1]+y)
      if(!Number.isFinite(h)||Math.abs(h-p[2])>.39)return false
      if(this.ride.active&&!this.ride.valid(p[0]+x,p[1]+y,this.ride.axis))return false
      p[0]+=x;p[1]+=y;p[2]=h
      this.room?.track(p)
      return true
    }
    const n=Math.max(1,Math.ceil(Math.hypot(dx,dy)/.072))
    for(let j=0;j<n;j++){
      if(!attempt(dx/n,dy/n)){
        if(Math.abs(dx)>.00001)attempt(dx/n,0)
        if(Math.abs(dy)>.00001)attempt(0,dy/n)
      }
    }
  }
  simulate(now){
    if(document.hidden||document.querySelector('dialog[open]')){this.lastStep=0;return}
    let elapsed=this.lastStep?clamp((now-this.lastStep)*.001,0,2):0
    this.lastStep=now
    while(elapsed>0){
      const dt=Math.min(elapsed,1/60)
      this.advance(dt)
      if(this.chase.active)this.chase.step(dt)
      elapsed-=dt
    }
  }
  advance(dt){
    const key=(...c)=>Number(c.some(x=>this.keys.has(x)))
    if(this.trip.aboard){
      this.trip.offset+=dt*1.47*(key('KeyD','ArrowRight')-key('KeyA','ArrowLeft'))
      return
    }
    const f=key('KeyW','ArrowUp')-key('KeyS','ArrowDown')-this.stick[1]
    const r=key('KeyD','ArrowRight')-key('KeyA','ArrowLeft')+this.stick[0]
    if(this.ride.active)return this.ride.step(dt,f,r,this.run||key('ShiftLeft','ShiftRight'),key('Space'))
    this.yaw+=dt*1.79*(key('KeyE')-key('KeyQ'))
    if(this.room?.seated)return
    const airStep=Math.min(dt,this.airBudget)
    this.airBudget-=airStep
    this.vz-=9.81*airStep
    this.air=Math.max(0,this.air+this.vz*airStep)
    if(!this.air)this.vz=0
    const magnitude=Math.hypot(f,r)
    const s=Math.sin(this.yaw),b=Math.cos(this.yaw)
    const v=(this.run||key('ShiftLeft','ShiftRight')?4.72:1.83)*Math.min(magnitude,1)
    this.velocity=damp(this.velocity,v,17,dt)
    if(magnitude>.03)this.bearing=Math.atan2(f*s+r*b,f*b-r*s)
    const [x0,y0]=this.pos
    if(this.velocity>.015)this.move(Math.sin(this.bearing)*this.velocity*dt,Math.cos(this.bearing)*this.velocity*dt)
    const [x,y,z]=this.pos
    const travel=Math.hypot(x-x0,y-y0)
    this.travelled+=travel
    this.groundZ=damp(this.groundZ,z,24,dt)
    const a=this.avatar
    const angle=(magnitude>.03?-this.bearing:-this.yaw)-a.rotation.z
    a.rotation.z+=Math.atan2(Math.sin(angle),Math.cos(angle))*(1-Math.exp(-dt*16))
    a.update(travel,dt,travel/dt)
    if(this.air>0){
      const lift=this.air*1.38
      for(const part of a.legs){
        part.knee.rotation.x-=.76*lift
        part.thigh.rotation.x+=.6*lift
        part.shoulder.rotation.y=-part.s*(.1+lift*.9)
      }
    }else for(const part of a.legs)part.shoulder.rotation.y=-part.s*.1
    this.rotating=Math.abs(Math.sin(angle))>.003
  }
  tick(now){
    const e=this.engine,c=e.camera,o=e.orbit
    const dt=this.frameTime?clamp((now-this.frameTime)/1000,.001,.135):1/60
    this.frameTime=now
    this.airBudget=.145
    this.simulate(now)
    this.chase.draw()
    const traffic=this.traffic.tick(now)
    this.trip.update()
    const [x,y,z]=this.pos
    const a=this.avatar
    const bike=this.ride
    const bearing=this.yaw+(bike.rear||this.keys.has('KeyR')?Math.PI:0)
    const s=Math.sin(bearing),b=Math.cos(bearing)
    const floorZ=this.groundZ
    a.position.set(x,y,floorZ+.023+this.air)
    a.shade.position.z=.031-this.air
    if(bike.active){
      bike.scooter.position.set(x,y,floorZ+.009)
      bike.scooter.rotation.z=-bike.axis
      bike.scooter.visible=!this.first||Math.abs(bike.offset)<1.35
    }
    a.visible=!this.first&&!this.trip.aboard
    const head=floorZ+this.air+(this.trip.aboard?1.62:this.room?.seated?1.183:this.first?(bike.active?1.543:1.633):1.284)
    const cp=Math.cos(this.pitch),sp=Math.sin(this.pitch)
    if(this.first){
      let px=x,py=y
      if(this.trip.aboard){
        const a=this.trip.bus.a
        px+=Math.cos(a)*.386-Math.sin(a)*.247
        py-=Math.sin(a)*.386+Math.cos(a)*.247
      }
      c.position.set(px,py,head)
      c.lookAt(px+s*cp,py+b*cp,head+sp)
    }else{
      const fit=this.trip.aboard?clamp(.71/c.aspect,1,1.84):1
      const distance=this.distance*(bike.active?1.28:fit)
      let max=distance
      for(let j=.16;j<distance+.2;j+=.115){
        if(this.surface.cameraBlocked(x-j*s*cp,y-j*b*cp)){
          max=clamp(j-.28,.32,distance)
          break
        }
      }
      this.radius=Math.min(max,damp(this.radius,max,7,dt))
      const d=this.radius
      const px=x-s*d*cp,py=y-b*d*cp
      const floor=this.surface.heightAt(px,py)
      // When a wall crowds the chase camera, lift it above the roof instead of into the cabin.
      const lift=this.trip.aboard&&d<distance*.75?Math.sqrt((distance*.75)**2-(d*cp)**2):-distance
      c.position.set(px,py,Math.max(head-sp*d,head+lift,(Number.isFinite(floor)?floor:this.groundZ)+.37))
      c.lookAt(x,y,head)
      a.visible=d>.77&&!this.trip.aboard
    }
    o.a=-Math.PI/2-bearing;o.x=x;o.y=y;o.z=head;o.d=4.6;o.f=18;o.e=-this.pitch
    c.up.set(0,0,1)
    if(this.room)c.position.z=Math.min(c.position.z,this.room.q.height-.161+this.room.floor*3.93+this.air*.21)
    c.fov=(this.first?68:c.aspect<.8?57:49)+(bike.active?Math.abs(bike.speed)*.79:0)
    c.near=.067;c.far=this.room?82:1650
    if(!Number.isFinite(this.shadowX)||Math.hypot(x-this.shadowX,y-this.shadowY)>23){
      this.shadowX=x;this.shadowY=y;e.shadow=true
    }
    const changing=!!(this.keys.size||this.air||this.vz||Math.hypot(...this.stick)>.03||this.velocity>.015||a.strength>.002||Math.abs(z-this.groundZ)>.004||this.rotating)
    if(!changing&&!this.chase.active){this.frameTime=0;this.lastStep=0}
    if(document.querySelector('dialog[open]'))return false
    return traffic||changing||this.chase.active||this.trip.aboard
  }
}
