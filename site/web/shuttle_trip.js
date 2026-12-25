// Simulation only. Routes and headways are not a transit timetable.
export class ShuttleTrip{
  constructor(w){
    this.w=w
    this.bus=null
  }
  get active(){return !!this.bus}
  closest(){
    const w=this.w,[x,y]=w.pos
    let best
    for(const a of w.traffic.actors){
      if(a.type!=='bus'||!a.train)continue
      for(let d=0;d<a.route.length;d+=.84){
        const {x:u,y:v}=a.route.at(d),gap=Math.hypot(x-u,y-v)
        if(!best||gap<best.gap)best={a,d,gap}
      }
    }
    return best
  }
  curb(bus,d){
    const {x,y,a}=bus.route.orient(d),nav=this.w.engine.surface
    for(const side of [1,-1])for(const offset of [4.7,3.5,2.7,2.1]){
      const p=nav.nearest(x+Math.cos(a)*side*offset,y-Math.sin(a)*side*offset,1.2)
      if(p&&Math.hypot(p[0]-x,p[1]-y)>1.74)return p
    }
    return null
  }
  hail(station=false,variant=true){
    const w=this.w
    if(w.room||w.ride.active||this.active)return
    const {a,d,gap}=station?{a:this.w.traffic.actors.find(it=>it.type==='bus'&&it.train),d:0,gap:0}:this.closest()
    if(!station&&gap>14)return 'far'
    const line=w.traffic.actors.filter(v=>v.type==='bus'&&v.route===a.route)
    let bus=line.find(v=>v.train===variant)
    let stop=d
    if(station)stop= w.engine.code==='mx'?41:34
    let approach=station?0:16
    if(!station){
      const remaining=v=>((stop-v.d)%v.route.length+v.route.length)%v.route.length
      const arriving=line.filter(v=>remaining(v)<=36).sort((a,b)=>remaining(a)-remaining(b))[0]
      if(arriving){
        bus=arriving
        approach=remaining(bus)
      }
    }
    const waiting=this.curb(bus,stop)
    if(!waiting)return 'blocked'
    // Direct links stage a vehicle for inspection. Leave the kerb clear of its line mate.
    for(const other of line){
      if(other===bus)continue
      const length=other.route.length
      const delta=((other.d-stop+length/2)%length+length)%length-length/2
      if(Math.abs(delta)<(station?54:9)){
        other.d=stop+length*.5
        Object.assign(other,other.route.orient(other.d))
      }
    }
    w.stopMotion()
    this.bus=bus
    this.stopped=false
    this.aboard=false
    this.velocity=0
    this.left=approach
    this.waiting=waiting
    bus.d=stop-this.left
    Object.assign(bus,bus.route.orient(bus.d))
    this.speed=4.18
    if(station||gap>8||gap<2.6){
      w.pos=waiting.slice();w.groundZ=w.pos[2]
    }
    if(station){
      const {x,y,a:angle}=bus
      const zoom=Math.max(1,Math.min(1.65,.64/w.engine.camera.aspect))
      const side=w.engine.surface.nearest(x+(Math.sin(angle)*5.19+Math.cos(angle)*4.45)*zoom,y+(Math.cos(angle)*5.19-Math.sin(angle)*4.45)*zoom,1.23)
      if(side){w.pos=side;w.groundZ=side[2]}
      this.stopped=true
    }
    this.lastPOV=w.first
    w.first=!!station
    w.pitch=station?-.079:-.137
    w.yaw=Math.atan2(bus.x-w.pos[0],bus.y-w.pos[1])
    w.avatar.rotation.z=-w.yaw
    w.engine.queue(true)
    return 'ok'
  }
  drive(dt){
    if(this.aboard){
      this.velocity=Math.min(this.bus.speed,this.velocity+dt*2.1)
      return this.velocity*dt
    }
    if(this.stopped)return 0
    const d=Math.min(this.left,dt*Math.min(this.speed,Math.max(.7,Math.sqrt(6*this.left))))
    this.left-=d
    if(this.left<=.001)this.stopped=true
    return d
  }
  board(){
    if(!this.stopped||this.aboard)return
    const w=this.w
    if(Math.hypot(this.bus.x-w.pos[0],this.bus.y-w.pos[1])>14)return
    this.aboard=true
    this.offset=.67
    this.dist=w.distance
    w.first=false;w.pitch=-.282
    w.distance=8.46;w.radius=w.distance
    w.stopMotion()
    this.update()
  }
  update(){
    const w=this.w,a=this.bus
    if(!a)return
    if(this.aboard){
      w.pos=[a.x,a.y,w.surface.heightAt(a.x,a.y)]
      w.groundZ=w.pos[2]
      w.yaw=a.a+this.offset
      w.velocity=this.velocity
    }else if(!this.stopped){
      w.yaw=Math.atan2(a.x-w.pos[0],a.y-w.pos[1])
    }else if(Math.hypot(a.x-w.pos[0],a.y-w.pos[1])>14)this.leave()
  }
  leave(){
    if(!this.bus)return
    const w=this.w
    if(this.aboard){
      const p=this.curb(this.bus,this.bus.d)||this.waiting
      w.pos=p;w.groundZ=p[2]
      w.distance=this.dist;w.radius=w.distance
      w.yaw=this.bus.a
      w.avatar.rotation.z=-w.yaw
    }
    w.stopMotion()
    w.first=this.lastPOV;w.pitch=w.first?.035:-.164
    this.bus=null;this.aboard=false;this.stopped=false
    w.engine.queue(true)
  }
}
