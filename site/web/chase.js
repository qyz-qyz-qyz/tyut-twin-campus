import {guardModel} from './traffic.js'

const distance=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1])
// A shortcut is valid only if it stays on the baked navigation surface.
function clearLine(surface,a,b){
  const n=Math.ceil(distance(a,b)/.105)
  let h=a[2]
  for(let j=1;j<=n;j++){
    const t=j/n,x=a[0]+(b[0]-a[0])*t,y=a[1]+(b[1]-a[1])*t
    const z=surface.heightAt(x,y)
    if(!Number.isFinite(z)||Math.abs(z-h)>.39)return false
    h=z
  }
  return true
}

export class Chase{
  constructor(walk){
    this.w=walk
    this.model=guardModel()
    this.model.name='校园巡逻员'
    this.model.visible=false
    walk.engine.scene.add(this.model)
    this.active=false
    this.duration=25
  }
  start(){
    const w=this.w
    if(!w.active||!w.ride.active||w.room)return false
    const [x,y]=w.pos
    let start
    for(const radius of [24,17,12]){
      for(let i=0;i<24;i++){
        const angle=w.ride.axis+(i%2?1:-1)*Math.ceil(i/2)*Math.PI/12
        const point=w.surface.nearest(x-radius*Math.sin(angle),y-radius*Math.cos(angle),1.4)
        if(point&&clearLine(w.surface,point,w.pos)){start=point;break}
      }
      if(start)break
    }
    if(!start)return false
    this.active=true
    this.result=null
    this.remaining=this.duration
    this.ready=2
    this.pos=start
    this.trail=[w.pos.slice()]
    this.phase=0
    this.origin=w.travelled
    this.distance=distance(start,w.pos)
    this.model.visible=true
    this.draw()
    w.wake()
    return true
  }
  end(result=''){
    this.model.visible=false
    this.active=false
    this.result=result?{won:result==='escaped',time:this.duration-this.remaining,meters:this.w.travelled-this.origin}:null
    this.w.wake()
  }
  step(dt){
    if(!this.active||document.hidden||document.querySelector('dialog[open]'))return
    if(this.ready>0){this.ready=Math.max(0,this.ready-dt);return}
    const w=this.w,goal=w.pos,nav=w.surface,p=this.pos
    if(distance(goal,this.trail.at(-1))>.28)this.trail.push(goal.slice())
    this.remaining=Math.max(0,this.remaining-dt)
    // Sample the most recent visible part of the rider's actual path, retaining turns behind obstacles.
    if((this.nextScan??0)<=0){
      for(let j=this.trail.length-1;j>0;j--){
        if(clearLine(nav,p,this.trail[j])){this.trail.splice(0,j);break}
      }
      this.nextScan=.19
    }
    this.nextScan-=dt
    while(this.trail.length>1&&distance(p,this.trail[0])<.16)this.trail.shift()
    const target=this.trail[0],gap=distance(p,target)
    const speed=5.52+(this.duration-this.remaining)*.096
    const step=Math.min(gap,speed*dt)
    if(gap>.001){
      const t=step/gap,u=p[0]+(target[0]-p[0])*t,v=p[1]+(target[1]-p[1])*t
      const z=nav.heightAt(u,v)
      if(Number.isFinite(z)&&Math.abs(z-p[2])<.39){
        p[0]=u;p[1]=v;p[2]=z;this.phase+=step*3.1
      }
    }
    this.distance=distance(p,goal)
    if(this.distance<1.68&&clearLine(nav,p,goal))this.end('caught')
    else if(!this.remaining)this.end('escaped')
  }
  draw(){
    if(!this.active)return
    const [x,y,z]=this.pos,[u,v]=this.trail[0]
    this.model.position.set(x,y,z+.022)
    this.model.rotation.z=-Math.atan2(u-x,v-y)
    this.model.motion(this.phase)
  }
}
