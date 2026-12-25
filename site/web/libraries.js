import * as T from './vendor/three.module.js'

const base='../generated/libraries/'
let index
const cache=new Map()
export const isLibrary=k=>k==='library'||k==='oldlib'
export async function libraryIndex(code){
  if(!index){
    const r=await fetch(base+'index.json')
    if(!r.ok)throw Error('未找到两馆楼层索引')
    index=await r.json()
  }
  return index[code]
}
export async function libraryFloor(code,n){
  const levels=await libraryIndex(code)
  const meta=levels.find(l=>l.number===Number(n))||levels[code==='mx'?1:0]
  if(cache.has(meta.file))return cache.get(meta.file)
  const r=await fetch(base+meta.file)
  if(!r.ok)throw Error(meta.plate+'未能加载')
  const raw=await r.arrayBuffer()
  const q=await (new Uint8Array(raw)[0]===31
    ?new Response(new Blob([raw]).stream().pipeThrough(new DecompressionStream('gzip')))
    :new Response(raw)).json()
  if(q.site!==code||q.number!==meta.number)throw Error('楼层信息不一致')
  if(cache.size>2)cache.delete(cache.keys().next().value)
  cache.set(meta.file,q)
  return q
}
function inRing(ring,x,y,margin){
  let inside=false
  for(let i=0,j=ring.length-1;i<ring.length;j=i++){
    const [a,b]=ring[j],[c,d]=ring[i]
    const dx=c-a,dy=d-b
    const f=Math.min(1,Math.max(0,((x-a)*dx+(y-b)*dy)/(dx*dx+dy*dy||1)))
    if((a+dx*f-x)**2+(b+dy*f-y)**2<margin**2)return 0
    if((b>y)!==(d>y)&&x<a+dx*(y-b)/dy)inside=!inside
  }
  return inside?1:-1
}
export function onDeck(q,x,y,margin){
  return q.polygons.some(([outline,...holes])=>inRing(outline,x,y,margin)===1&&holes.every(h=>inRing(h,x,y,margin)===-1))
}
export function putDeck(q,root){
  const points=r=>r.map(([x,y])=>new T.Vector2(x,y))
  const shapes=q.polygons.map(([path,...holes])=>{
    const s=new T.Shape(points(path))
    for(const hole of holes)s.holes.push(new T.Path(points(hole)))
    return s
  })
  const geo=new T.ShapeGeometry(shapes)
  const floor=new T.MeshLambertMaterial({color:q.site==='mx'?0xddd5c4:0xe0d4bf})
  floor.onBeforeCompile=s=>{
    s.fragmentShader=s.fragmentShader.replace('#include <color_fragment>',[
      '#include <color_fragment>',
      'vec2 p=vMapUv/.91;',
      'vec2 ds=abs(fract(p+.5)-.5)/max(fwidth(p),vec2(.001));',
      'diffuseColor.rgb*=.80+.20*smoothstep(0.,1.,min(ds.x,ds.y));'
    ].join('\n').replace('vMapUv','vUv'))
  }
  floor.defines={USE_UV:''}
  root.add(new T.Mesh(geo,floor))
  const ceiling=new T.Mesh(geo,new T.MeshLambertMaterial({color:0xf6f4ec,side:T.BackSide}))
  ceiling.position.z=q.height
  root.add(ceiling)
}
export function tracePlan(ctx,polygons,X,Y){
  ctx.beginPath()
  for(const rings of polygons)for(const r of rings){
    r.forEach(([a,b],j)=>j?ctx.lineTo(X(a),Y(b)):ctx.moveTo(X(a),Y(b)))
    ctx.closePath()
  }
}
export function drawLibraryPlan(canvas,meta,room){
  const bounds=canvas.getBoundingClientRect()
  canvas.width=Math.round(bounds.width*2);canvas.height=Math.round(bounds.height*2)
  const w=canvas.width,h=canvas.height,ctx=canvas.getContext('2d')
  const [a,b,c,d]=meta.bounds,k=Math.min((w-74)/(c-a),(h-72)/(d-b))
  const X=x=>w/2+(x-(a+c)/2)*k,Y=y=>h/2-(y-(d+b)/2)*k
  ctx.fillStyle='#eef4f6';ctx.fillRect(0,0,w,h)
  ctx.strokeStyle='#dce6eb';ctx.lineWidth=1
  ctx.beginPath()
  for(let x=0;x<w;x+=32){ctx.moveTo(x,.5);ctx.lineTo(x,h)}
  for(let y=0;y<h;y+=32){ctx.moveTo(0,y);ctx.lineTo(w,y)}
  ctx.stroke()
  tracePlan(ctx,meta.polygons,X,Y)
  ctx.fillStyle='#fffcf3';ctx.fill('evenodd')
  ctx.strokeStyle='#315368';ctx.lineWidth=4;ctx.lineJoin='round';ctx.stroke()
  for(const [x,y,dx,dy,tall] of meta.blocks){
    ctx.fillStyle=tall?'#648794':'#c99b69'
    ctx.fillRect(X(x-dx/2),Y(y+dy/2),dx*k,dy*k)
  }
  const radius=Math.max(16,Math.min(24,Math.round(k*2.35)))
  ctx.font='bold '+Math.round(radius*1.28)+'px Arial';ctx.textAlign='center';ctx.textBaseline='middle'
  const colors={lift:'#946219',door:'#ad422e',service:'#126d60'}
  for(const [i,{x,y,kind}] of meta.zones.entries()){
    ctx.fillStyle=colors[kind]||'#105b8f'
    ctx.beginPath();ctx.arc(X(x),Y(y),radius,0,7);ctx.fill()
    ctx.strokeStyle='white';ctx.lineWidth=3;ctx.stroke()
    ctx.fillStyle='white';ctx.fillText(String(i+1),X(x),Y(y)+1)
  }
  if(room.q.number===meta.number){
    const [x,y]=room.w.pos
    ctx.save();ctx.translate(X(x),Y(y));ctx.rotate(room.w.yaw)
    const over=meta.zones.some(z=>Math.hypot(z.x-x,z.y-y)*k<radius+14)
    if(over)ctx.translate(0,-radius-15)
    ctx.beginPath();ctx.moveTo(0,-21);ctx.lineTo(14,13);ctx.lineTo(0,7);ctx.lineTo(-14,13);ctx.closePath()
    ctx.fillStyle='#e65127';ctx.fill();ctx.strokeStyle='white';ctx.lineWidth=3;ctx.stroke();ctx.restore()
  }
  ctx.font='bold 23px Arial';ctx.fillStyle='#234e67';ctx.fillText('N',w-28,23)
  ctx.beginPath();ctx.moveTo(w-28,40);ctx.lineTo(w-17,77);ctx.lineTo(w-28,68);ctx.lineTo(w-39,77);ctx.fill()
  return (u,v)=>{
    const dist=z=>Math.hypot(X(z.x)-u,Y(z.y)-v)
    const zone=meta.zones.filter(z=>dist(z)<radius+10).sort((a,b)=>dist(a)-dist(b))[0]
    if(zone)return [zone.x,zone.y,zone.yaw]
    const x=(u-w/2)/k+(a+c)/2,y=(h/2-v)/k+(d+b)/2
    return [x,y,room.w.yaw]
  }
}

