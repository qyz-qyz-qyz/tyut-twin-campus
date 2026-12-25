import * as T from './vendor/three.module.js'
import {Walk,loadSurface} from './walk.js'
import {Atmosphere} from './atmosphere.js'
const clamp=T.MathUtils.clamp, TAU=Math.PI*2
const srgb=new Float32Array(256).map((_,i)=>new T.Color().setRGB(i/255,0,0,T.SRGBColorSpace).r)
const palettes=[
  [0x629450,0x83a650,0x94ac51,0x71994e],
  [0x5d8c42,0x819a44,0x9fa34f,0x6c8d42],
  [0x628c54,0x849e48,0x769348,0x6d9b53],
  [0x36604a,0x46845c,0x627f4a,0x4e7846],
  [0x658733,0x92a946,0x5d8d44,0x789d42]]
const random=i=>{const x=Math.sin(113.74*i+2.41)*43672.419;return x-Math.floor(x)}
const v=new T.Vector3(),p=new T.Vector3(),temp=new T.Object3D(),color=new T.Color()
let grain
function textureNoise(){
  if(grain)return grain
  const size=512,bytes=new Uint8Array(size*size)
  for(let i=0;i<bytes.length;i++)bytes[i]=Math.floor(random(i)*256)
  grain=new T.DataTexture(bytes,size,size,T.RedFormat)
  grain.wrapS=grain.wrapT=T.RepeatWrapping
  grain.minFilter=T.LinearMipmapLinearFilter
  grain.magFilter=T.LinearFilter
  grain.generateMipmaps=true;grain.needsUpdate=true
  return grain
}
function lampTexture(lamps,[x0,y0,x1,y1]){
  const canvas=document.createElement('canvas'),size=1536
  canvas.width=canvas.height=size
  const ctx=canvas.getContext('2d')
  ctx.fillStyle='#000';ctx.fillRect(0,0,size,size)
  ctx.setTransform(size/(x1-x0),0,0,-size/(y1-y0),-x0*size/(x1-x0),y1*size/(y1-y0))
  ctx.globalCompositeOperation='lighter'
  for(const [x,y,z] of lamps){
    const r=z*2.93,g=ctx.createRadialGradient(x,y,0,x,y,r)
    g.addColorStop(0,'#fefefe');g.addColorStop(.38,'#8b8b8b');g.addColorStop(1,'#000')
    ctx.fillStyle=g;ctx.fillRect(x-r,y-r,2*r,2*r)
  }
  return new T.CanvasTexture(canvas)
}
function material(id,vertex,ao,bounds,lamps){
  const m=new T.MeshLambertMaterial({vertexColors:vertex,side:T.DoubleSide})
  if(id===4){m.color.set(0x9ef2ff);m.emissive.set(0x164651);m.emissiveIntensity=.28}
  if(id===1){m.color.set(0xc2e6ff);m.emissive.set(0x0f273c);m.emissiveIntensity=.31}
  if(id===10){m.emissive.set(0xffdb91);m.emissiveIntensity=.65}
  if(id===13){m.polygonOffset=true;m.polygonOffsetFactor=-1.3;m.polygonOffsetUnits=-2}
  if(id===6){m.polygonOffset=true;m.polygonOffsetFactor=-.4;m.polygonOffsetUnits=-1}
  m.userData.snow={value:0}
  m.userData.sky={value:0}
  m.userData.wet={value:0}
  m.customProgramCacheKey=()=>[id,!!ao,'campus'].join('-')
  m.onBeforeCompile=shader=>{
    shader.uniforms.snowLayer=m.userData.snow
    shader.uniforms.windowLight=m.userData.sky
    shader.uniforms.wet=m.userData.wet
    shader.uniforms.asphalt={value:textureNoise()}
    shader.uniforms.lampMap={value:lamps}
    shader.uniforms.bakedAO={value:ao}
    shader.uniforms.planBounds={value:new T.Vector4(...bounds)}
    shader.vertexShader='varying vec3 localPos;\n'+shader.vertexShader.replace('#include <project_vertex>',`
      #include <project_vertex>
      vec4 siteP=vec4(transformed,1.);
      #ifdef USE_INSTANCING
        siteP=instanceMatrix*siteP;
      #endif
      localPos=(modelMatrix*siteP).xyz;
    `)
    shader.fragmentShader='varying vec3 localPos; uniform sampler2D bakedAO,asphalt,lampMap; uniform vec4 planBounds; uniform float snowLayer,windowLight,wet;\n'+shader.fragmentShader.replace('#include <color_fragment>',`
      #include <color_fragment>
      float nz=abs(normalize(cross(dFdx(localPos),dFdy(localPos))+vec3(.0000000001)).z);
      diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.86,.92,.97),snowLayer*.88*smoothstep(.38,.82,nz));
    `+(ao?`
      vec2 st=(localPos.xy-planBounds.xy)/(planBounds.zw-planBounds.xy);
      float occl=texture2D(bakedAO,st).r;
      diffuseColor.rgb*=mix(1.,occl,.64*(1.-smoothstep(0.,1.5,localPos.z)));
      float glow=texture2D(lampMap,st).r*windowLight*(1.-smoothstep(.0,5.,localPos.z));
      totalEmissiveRadiance+=vec3(1.,.72,.36)*glow*(.032+diffuseColor.rgb*.39);
    `:'')+([2,3,6,13,31,7,26].includes(id)?`
      float grit=texture2D(asphalt,localPos.xy*.18).r-.5;
      float patches=texture2D(asphalt,localPos.xy*.0038).r-.5;
      float flecks=texture2D(asphalt,localPos.xy*.033).r-.5;
      float proximity=1.-smoothstep(12.,187.,length(cameraPosition-localPos));
      diffuseColor.rgb*=1.+grit*.66+(flecks*.16+patches*.14)*proximity;
    `:'')+(id===6||id===31?`
      float rim=pow(1.-clamp(abs(normalize(cameraPosition-localPos).z),.0,1.),3.);
      totalEmissiveRadiance+=vec3(.054,.085,.107)*(.54+patches*.45+flecks*.15)*rim*wet;
      diffuseColor.rgb*=1.+grit*.31+flecks*.11;
    `:'')+(id===2||id===7?`
      vec2 tile=${id===7?'vec2(localPos.x+localPos.y,localPos.z)*vec2(3.8,12.)':'localPos.xy*vec2(2.5,5.)'};
      tile.x+=mod(floor(tile.y),2.)*.5;
      vec2 edge=abs(fract(tile)-.5);
      float line=smoothstep(.465,.5,max(edge.x,edge.y));
      vec2 footprint=fwidth(tile);
      float coverage=1.-smoothstep(.03,.56,max(footprint.x,footprint.y));
      diffuseColor.rgb*=1.-line*coverage*.43;
      diffuseColor.rgb*=1.+.086*(texture2D(asphalt,(floor(tile)+.5)/512.).r-.5)*coverage;
    `:'')+(id===4?`
      float s=localPos.x+.34*sin(localPos.y*.41);
      float wave=sin(s*.74+localPos.y*6.2)*sin(s*.51-localPos.y*5.8);
      diffuseColor.rgb*=vec3(.91,1.13,1.08)*(.96+.047*wave);
    `:''))
    if(id===1)shader.fragmentShader=shader.fragmentShader.replace('#include <emissivemap_fragment>',`
      #include <emissivemap_fragment>
      vec3 pane=floor(localPos*.22);
      float scatter=fract(sin(dot(pane,vec3(49.11,37.67,11.15)))*19389.91);
      totalEmissiveRadiance*=mix(1.,mix(.026,1.35,step(.66,scatter)),windowLight);
    `)
  }
  return m
}
function trees(rows,root){
  const clusters=new Map()
  for(let i=0;i<rows.length;i+=6){
    const key=Math.floor(rows[i]/87)+','+Math.floor(rows[i+1]/87)
    if(!clusters.has(key))clusters.set(key,[])
    clusters.get(key).push(...rows.subarray(i,i+6))
  }
  const trunk=new T.CylinderGeometry(.105,.158,1,5)
  trunk.rotateX(Math.PI/2)
  const crown=new T.IcosahedronGeometry(1,0)
  const bark=new T.MeshLambertMaterial({color:0x745343})
  const leaf=material(26,false,null,[0,0,1,1])
  for(const cluster of clusters.values())grove(cluster,root,trunk,crown,bark,leaf)
}
function grove(rows,root,trunk,crown,bark,leaf){
  const n=rows.length/6
  const stems=new T.InstancedMesh(trunk,bark,n)
  const leaves=new T.InstancedMesh(crown,leaf,n*4)
  for(let i=0;i<n;i++){
    const j=i*6,x=rows[j],y=rows[j+1],h=rows[j+2],kind=clamp(Math.round(rows[j+3]),0,4),a=rows[j+4]
    const w=h*[.32,.284,.36,.26,.418][kind],hh=h*(kind===4?.48:.44)
    temp.rotation.set(0,0,a);temp.position.set(x,y,.5*hh);temp.scale.set(h*.16,h*.16,hh);temp.updateMatrix();stems.setMatrixAt(i,temp.matrix)
    const tint=palettes[kind][Math.floor(random(12*i)*4)]
    for(let q=0;q<4;q++){
      const th=a+q*TAU/3,r=q?w*.455:0
      const z=kind===4?.51:q?.562+.086*random(i+q):.767
      temp.position.set(x+Math.sin(th)*r,y+Math.cos(th)*r,h*z)
      temp.rotation.set(.39*random(i),.17*random(i*2+q),th)
      temp.scale.set(w*(q?.722:.797),w*(q?.711:.812),h*(kind===4?.454:kind===2?.37:q?.278:.272))
      temp.updateMatrix();leaves.setMatrixAt(i*4+q,temp.matrix)
      leaves.setColorAt(i*4+q,color.setHex(tint).multiplyScalar((q?.837:1.146)+random(71*i+q)*.19))
    }
  }
  for(const m of [stems,leaves]){
    m.computeBoundingBox()
    m.userData={layer:'trees',lod:0,box:m.boundingBox,tile:true};m.receiveShadow=true;m.castShadow=true
    m.computeBoundingSphere();root.add(m)
  }
}
async function decode(site,code,notify){
  const response=await fetch('../generated/'+code+'.bin.gz')
  if(!response.ok)throw new Error('本地模型读取失败')
  const raw=await response.arrayBuffer()
  const packed=new Uint8Array(raw)[0]===31
  const buf=packed?await new Response(new Blob([raw]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer():raw
  const size=new DataView(buf).getUint32(0,true)
  const data=JSON.parse(new TextDecoder().decode(new Uint8Array(buf,4,size)))
  if(data.version<4)throw new Error('需要更新网页模型包')
  const read=([start,len],Type=Float32Array)=>new Type(buf,size+4+start,len)
  const root=new T.Group(),proto={},mats=new Map()
  const ao=await new T.TextureLoader().loadAsync('../generated/'+code+'-ao.webp')
  root.userData.ao=ao
  root.userData.lamps=lampTexture(data.lamps||[],site.bounds)
  function mat(id,vertex,layer){
    const shade=['ground','water','field'].includes(layer),key=[id,vertex,shade].join(':')
    if(!mats.has(key))mats.set(key,material(id,vertex,shade?ao:null,site.bounds,root.userData.lamps))
    return mats.get(key)
  }
  function add(mesh,layer,name,lod,bounds,id,tile){
    mesh.userData={layer,name,lod,id,tile,box:new T.Box3(new T.Vector3(...bounds),new T.Vector3(...bounds.slice(3)))}
    mesh.receiveShadow=true
    mesh.castShadow=(layer==='build'||layer==='field')&&lod<2
    mesh.matrixAutoUpdate=false
    if(mesh.isInstancedMesh)mesh.boundingSphere=mesh.userData.box.getBoundingSphere(new T.Sphere())
    else mesh.geometry.boundingSphere=mesh.userData.box.getBoundingSphere(new T.Sphere())
    root.add(mesh)
  }
  for(const [key,[positions,indices]] of Object.entries(data.shapes)){
    const g=new T.BufferGeometry(),arr=new T.InterleavedBuffer(read(positions),6)
    g.setAttribute('position',new T.InterleavedBufferAttribute(arr,3,0))
    g.setAttribute('normal',new T.InterleavedBufferAttribute(arr,3,3))
    g.setIndex(new T.BufferAttribute(read(indices,Uint32Array),1));proto[key]=g
  }
  let clock=performance.now()
  for(const [layer,name,lod,key,id,r,bounds,tile] of data.packets){
    const a=read(r),mesh=new T.InstancedMesh(proto[key],mat(id,false,layer),a.length/16)
    for(let j=0;j<a.length;j+=16){
      temp.matrix.set(a[j],a[j+1],a[j+2],a[j+3],a[j+4],a[j+5],a[j+6],a[j+7],a[j+8],a[j+9],a[j+10],a[j+11],0,0,0,1)
      mesh.setMatrixAt(j/16,temp.matrix)
      color.setRGB(a[j+12],a[j+13],a[j+14],T.SRGBColorSpace)
      mesh.setColorAt(j/16,color)
    }
    add(mesh,layer,name,lod,bounds,id,tile)
    if(performance.now()-clock>28){await new Promise(requestAnimationFrame);clock=performance.now()}
  }
  notify('载入场地与植被')
  const linear=new Uint8Array(256).map((_,i)=>Math.round(srgb[i]*255))
  for(const [layer,name,lod,id,positions,normals,colors,indices,bounds,tile] of data.surfaces){
    const g=new T.BufferGeometry()
    g.setAttribute('position',new T.BufferAttribute(read(positions),3))
    g.setAttribute('normal',new T.BufferAttribute(read(normals,Int8Array),3,true))
    g.setIndex(new T.BufferAttribute(read(indices,Uint32Array),1))
    const rgba=read(colors,Uint8Array)
    if(rgba.length!==positions[1]/3*4)throw new Error('表面颜色数据不完整')
    for(let i=0;i<rgba.length;i+=4){
      rgba[i]=linear[rgba[i]];rgba[i+1]=linear[rgba[i+1]];rgba[i+2]=linear[rgba[i+2]]
    }
    g.setAttribute('color',new T.BufferAttribute(rgba,4,true))
    add(new T.Mesh(g,mat(id,true,layer)),layer,name,lod,bounds,id,tile)
    if(performance.now()-clock>29){await new Promise(requestAnimationFrame);clock=performance.now()}
  }
  trees(read(data.trees),root)
  root.updateMatrixWorld(true)
  return root
}
function dispose(root){
  if(!root)return
  const resources=new Set()
  root.traverse(m=>{
    if(m.geometry)resources.add(m.geometry)
    if(m.material)resources.add(m.userData.original||m.material)
    if(m.isInstancedMesh)m.dispose()
  })
  for(const r of resources)r.dispose()
  root.userData.ao.dispose()
  root.userData.lamps.dispose()
  root.removeFromParent()
}
function fromCamera([eye,target,lens,ortho]){
  const [x,y,z]=eye.map((k,i)=>k-target[i])
  const dist=Math.hypot(x,y,z)
  return {x:target[0],y:target[1],z:target[2],a:x||y?Math.atan2(y,x):-Math.PI/2,e:Math.atan2(z,Math.hypot(x,y)),d:dist,f:ortho||36*dist/lens}
}
export class CampusRenderer{
  constructor(canvas,change,onpick){
    this.canvas=canvas;this.change=change;this.pick=onpick;this.ticket=0
    this.renderer=new T.WebGLRenderer({canvas,alpha:false,antialias:true,powerPreference:'high-performance'})
    const r=this.renderer
    this.soft=/swiftshader|llvmpipe/i.test(this.driver())
    r.outputColorSpace=T.SRGBColorSpace
    r.toneMapping=T.NoToneMapping
    r.shadowMap.enabled=true
    r.shadowMap.type=T.PCFShadowMap
    r.shadowMap.autoUpdate=false
    this.scene=new T.Scene()
    this.perspective=new T.PerspectiveCamera(34,1,.2,4000)
    this.ortho=new T.OrthographicCamera(-1,1,1,-1,.2,4000)
    this.ortho.up.set(0,0,1)
    this.camera=this.perspective
    this.camera.up.set(0,0,1)
    this.sky=new T.HemisphereLight(0xeaf6ff,0xeae0d4,1.94)
    this.sky.position.set(0,0,1)
    this.sun=new T.DirectionalLight(0xfff1d6,2.12)
    this.sun.castShadow=true
    this.sun.shadow.mapSize.setScalar(this.soft?1024:3072)
    this.sun.shadow.normalBias=.071;this.sun.shadow.bias=-.00005
    this.scene.add(this.sky,this.sun,this.sun.target)
    this.clay=new T.MeshLambertMaterial({color:0xe5e6e4,side:T.DoubleSide})
    this.clay.onBeforeCompile=shader=>{
      shader.fragmentShader=shader.fragmentShader.replace('#include <color_fragment>','')
    }
    this.clay.customProgramCacheKey=()=> 'neutral-gypsum'
    this.orbit=fromCamera([[204,428,216],[-10,73,13],40])
    this.layers={build:true,ground:true,water:true,trees:true}
    this.drag=new Map();this.dragged=false
    this.walk=new Walk(this)
    this.climate=new Atmosphere(this)
    this.time(15.5);this.events()
    this.resize()
  }
  driver(){
    const gl=this.renderer.getContext(),info=gl.getExtension('WEBGL_debug_renderer_info')
    return info?gl.getParameter(info.UNMASKED_RENDERER_WEBGL):''
  }
  resize(){
    const w=this.canvas.clientWidth,h=this.canvas.clientHeight
    this.renderer.setPixelRatio(Math.min(devicePixelRatio||1,this.soft?(this.walk.active?Math.min(.92,840/w):1):this.walk.active?1.34:1.6))
    this.renderer.setSize(w,h,false)
    this.camera.aspect=w/h
    this.queue(true)
  }
  async load(code,site,start,notify){
    const id=++this.ticket
    this.walk.exit()
    this.surface=null
    const root=await decode(site,code,notify)
    if(id!==this.ticket){dispose(root);return false}
    dispose(this.root)
    this.root=root;this.scene.add(root)
    this.code=code;this.site=site
    this.climate.set()
    this.fly(start,true)
    this.render(true)
    return true
  }
  mode(clay){
    this.white=clay
    if(this.root)for(const mesh of this.root.children){
      mesh.userData.original??=mesh.material
      mesh.material=clay?this.clay:mesh.userData.original
    }
    this.queue(true)
  }
  time(hour,weather){this.climate.set(hour,weather)}
  async enterWalk(k,point,shot){
    const id=this.ticket
    const nav=this.surface||await loadSurface(this.code)
    if(id!==this.ticket)return false
    this.surface=nav
    return this.walk.enter(nav,k,point,shot)
  }
  fly(cam,snap=false){
    const end=fromCamera(cam)
    const next=cam[3]?this.ortho:this.perspective
    this.projectionTop=end.e>1.56
    if(next!==this.camera){
      next.aspect=this.camera.aspect
      this.camera=next;snap=true
    }
    if(snap||this.soft||matchMedia('(prefers-reduced-motion:reduce)').matches){
      this.anim=null;this.orbit=end
    }else{
      const from={...this.orbit}
      end.a=from.a+Math.atan2(Math.sin(end.a-from.a),Math.cos(end.a-from.a))
      const len=Math.hypot(from.x-end.x,from.y-end.y)
      this.anim={from,end,start:performance.now(),lift:Math.min(370,len*.49),ms:Math.min(1200,610+len*.66)}
    }
    this.queue(true)
  }
  zoom(f){
    if(this.walk.active){this.walk.distance=clamp(this.walk.distance*f,1.75,8);this.queue();return}
    this.anim=null
    const o=this.orbit,k=clamp(o.d*f,2.6,2400)/o.d
    o.d*=k;o.f*=k;this.queue(true)
  }
  pan(dx,dy){
    const o=this.orbit,scale=this.width()/this.canvas.clientWidth
    o.x=clamp(o.x+scale*(dx*Math.sin(o.a)+dy*Math.cos(o.a)),-780,780)
    o.y=clamp(o.y+scale*(-dx*Math.cos(o.a)+dy*Math.sin(o.a)),-850,890)
  }
  north(){
    if(this.walk.active){
      this.walk.yaw=0
      if(this.walk.ride.active)this.walk.ride.axis=0
      this.queue();return
    }
    this.anim=null;this.orbit.a=-Math.PI/2;this.orbit.e=Math.max(.62,this.orbit.e);this.queue(true)
  }
  width(){
    if(this.camera.isOrthographicCamera){
      const [x,y,x2,y2]=this.site.bounds
      const h=y2-y,w=x2-x
      const top=this.projectionTop
      const span=this.site.cameras[top?'正投影':'全景'][3]
      const ratio=this.camera.aspect/(1-this.inset)
      return this.orbit.f*(top?Math.max(w*1.16,h*1.11*ratio)/span:Math.max(1.02,ratio*.64))
    }
    return this.orbit.f*Math.min(1.34,Math.max(.68,this.camera.aspect/1.65))
  }
  queue(shadow=false){
    if(shadow)this.shadow=true
    if(!this.frame)this.frame=requestAnimationFrame(()=>{this.frame=0;this.render()})
  }
  render(force=false){
    if(!this.root||this.renderer.getContext().isContextLost())return
    const t=this.anim,o=this.orbit,c=this.camera,r=this.renderer
    const now=performance.now(),walking=this.walk.active
    const advancing=walking&&this.walk.tick(now)
    if(!walking){
    if(t){
      const k=clamp((performance.now()-t.start)/t.ms,0,1),u=k*k*(3-2*k)
      for(const key of Object.keys(o))o[key]=T.MathUtils.lerp(t.from[key],t.end[key],u)
      const lift=Math.sin(u*Math.PI)*t.lift
      o.d+=lift;o.f+=lift*1.25;o.e+=Math.min(.36,lift/360)
      if(k>=1)this.anim=null
    }
    c.position.set(o.x+Math.cos(o.a)*Math.cos(o.e)*o.d,o.y+Math.sin(o.a)*Math.cos(o.e)*o.d,Math.max(1.54,o.z+Math.sin(o.e)*o.d))
    if(c.isOrthographicCamera){
      const rail=document.getElementById('views')
      this.inset=clamp((rail.getBoundingClientRect().height+32)/this.canvas.clientHeight,.05,.33)
      const half=this.width()/2
      Object.assign(c,{left:-half,right:half,top:half*(1-this.inset)/c.aspect,bottom:-half*(1+this.inset)/c.aspect})
    }else c.fov=clamp(360/Math.PI*Math.atan(this.width()/(2*o.d*c.aspect)),18,94)
    if(o.e>1.569)c.up.set(0,1,0)
    else c.up.set(0,0,1)
    c.near=clamp(o.d*.019,.13,25);c.far=Math.max(1720,o.d+1670)
    c.lookAt(o.x,o.y,o.z)
    }
    c.updateMatrixWorld();c.updateProjectionMatrix()
    p.set(o.x,o.y,o.z)
    const moving=this.anim||this.drag.size||advancing
    for(const mesh of this.root.children){
      const {layer,lod,box,name,tile}=mesh.userData
      const on=this.layers[layer==='field'?'ground':layer]!==false
      const far=lod===2?115:lod===1?325:Infinity
      const d=box?box.distanceToPoint(c.position):0
      if(walking){
        const farLOD=this.soft?[145,67,30]:[410,179,79]
        mesh.visible=on&&((!lod&&!tile)||d<farLOD[lod]*(name?1.35:1))
      }else mesh.visible=on&&(!lod||d<far*(moving?.67:1)||(name&&d<185&&lod===2&&!moving))
    }
    if((this.shadow||force)&&(!moving||walking||force)){
      const w=clamp(this.width()*.746,46,960)
      this.sun.shadow.normalBias=Math.max(.026,w/2650)
      this.sun.shadow.bias=-.000011-w/12400000
      this.sun.target.position.copy(p)
      this.sun.position.copy(p).addScaledVector(this.direction,1220)
      const sc=this.sun.shadow.camera
      Object.assign(sc,{left:-w,right:w,top:w,bottom:-w,near:3,far:2670})
      sc.updateProjectionMatrix();r.shadowMap.needsUpdate=true;this.shadow=false
    }
    const storm=!this.walk.room&&this.climate.tick(now)
    this.walk.room?.lighting()
    r.render(this.scene,c)
    if(!storm||moving||force||this.uiDirty||this.lastChange===undefined||now-this.lastChange>350){
      this.change(this);this.lastChange=now;this.uiDirty=false
    }
    if(this.anim)this.queue(true)
    else if(advancing||storm)this.queue()
  }
  project(pos){
    v.fromArray(pos).project(this.camera)
    if(v.z< -1||v.z>1||Math.abs(v.x)>1.01||Math.abs(v.y)>1.01)return null
    return [(v.x*.5+.5)*this.canvas.clientWidth,(-v.y*.5+.5)*this.canvas.clientHeight]
  }
  events(){
    const c=this.canvas
    c.addEventListener('contextmenu',e=>e.preventDefault())
    c.addEventListener('wheel',e=>{
      e.preventDefault();this.zoom(Math.exp(clamp(e.deltaY,-300,300)*.00149))
    },{passive:false})
    c.addEventListener('pointerdown',e=>{
      this.anim=null;c.setPointerCapture(e.pointerId)
      if(!this.drag.size){this.dragged=false;this.down=[e.clientX,e.clientY]}
      this.drag.set(e.pointerId,[e.clientX,e.clientY])
      if(this.drag.size>1)this.dragged=true
    })
    c.addEventListener('pointermove',e=>{
      const prev=this.drag.get(e.pointerId)
      if(!prev)return
      const dx=e.clientX-prev[0],dy=e.clientY-prev[1]
      if(!this.dragged&&Math.hypot(e.clientX-this.down[0],e.clientY-this.down[1])<4)return
      this.dragged=true
      if(this.walk.active)this.walk.look(dx,dy)
      else if(this.drag.size>1){
        const other=[...this.drag.values()].find(a=>a!==prev)
        const d0=Math.hypot(prev[0]-other[0],prev[1]-other[1])
        const d1=Math.hypot(e.clientX-other[0],e.clientY-other[1])
        if(d0>2&&d1>2)this.zoom(d0/d1)
        this.pan(dx*.5,dy*.5)
      }else if(e.buttons===2||e.shiftKey||e.buttons===4)this.pan(dx,dy)
      else{
        this.orbit.a-=dx*.0054
        this.orbit.e=clamp(this.orbit.e+dy*.0048,.025,1.568)
      }
      this.drag.set(e.pointerId,[e.clientX,e.clientY]);this.queue(true)
    })
    const end=e=>{
      if(!this.drag.has(e.pointerId))return
      this.drag.delete(e.pointerId)
      if(!this.walk.active&&!this.dragged&&e.type==='pointerup'){
        const b=c.getBoundingClientRect()
        this.pick(e.clientX-b.left,e.clientY-b.top)
      }
      if(!this.drag.size)this.queue(!this.walk.active)
    }
    for(const k of ['pointerup','pointercancel','lostpointercapture'])c.addEventListener(k,end)
  }
}
