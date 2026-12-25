import * as T from './vendor/three.module.js'
import {Joint} from './student.js'

const {clamp,damp}=T.MathUtils
const PI=Math.PI,ink=0x182431,rubber=0x232732,silver=0xb5c6cc,ivory=0xf3f0df
function wheel(parent,y,z){
  const axis=new Joint(parent,0,y,z)
  axis.part(new T.TorusGeometry(.168,.055,10,32),rubber,0,0,0,0,PI/2)
  axis.tube(ink,0,0,0,.138,.138,.073,1,0,PI/2)
  for(const side of [-1,1]){
    axis.part(new T.TorusGeometry(.131,.009,5,24),silver,side*.035,0,0,0,PI/2)
    for(let k=0;k<6;k++){
      const a=k*PI/3
      axis.box(silver,side*.044,.081*Math.sin(a),.081*Math.cos(a),.012,.022,.095,-a)
    }
    axis.tube(0x677581,.051*side,0,0,.06,.06,.021,1,0,PI/2)
  }
  return axis
}

// Keep the travel axis independent from a temporary look to the side or rear.
export class Ride{
  constructor(walk){
    this.walk=walk
    this.scooter=new Scooter()
    walk.engine.scene.add(this.scooter)
    this.active=false
    this.reset()
  }
  reset(){
    this.speed=0;this.steer=0;this.offset=0;this.rear=false;this.braking=false
  }
  valid(x,y,yaw){
    const s=Math.sin(yaw),c=Math.cos(yaw),nav=this.walk.surface
    const mid=nav.heightAt(x,y)
    if(!Number.isFinite(mid))return false
    for(const d of [-.67,-.33,.33,.67]){
      const h=nav.heightAt(x+s*d,y+c*d)
      if(!Number.isFinite(h)||Math.abs(h-mid)>.24)return false
    }
    return true
  }
  toggle(on){
    const w=this.walk
    if(this.active===on)return true
    if(on&&(w.room||w.air>0||!this.valid(w.pos[0],w.pos[1],w.yaw)))return false
    w.stopMotion()
    this.active=on
    if(!on)w.chase.end()
    this.axis=w.yaw
    this.scooter.visible=on
    this.scooter.brake.visible=false
    w.run=false
    if(on){
      w.avatar.seated(0,0)
      w.pitch=w.first?-.04:-.19
      w.avatar.shade.scale.set(.87,2.14,1)
      w.avatar.rotation.z=-this.axis
    }else{
      w.avatar.update(0,1,0)
      w.avatar.shade.scale.set(1,1,1)
      w.pitch=w.first?.035:-.164
    }
    w.wake()
    return true
  }
  step(dt,f,r,boost,brake){
    const w=this.walk,p=w.pos,[x0,y0]=p
    this.braking=!!brake||f*this.speed<-.01
    const limit=boost?10.5:6.4
    const target=brake?0:clamp(f,-1,1)*(f<0?2.6:limit)
    const rate=this.braking?9.4:f===0?2.3:boost?5.85:3.9
    this.speed+=clamp(target-this.speed,-dt*rate,dt*rate)
    this.steer=damp(this.steer,clamp(r,-1,1),9,dt)
    const turn=this.steer*clamp(.91+Math.abs(this.speed)*.31,0,2.12)*dt*(this.speed<-.05?-1:1)
    if(this.valid(x0,y0,this.axis+turn))this.axis+=turn
    if(!w.engine.drag.size)this.offset=damp(this.offset,0,this.speed?3.7:1.85,dt)
    w.yaw=this.axis+this.offset
    const d=this.speed*dt
    if(Math.abs(d)>.00001)w.move(Math.sin(this.axis)*d,Math.cos(this.axis)*d)
    const actual=Math.hypot(p[0]-x0,p[1]-y0)
    if(actual<Math.abs(d)*.53)this.speed*=.23
    w.velocity=actual/dt
    w.travelled+=actual
    w.groundZ=damp(w.groundZ,p[2],25,dt)
    const lean=this.speed*this.steer*.013
    this.scooter.animate(actual*Math.sign(this.speed),this.steer,lean,this.braking)
    w.avatar.rotation.z=-this.axis
    w.avatar.seated(this.steer,lean)
    w.rotating=Math.abs(this.offset)>.003||Math.abs(this.steer)>.006
  }
}
function mudguard(group,y,z,paint,start,end){
  const a=[]
  for(let i=0;i<=10;i++){
    const t=start+i*(end-start)/10
    a.push([0,y+.237*Math.sin(t),z+.237*Math.cos(t)])
  }
  for(const side of [-1,0,1])group.line(paint,.032,...a.map(([,b,c])=>[side*.045,b,c]))
}

