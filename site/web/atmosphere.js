import * as T from './vendor/three.module.js'

const {clamp,smoothstep}=T.MathUtils
const kinds={
  clear:[.12,1,.00031,0xdeeaf2],cloudy:[.73,.38,.00064,0xd6e0e5],
  rain:[.92,.12,.00285,0xb4c5d3],snow:[.88,.26,.00215,0xebf1f7],fog:[.82,.21,.0067,0xd6dedf]
}
const vertex=`
varying vec3 ray;
void main(){
  ray=position;
  vec4 p=projectionMatrix * modelViewMatrix * vec4(position,1.);
  gl_Position=p.xyww;
}`
const fragment=`
varying vec3 ray;
uniform vec3 sunDir, horizon, zenith;
uniform float day, cover;
float hash(vec2 p){
  return fract(sin(dot(mod(p,123.73),vec2(41.638,17.173)))*43756.52);
}
float noise(vec2 p){
  vec2 i=floor(p),a=fract(p);
  a=a*a*(3.-2.*a);
  return mix(mix(hash(i),hash(i+vec2(1,0)),a.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1)),a.x),a.y);
}
void main(){
  vec3 v=normalize(ray);
  float h=clamp(v.z,0.,1.);
  vec3 sky=mix(horizon,zenith,pow(h,.51));
  if(h>.001){
    float a=dot(v,sunDir);
    float sun=smoothstep(.99979,.99986,a)+.48*pow(max(a,0.),35.);
    sky+=vec3(1.,.85,.59)*sun*(1.-cover)*smoothstep(-.075,.05,sunDir.z);
    vec2 cell=v.xy/(.95+h)*497.;
    float star=step(.997,hash(floor(cell)))*(1.-smoothstep(.031,.29,length(fract(cell)-.5)));
    sky+=vec3(.66,.77,1.)*star*(1.-day)*(1.-cover)*smoothstep(.06,.28,h);
    float moon=smoothstep(.99977,.99986,-a);
    sky+=moon*vec3(.82,.92,1.)*(1.-day);
    vec2 p=v.xy/(h+.087)*2.35;
    float n=noise(p)*.51+noise(p*2.49)*.271+noise(p*5.17)*.142+noise(p*11.8)*.077;
    float mask=smoothstep(.76-cover*.56,1.07-cover*.56,n)*smoothstep(.018,.21,h);
    vec3 cloud=mix(vec3(.047,.061,.092),vec3(.97,.99,1.)*(1.07-.38*cover),day);
    sky=mix(sky,cloud,mask*.88);
  }
  gl_FragColor=vec4(sky,1.);
  #include <colorspace_fragment>
}`
function particles(rain){
  const count=rain?2500:1800
  const positions=new Float32Array(count*3*(rain?2:1))
  const seed=new Float32Array(positions.length/3)
  for(let i=0;i<count;i++){
    const x=T.MathUtils.seededRandom()-.5,y=T.MathUtils.seededRandom()-.5,z=T.MathUtils.seededRandom()
    const j=i*(rain?6:3),n=i*(rain?2:1)
    positions.set([x,y,z],j)
    seed[n]=T.MathUtils.seededRandom()
    if(rain){positions.set([x+.00095,y-.00027,z-.016],j+3);seed[n+1]=seed[n]}
  }
  const geometry=new T.BufferGeometry()
  geometry.setAttribute('position',new T.BufferAttribute(positions,3))
  geometry.setAttribute('phase',new T.BufferAttribute(seed,1))
  const shader=new T.ShaderMaterial({
    uniforms:{elapsed:{value:0},span:{value:1},brightness:{value:1}},
    vertexShader:`
      attribute float phase;
      varying float alpha;
      uniform float elapsed,span;
      void main(){
        float dt=elapsed*(.84+.32*phase);
        vec3 pos=position;
        pos.z=fract(pos.z-dt*${rain?'.74':'.062'})-.5;
        pos.xy+=vec2(.05,-.03)*pos.z;
        ${rain?'':'pos.x+=.024*sin(2.61*dt+24.*phase);pos.y+=.016*cos(1.8*dt+16.*phase);'}
        vec4 view=modelViewMatrix*vec4(pos*span,1.);
        gl_Position=projectionMatrix*view;
        gl_PointSize=1.+phase*2.9;
        alpha=(.47+phase*.5)*(1.-smoothstep(.3,.63,length(pos)));
      }
    `,
    fragmentShader:`
      uniform float brightness;
      varying float alpha;
      void main(){
        float a=${rain?'.52':'1.-smoothstep(.21,.5,length(gl_PointCoord-.5))'};
        gl_FragColor=vec4(vec3(.91,.96,1.)*brightness,a*alpha);
        #include <colorspace_fragment>
      }
    `,
    depthWrite:false,transparent:true,toneMapped:false
  })
  const mesh=rain?new T.LineSegments(geometry,shader):new T.Points(geometry,shader)
  mesh.frustumCulled=false
  mesh.renderOrder=9
  mesh.visible=false
  return mesh
}
export class Atmosphere{
  constructor(engine){
    this.e=engine
    this.kind='clear'
    this.hour=15.5
    this.rain=particles(true)
    this.snow=particles(false)
    this.uniforms={sunDir:{value:new T.Vector3()},day:{value:1},cover:{value:0},horizon:{value:new T.Color()},zenith:{value:new T.Color()}}
    this.sky=new T.Mesh(new T.SphereGeometry(1,36,18),new T.ShaderMaterial({uniforms:this.uniforms,vertexShader:vertex,fragmentShader:fragment,side:T.BackSide,depthWrite:false,toneMapped:false}))
    this.sky.frustumCulled=false
    this.sky.renderOrder=-20
    engine.scene.add(this.sky,this.rain,this.snow)
    this.snow.userData.weather=true;this.rain.userData.weather=true
    this.motion=matchMedia('(prefers-reduced-motion:reduce)')
    this.motion.addEventListener('change',()=>engine.queue())
    this.last=0
    this.elapsed=0
  }
  set(hour=this.hour,kind=this.kind){
    this.hour=clamp(hour,0,23+59/60)
    this.kind=kind in kinds?kind:'clear'
    const [cover,power,density,haze]=kinds[this.kind],e=this.e
    const a=(this.hour-6.33)*Math.PI/12
    const elevation=Math.sin(a)*.827
    const twilight=(1-smoothstep(Math.abs(elevation),.013,.29))*(1-cover)
    const daylight=smoothstep(elevation,-.173,.2)
    const f=Math.pow(clamp(elevation*1.21,0,1),.52)
    this.density=density
    const red=new T.Color(0xffac72)
    const u=this.uniforms
    const horizon=u.horizon.value.set(0x15253f).lerp(new T.Color(haze),daylight).lerp(red,twilight*.71)
    u.zenith.value.set(0x071428).lerp(new T.Color(0x4d96d6).lerp(new T.Color(haze),cover*.86),daylight)
    u.sunDir.value.set(Math.cos(a),-.56*Math.sin(a),elevation).normalize()
    u.day.value=daylight;u.cover.value=cover
    e.scene.background=horizon
    e.scene.fog=new T.FogExp2(horizon,density)
    e.direction=u.sunDir.value.clone()
    if(elevation<0)e.direction.negate()
    e.direction.z=Math.max(.14,e.direction.z)
    e.direction.normalize()
    e.sky.color.set(0x91afdf).lerp(new T.Color(0xe3f2ff),daylight).lerp(red,twilight*.28)
    e.sky.groundColor.set(0x92a1bb).lerp(new T.Color(0xeee6da),daylight)
    e.sky.intensity=.71+daylight*(.84+.52*f+.32*cover)
    e.sun.color.set(0x9cbdf9).lerp(red,daylight).lerp(new T.Color(0xfff1da),f)
    e.sun.intensity=(.41*(1-daylight)+2.75*f)*power
    const snow=this.kind==='snow',wet=this.kind==='rain'
    this.rain.visible=wet
    this.snow.visible=snow
    for(const particle of [this.rain,this.snow])particle.material.uniforms.brightness.value=.43+.57*daylight
    for(const o of e.root?.children||[]){
      const {id,layer}=o.userData,m=o.userData.original||o.material
      if(!m?.color)continue
      if(m.userData.sky)m.userData.sky.value=1-daylight
      if(m.userData.wet)m.userData.wet.value=wet?1:0
      if(id===10){m.emissive.set(0xffd88c);m.emissiveIntensity=(1-daylight)*3.9+.28}
      if(id===1){
        m.emissive.set(0xffbe75).lerp(new T.Color(0x0f273c),daylight)
        m.emissiveIntensity=.32+.25*(1-daylight)
      }
      if(id===6||id===31)m.color.set(wet?0xc4d5e0:snow?0xe4f0ff:0xffffff)
      if((id===2||id===5||id===3||id===25||id===27||layer==='trees')&&m.userData.snow)m.userData.snow.value=snow?1:0
    }
    e.queue(true)
  }
  tick(now){
    const e=this.e,c=e.camera,o=e.orbit
    const ortho=c.isOrthographicCamera
    const dist=e.walk.active?2.9:o.d
    const span=clamp(dist*2.05,27,1950)
    e.scene.fog.density=this.density*Math.min(1,(this.kind==='fog'?214:445)/Math.max(1,dist))
    this.sky.visible=!ortho
    this.sky.scale.setScalar(c.far*.92)
    this.sky.position.copy(c.position)
    const active=this.kind==='rain'?this.rain:this.kind==='snow'?this.snow:null
    if(!active)return false
    if(!this.motion.matches)this.elapsed+=Math.min((now-this.last)*.001,.1)
    this.last=now
    active.material.uniforms.elapsed.value=this.elapsed
    active.material.uniforms.span.value=span
    if(ortho)active.position.set(o.x,o.y,span*.41)
    else active.position.copy(c.position).addScaledVector(c.getWorldDirection(new T.Vector3()),span*.215)
    return !this.motion.matches
  }
}
