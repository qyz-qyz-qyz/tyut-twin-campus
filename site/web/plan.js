import {names} from './catalog.js'
const colors={grass:'#c8dab7',paving:'#e2d8c8',walk:'#f5f2e9',road:'#5c6d7a',water:'#76b6bd',house:'#c0a081',field:'#88b776',court:'#72a4a4'}
const padding=7
const overlap=(b,r)=>b[0]<r[2]+5&&r[0]<b[2]+5&&r[1]<b[3]+4&&b[1]<r[3]+4
const polylines=new WeakMap()
function shuttleLine(ctx,route,ox,oy,scale,width){
  if(!route)return
  let path=polylines.get(route)
  if(!path){
    path=new Path2D()
    for(let i=0;i<route.length;i+=1.4){
      const {x,y}=route.at(i)
      path[i?'lineTo':'moveTo'](x,y)
    }
    path.closePath()
    polylines.set(route,path)
  }
  ctx.save()
  ctx.translate(ox,oy)
  ctx.scale(scale,-scale)
  ctx.lineJoin='round'
  ctx.lineWidth=width*1.76/scale;ctx.strokeStyle='#f4f6ffce';ctx.stroke(path)
  ctx.lineWidth=width/scale;ctx.strokeStyle='#313eaa';ctx.stroke(path)
  ctx.restore()
}
export function plan(canvas,meta,order,active,orbit,large,walking=false,pan=null,route=null){
  const w=canvas.clientWidth,h=canvas.clientHeight
  if(!w||!h)return
  const scale=Math.min(devicePixelRatio||1,2)
  canvas.width=Math.round(w*scale);canvas.height=Math.round(h*scale)
  const ctx=canvas.getContext('2d')
  ctx.scale(scale,scale)
  const [west,south,east,north]=meta.bounds
  const s=Math.min((w-2*padding)/(east-west),(h-2*padding)/(north-south))*(pan?.zoom||1)
  const ox=(w-(east+west)*s)/2+(pan?.x||0),oy=(h+(north+south)*s)/2+(pan?.y||0)
  const xy=([x,y])=>[ox+x*s,oy-y*s]
  ctx.lineJoin='round';ctx.lineCap='round'
  const layers={grass:1,water:2,paving:3,walk:4,court:5,field:5,road:6,house:7}
  for(const [kind,...paths] of [...meta.polys].sort((a,b)=>(layers[a[0]]||0)-(layers[b[0]]||0))){
    if(!colors[kind])continue
    ctx.beginPath()
    for(const path of paths){
      path.forEach(([x,y],i)=>ctx[i?'lineTo':'moveTo'](ox+s*x,oy-s*y))
      ctx.closePath()
    }
    ctx.fillStyle=colors[kind];ctx.fill('evenodd')
    if(kind==='road'){ctx.lineWidth=large?.7:.45;ctx.strokeStyle='#fff7e7';ctx.stroke()}
    if(kind==='house'&&large){ctx.lineWidth=.68;ctx.strokeStyle='#a58368';ctx.stroke()}
  }
  if(large&&s>.87){
    ctx.save()
    for(const road of meta.streets||[]){
      if(road.width<7||road.width===24.4)continue
      const half=road.width*s*.5
      ctx.beginPath()
      road.line.forEach(([x,y],i)=>ctx[i?'lineTo':'moveTo'](ox+s*x,oy-s*y))
      ctx.lineWidth=Math.max(.7,.125*s)
      ctx.strokeStyle='#fce3a7'
      ctx.setLineDash(road.width>=11?[]:[half*.74,half*.95])
      ctx.stroke()
    }
    ctx.restore()
  }
  if(large)shuttleLine(ctx,route,ox,oy,s,2.35)
  const points=[],used=[]
  if(large&&walking&&orbit){
    const [px,py]=xy([orbit.x,orbit.y])
    used.push([px-14,py-14,px+14,py+14])
  }
  if(large)used.push([w-40,0,w,46],[w-67,h-141,w,h])
  const size=large?4:1.68
  if(orbit&&!large&&!walking){
    const [x,y]=xy([orbit.x,orbit.y])
    ctx.beginPath();ctx.moveTo(x,y)
    ctx.arc(x,y,Math.max(6,Math.min(33,orbit.f*s*.75)),Math.PI-orbit.a-.52,Math.PI-orbit.a+.52)
    ctx.closePath();ctx.fillStyle='#10579766';ctx.fill()
    ctx.beginPath();ctx.arc(x,y,3.5,0,7);ctx.fillStyle='#1d66be';ctx.fill()
    ctx.lineWidth=1.3;ctx.strokeStyle='white';ctx.stroke()
  }
  ctx.font='600 12px "Microsoft YaHei UI",sans-serif';ctx.textBaseline='middle'
  for(const k of [...new Set([active,...order])]){
    if(!meta.places[k])continue
    const [x,y]=xy(meta.places[k])
    if(x<0||y<0||x>w||y>h)continue
    const label=names[k]||k
    const color=k===active?'#c9472e':'#0d579e'
    ctx.beginPath();ctx.arc(x,y,size,0,7);ctx.fillStyle=color;ctx.fill()
    ctx.lineWidth=large?1.5:.7;ctx.strokeStyle='#fff';ctx.stroke()
    const pt={k,x,y}
    points.push(pt)
    if(!large)continue
    const width=ctx.measureText(label).width
    for(const [tx,ty] of [[x+8,y],[x-width-8,y],[x-width/2,y-15],[x-width/2,y+15]]){
      const rect=[tx-2,ty-8,tx+width+2,ty+8]
      if(rect[0]<2||rect[1]<2||rect[2]>w-2||rect[3]>h-2||used.some(u=>overlap(rect,u)))continue
      ctx.strokeStyle='#ffffffe6';ctx.lineWidth=3.8;ctx.strokeText(label,tx,ty)
      ctx.fillStyle=k===active?color:'#183349';ctx.fillText(label,tx,ty)
      pt.rect=rect;used.push(rect);break
    }
  }
  if(orbit&&walking){
    const [px,py]=xy([orbit.x,orbit.y])
    ctx.save();ctx.translate(px,py);ctx.rotate(-orbit.a-Math.PI/2)
    const r=large?10:6.5
    ctx.beginPath();ctx.moveTo(0,-r*1.25);ctx.lineTo(.76*r,r);ctx.lineTo(0,r*.65);ctx.lineTo(-.76*r,r);ctx.closePath()
    ctx.fillStyle='#e7492e';ctx.lineWidth=2.6;ctx.strokeStyle='white';ctx.stroke();ctx.fill();ctx.restore()
  }
  if(large){
    ctx.fillStyle='#28566f'
    ctx.fillText('N',w-25,16)
    ctx.beginPath();ctx.moveTo(w-21,25);ctx.lineTo(w-15,40);ctx.lineTo(w-21,36);ctx.lineTo(w-27,40);ctx.fill()
  }
  return (x,y)=>{
    const hit=points.find(({rect:r})=>r&&x>=r[0]&&x<=r[2]&&y>=r[1]&&y<=r[3])
    if(hit)return hit.k
    const px=(x-ox)/s,py=(oy-y)/s
    if(px<west-10||px>east+10||py<south-10||py>north+10)return null
    const d=pt=>Math.hypot(x-pt.x,y-pt.y)
    const nearest=points.sort((a,b)=>d(a)-d(b))[0]
    return nearest&&d(nearest)<(walking?9:large?22:12)?nearest.k:[px,py]
  }
}
export function placePins(pins,active,engine,obstacles){
  const w=engine.canvas.clientWidth,h=engine.canvas.clientHeight
  const used=obstacles.filter(o=>o.width&&o.height).map(o=>[o.x,o.y,o.x+o.width,o.y+o.height])
  const narrow=w<680
  const maxPins=narrow?4:w<1000?6:9
  let n=0
  for(const b of pins){
    const pt=engine.project(engine.site.places[b.dataset.id])
    const [mx,my]=engine.site.places[b.dataset.id],cam=engine.camera.position
    const occluded=cam.z<38&&Math.hypot(mx-cam.x,my-cam.y)>102
    if(!pt||n>=maxPins||engine.orbit.d<105||occluded){
      b.hidden=true;continue
    }
    const [x,y]=pt
    const rect=[x-b.pinWidth/2,y-48,x+b.pinWidth/2,y+6]
    if(rect[0]<8||rect[1]<8||rect[2]>w-8||rect[3]>h-10||used.some(r=>overlap(rect,r))){
      b.hidden=true;continue
    }
    b.hidden=false;b.classList.toggle('active',b.dataset.id===active)
    b.style.left=x.toFixed(1)+'px';b.style.top=y.toFixed(1)+'px'
    used.push([rect[0]-18,rect[1]-8,rect[2]+18,rect[3]+9])
    n++
  }
}