export class Scooter extends T.Group{
  constructor(){
    super()
    this.name='校园电动车'
    const paint=0x18a899
    const steel=0x485463
    const body=this.body=new Joint(this)
    this.rear=wheel(body,-.56,.225)
    mudguard(body,-.56,.225,ink,-1.31,.73)
    body.pack(ink,0,-.34,.433,.36,.58,.34,.1)
    body.oval(paint,0,-.392,.55,.207,.375,.153)
    body.oval(ivory,0,-.385,.614,.216,.369,.102)
    body.pack(ink,0,-.383,.692,.378,.62,.088,.038)
    body.oval(0x343443,0,-.375,.711,.189,.355,.048)
    body.pack(ink,0,.105,.152,.387,.692,.097,.031)
    body.pack(paint,0,.09,.15,.395,.68,.073,.017)
    body.pack(ink,0,.134,.199,.368,.61,.028,.012)
    for(let i=-3;i<=3;i++)body.box(steel,.044*i,.16,.214,.012,.5,.006)
    for(const s of [-1,1]){
      body.line(steel,.027,[s*.08,-.56,.222],[s*.08,-.27,.24],[s*.08,-.09,.193])
      body.line(silver,.02,[s*.125,-.575,.229],[s*.134,-.42,.512])
      body.line(ink,.023,[s*.139,-.51,.318],[s*.139,-.437,.475])
      body.box(0xf6ad2b,s*.153,-.666,.566,.055,.078,.048)
      body.line(silver,.013,[s*.177,-.477,.624],[s*.181,-.615,.742],[s*.133,-.796,.751],[0,-.801,.75])
    }
    body.pack(ink,0,-.757,.42,.178,.016,.127,.02)
    body.pack(0x128377,0,-.767,.422,.165,.009,.111,.012)
    body.box(ivory,0,-.775,.445,.097,.004,.012)
    for(let k=-2;k<=2;k++)body.box(ivory,k*.027,-.775,.402,.014,.004,.028)
    body.pack(0x921a21,0,-.738,.572,.228,.064,.088,.038)
    body.line(paint,.077,[0,.319,.213],[0,.491,.278],[0,.495,.625],[0,.453,.843])
    body.oval(paint,0,.492,.564,.204,.096,.363,.09)
    body.oval(ivory,0,.531,.637,.188,.071,.293,.11)
    const fork=this.fork=new Joint(body,0,.483,.669)
    this.front=wheel(fork,.095,-.444)
    mudguard(fork,.095,-.444,paint,-1.45,1.09)
    for(const s of [-1,1]){
      fork.line(silver,.024,[s*.085,.095,-.444],[s*.084,.018,-.128],[s*.059,-.012,.036])
      fork.line(steel,.033,[s*.085,.095,-.444],[s*.084,.041,-.243])
      fork.line(silver,.014,[s*.166,-.03,.412],[s*.234,.011,.572],[s*.306,.039,.612])
      fork.oval(ink,s*.305,.038,.623,.082,.028,.055,.06,0,s*.21)
      fork.oval(0x98bdcc,s*.305,.025,.623,.074,.021,.047,.06,0,s*.21)
      fork.line(ink,.022,[0,-.015,.414],[s*.188,-.041,.435],[s*.309,-.069,.429])
      fork.tube(steel,s*.263,-.057,.43,.025,.025,.144,1,0,PI/2,-s*.12)
      fork.line(silver,.006,[s*.155,-.028,.429],[s*.195,.016,.429],[s*.285,-.001,.409])
      fork.oval(0xf5a52d,s*.161,.017,.413,.048,.049,.036)
    }
    fork.tube(steel,0,-.01,.241,.04,.053,.375)
    fork.oval(paint,0,0,.409,.153,.123,.104)
    fork.tube(ivory,0,.089,.415,.081,.081,.069,1,PI/2)
    fork.tube(0xfff5c3,0,.125,.415,.069,.069,.008,1,PI/2)
    fork.pack(ink,0,-.099,.444,.148,.063,.08,.023)
    fork.pack(0x8fe9e6,0,-.135,.445,.114,.013,.047,.012)
    body.finish()
    this.brake=new T.Mesh(new T.BoxGeometry(.168,.012,.04),new T.MeshBasicMaterial({color:0xff3724}))
    this.brake.position.set(0,-.776,.576)
    body.add(this.brake)
    this.visible=false
  }
  animate(distance,steering,lean,braking){
    this.rear.rotation.x-=distance/.223
    this.front.rotation.x=this.rear.rotation.x
    this.fork.rotation.z=-steering*.49
    this.body.rotation.y=lean
    this.brake.visible=braking
  }
}