let radarBase
function groundMap(site){
  const [x0,y0,x1,y1]=site.bounds,bg=document.createElement('canvas')
  const scale=2.1
  bg.width=Math.ceil((x1-x0+10)*scale)
  bg.height=Math.ceil((y1-y0+10)*scale)
  const ctx=bg.getContext('2d')
  ctx.setTransform(scale,0,0,-scale,(5-x0)*scale,(y1+5)*scale)
  const layers={grass:1,water:2,paving:3,walk:4,court:5,field:5,road:6,house:7}
  for(const [key,...parts] of [...site.polys].sort((a,b)=>layers[a[0]]-layers[b[0]])){
    if(!colors[key])continue
    ctx.beginPath()
    for(const pts of parts){
      pts.forEach(([x,y],i)=>ctx[i?'lineTo':'moveTo'](x,y))
      ctx.closePath()
    }
    ctx.fillStyle=colors[key]
    ctx.fill('evenodd')
    if(key==='house'){ctx.lineWidth=.7;ctx.strokeStyle='#a68157';ctx.stroke()}
  }
  return {site,bg,scale,x0:x0-5,y1:y1+5}
}
export function radar(canvas,w){
  const size=canvas.width,ctx=canvas.getContext('2d')
  const {site}=w.engine,[x,y]=w.pos
  const r=size/2,k=r/(w.room?w.room.radius:w.ride.active?149:92)
  ctx.setTransform(1,0,0,1,r,r)
  ctx.fillStyle='#e4ebee';ctx.fillRect(-r,-r,size,size)
  const point=(u,v,color,radius)=>{
    ctx.beginPath();ctx.arc((u-x)*k,(y-v)*k,radius,0,7)
    ctx.fillStyle=color;ctx.lineWidth=4;ctx.strokeStyle='white';ctx.stroke();ctx.fill()
  }
  if(w.room)w.room.map(ctx,x,y,k,point)
  else{
    if(radarBase?.site!==site)radarBase=groundMap(site)
    const {bg,scale,x0,y1}=radarBase
    ctx.drawImage(bg,(x0-x)*k,(y-y1)*k,bg.width*k/scale,bg.height*k/scale)
    shuttleLine(ctx,w.trip.bus?.route,-x*k,y*k,k,6)
    for(const [u,v] of Object.values(site.places)){
      if(Math.hypot(x-u,y-v)*k>r-12)continue
      point(u,v,'#1265ab',9)
    }
    for(const a of w.traffic?.actors||[]){
      if(a.type==='pedestrian')continue
      point(a.x,a.y,a.type==='bus'?'#343d97':'#c87a23',a.type==='bus'?11:5)
    }
    if(w.chase?.active){
      const [u,v]=w.chase.pos,limit=Math.max(1,Math.hypot(u-x,v-y)*k/(r-13))
      point(x+(u-x)/limit,y+(v-y)/limit,'#c72825',12)
    }
  }
  ctx.save()
  ctx.rotate(-w.engine.orbit.a-Math.PI/2)
  const g=ctx.createRadialGradient(0,0,3,0,0,136)
  g.addColorStop(0,'#1a67da77');g.addColorStop(1,'#1a67da00')
  ctx.beginPath();ctx.moveTo(0,0);ctx.arc(0,0,136,-2.16,-.98);ctx.closePath();ctx.fillStyle=g;ctx.fill()
  ctx.beginPath();ctx.moveTo(0,-26);ctx.lineTo(19,20);ctx.lineTo(0,12);ctx.lineTo(-19,20);ctx.closePath()
  ctx.fillStyle='#ec492e';ctx.lineWidth=6;ctx.lineJoin='round';ctx.strokeStyle='white';ctx.stroke();ctx.fill()
  ctx.restore()
}
