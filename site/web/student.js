import * as T from './vendor/three.module.js'

const PI=Math.PI, TAU=PI*2, sin=Math.sin, cos=Math.cos
const navy=0x24354b, denim=0x31435d, skin=0xe2a37d, hair=0x291f22
const blue=0x2164ac, trim=0xf6efdc, grey=0x778394, red=0xdb6939, gold=0xf3ac51
const fabric=new T.MeshStandardMaterial({vertexColors:true,roughness:.86})
const vec=new T.Vector3(),rgb=new T.Color()

// Assemble each joint into a single draw, preserving smooth surface normals and fabric colours.
export class Joint extends T.Group{
  constructor(parent,x=0,y=0,z=0){
    super()
    this.position.set(x,y,z)
    this.positions=[];this.normals=[];this.colors=[]
    parent.add(this)
  }
  part(g,c,x,y,z,a=0,b=0,k=0){
    g.rotateX(a);g.rotateY(b);g.rotateZ(k);g.translate(x,y,z)
    const {position:p,normal:n}=g.attributes
    rgb.setHex(c)
    for(let i=0;i<(g.index?.count??p.count);i++){
      const j=g.index?g.index.getX(i):i
      this.positions.push(p.getX(j),p.getY(j),p.getZ(j))
      this.normals.push(n.getX(j),n.getY(j),n.getZ(j))
      this.colors.push(rgb.r,rgb.g,rgb.b)
    }
    g.dispose()
  }
  oval(c,x,y,z,w,d,h,a=0,b=0,k=0){
    this.part(new T.SphereGeometry(1,16,12).scale(w,d,h),c,x,y,z,a,b,k)
  }
  box(c,x,y,z,w,d,h,a=0,b=0,k=0){
    this.part(new T.BoxGeometry(w,d,h),c,x,y,z,a,b,k)
  }
  tube(c,x,y,z,r1,r2,h,d=1,a=0,b=0,k=0){
    this.part(new T.CylinderGeometry(r1,r2,h,16).rotateX(PI/2).scale(1,d,1),c,x,y,z,a,b,k)
  }
  line(c,r,...points){
    const path=new T.CatmullRomCurve3(points.map(a=>new T.Vector3(...a)))
    this.part(new T.TubeGeometry(path,points.length*3,r,7,false),c,0,0,0)
  }
  pack(c,x,y,z,w,d,h,r){
    const s=new T.Shape(),u=w/2,v=h/2
    s.moveTo(-u+r,-v);s.lineTo(u-r,-v);s.quadraticCurveTo(u,-v,u,-v+r)
    s.lineTo(u,v-r);s.quadraticCurveTo(u,v,u-r,v)
    s.lineTo(-u+r,v);s.quadraticCurveTo(-u,v,-u,v-r)
    s.lineTo(-u,-v+r);s.quadraticCurveTo(-u,-v,-u+r,-v)
    const bevel=Math.min(r*.41,.014,d*.36)
    const g=new T.ExtrudeGeometry(s,{depth:d-2*bevel,bevelThickness:bevel,bevelSize:bevel,bevelSegments:3,curveSegments:4})
    this.part(g,c,x,y+d/2-bevel,z,PI/2)
  }
  finish(){
    const geom=new T.BufferGeometry()
    for(const [name,items] of [['position',this.positions],['normal',this.normals],['color',this.colors]]){
      geom.setAttribute(name,new T.Float32BufferAttribute(items,3))
    }
    const m=new T.Mesh(geom,fabric)
    m.receiveShadow=true
    // Moving shadows use a separate contact decal, keeping the campus shadow cache static.
    this.add(m)
    this.positions=this.normals=this.colors=null
    for(const part of this.children)if(part instanceof Joint)part.finish()
  }
}

export class Student extends T.Group{
  constructor(){
    super()
    this.name='校园漫游'
    this.phase=0
    this.strength=0
    this.pelvis=new Joint(this,0,0,.93)
    const hip=this.pelvis
    hip.oval(denim,0,-.012,0,.175,.125,.119)
    const torso=this.torso=new Joint(hip,0,0,.032)
    torso.tube(blue,0,0,.243,.217,.177,.446,.63)
    torso.oval(blue,0,0,.452,.218,.127,.082)
    torso.tube(0x174980,0,0,.049,.182,.176,.06,.68)
    torso.oval(0x1c5597,0,-.083,.451,.164,.113,.115,.37)
    torso.oval(0x387dc1,0,-.078,.497,.158,.106,.076,.17)
    torso.tube(skin,0,.007,.53,.076,.082,.163,.97)
    torso.tube(trim,0,.006,.481,.101,.094,.047,.99)
    torso.line(0xb9cce0,.004,[0,.125,.051],[0,.132,.228],[0,.14,.432],[0,.113,.489])
    for(const s of [-1,1]){
      torso.line(navy,.022,[s*.138,-.147,.21],[s*.178,-.067,.424],[s*.15,.017,.503],[s*.14,.101,.455],[s*.174,.095,.271],[s*.186,-.056,.154])
      torso.line(0xe8d9ba,.005,[s*.054,.107,.474],[s*.054,.138,.385],[s*.044,.143,.337])
    }
    torso.oval(trim,-.096,.124,.377,.028,.008,.028)
    torso.oval(blue,-.096,.132,.377,.02,.004,.02)
    torso.line(navy,.012,[-.046,-.18,.401],[-.038,-.178,.483],[.038,-.178,.483],[.046,-.18,.401])
    torso.pack(navy,0,-.168,.234,.29,.147,.399,.058)
    torso.pack(red,0,-.193,.234,.275,.145,.391,.057)
    torso.pack(0xbd502e,0,-.275,.15,.244,.06,.147,.039)
    torso.line(0x652f29,.005,[-.124,-.299,.178],[0,-.31,.176],[.124,-.299,.178])
    torso.pack(trim,0,-.269,.327,.09,.015,.049,.008)
    torso.pack(navy,0,-.28,.328,.058,.008,.016,.006)
    torso.tube(gold,-.081,-.317,.15,.006,.009,.042)
    const head=this.head=new Joint(torso,0,.01,.575)
    head.oval(skin,0,.008,.092,.102,.106,.134)
    head.oval(skin,0,.035,.05,.091,.093,.092)
    head.oval(skin,0,.122,.059,.018,.019,.021)
    head.oval(hair,0,-.014,.139,.115,.122,.111)
    head.oval(hair,0,-.059,.075,.101,.067,.102)
    head.oval(0x38292b,.031,.061,.177,.111,.067,.049,.32,.3,-.2)
    for(let i=-3;i<=3;i++){
      const t=i/3
      head.oval(i%2?hair:0x322326,t*.078,.073-.04*t*t,.162+.027*cos(i*.8),.043,.055,.04,.06,.36,-.25)
    }
    for(const s of [-1,1]){
      head.oval(skin,s*.102,.012,.066,.019,.024,.034)
      head.oval(hair,s*.092,-.003,.124,.022,.062,.067)
      head.oval(hair,s*.042,.118,.086,.008,.005,.011)
      head.oval(hair,s*.042,.114,.108,.022,.005,.004,0,s*.08)
    }
    head.line(0xa35447,.0025,[-.022,.118,.022],[0,.121,.019],[.022,.118,.022])
    this.legs=[]
    for(const s of [-1,1]){
      const shoulder=new Joint(torso,s*.22,0,.429)
      shoulder.rotation.y=-s*.1
      shoulder.oval(blue,0,0,-.019,.078,.09,.094)
      shoulder.tube(blue,0,0,-.157,.079,.062,.276,1.06)
      shoulder.tube(trim,0,0,-.128,.083,.081,.039,1.045)
      shoulder.tube(0x174980,0,0,-.164,.079,.078,.022,1.04)
      const elbow=new Joint(shoulder,0,0,-.294)
      elbow.oval(blue,0,0,0,.065,.067,.066)
      elbow.tube(blue,0,0,-.124,.065,.047,.259,1.06)
      elbow.tube(navy,0,0,-.25,.05,.043,.045,1.08)
      elbow.oval(skin,0,.007,-.313,.041,.047,.074)
      elbow.oval(skin,-s*.028,.031,-.297,.017,.023,.043,.2)
      const thigh=new Joint(hip,s*.091,0,0)
      thigh.tube(denim,0,0,-.208,.092,.07,.413,1.16)
      thigh.oval(denim,0,-.02,-.011,.094,.106,.087)
      const knee=new Joint(thigh,0,0,-.413)
      knee.oval(denim,0,0,0,.071,.082,.074)
      knee.tube(denim,0,-.005,-.206,.073,.054,.412,1.11)
      knee.tube(navy,0,-.003,-.38,.061,.059,.059,1.08)
      const ankle=new Joint(knee,0,0,-.409)
      ankle.oval(0xeae6d8,0,.036,-.027,.067,.14,.062)
      ankle.oval(trim,0,.058,-.073,.072,.153,.033)
      ankle.oval(navy,0,-.059,-.017,.064,.044,.053)
      ankle.oval(blue,s*.058,.04,-.032,.012,.069,.018,-.2)
      for(let i=0;i<3;i++)ankle.oval(0xc4cbc9,0,.044+i*.024,.027-i*.006,.047,.006,.006)
      this.legs.push({s,shoulder,elbow,thigh,knee,ankle})
    }
    hip.finish()
    const helmet=this.helmet=new Joint(head)
    helmet.oval(0xf5ede2,0,-.009,.17,.152,.173,.143)
    helmet.oval(navy,0,-.012,.135,.155,.176,.053)
    helmet.oval(gold,0,-.012,.162,.154,.178,.023)
    helmet.oval(0x394858,0,.136,.161,.145,.085,.017,-.09)
    for(const s of [-1,1]){
      helmet.oval(navy,s*.119,0,.076,.027,.061,.055)
      helmet.line(navy,.008,[s*.128,.04,.1],[s*.093,.061,.002],[0,.062,-.046])
    }
    helmet.finish()
    helmet.visible=false
    const canvas=document.createElement('canvas')
    canvas.width=canvas.height=128
    const ctx=canvas.getContext('2d'),gradient=ctx.createRadialGradient(64,64,2,64,64,63)
    gradient.addColorStop(0,'#050709c9');gradient.addColorStop(.5,'#0507096b');gradient.addColorStop(1,'#05070900')
    ctx.fillStyle=gradient;ctx.fillRect(0,0,128,128)
    this.shade=new T.Mesh(new T.PlaneGeometry(1.12,.94),new T.MeshBasicMaterial({map:new T.CanvasTexture(canvas),transparent:true,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-2}))
    this.shade.position.z=.031
    this.add(this.shade)
    this.update(0,1,0)
  }
  seated(steer,lean){
    this.helmet.visible=true
    this.strength=0
    this.pelvis.position.set(0,-.212,.841)
    this.pelvis.rotation.set(0,lean,0)
    this.torso.rotation.set(-.16,0,-.11*steer)
    this.head.rotation.set(.14,0,-.16*steer)
    for(const {s,shoulder,elbow,thigh,knee,ankle} of this.legs){
      thigh.rotation.set(1.18,-s*.16,0)
      knee.rotation.x=-1.04
      ankle.rotation.x=-.14
      shoulder.rotation.x=.9-.23*s*steer
      elbow.rotation.x=.76+.31*s*steer
    }
  }
  update(distance,dt,speed){
    this.helmet.visible=false
    this.pelvis.position.y=0
    this.pelvis.rotation.y=0
    const running=T.MathUtils.smoothstep(speed,2.3,4)
    const stride=1.48+.97*running
    this.phase=(this.phase+TAU*distance/stride)%TAU
    const p=this.phase
    this.strength=T.MathUtils.damp(this.strength,Math.min(1,speed/.84),15,dt)
    if(this.strength<.002)this.strength=0
    const f=this.strength,sway=sin(p)*f
    this.pelvis.position.z=.921+(.027+.032*running)*f*(-cos(2*p)-.22)
    this.pelvis.rotation.z=sway*.119
    this.torso.rotation.z=-sway*(.22+.12*running)
    this.torso.rotation.x=-.048-f*(.043+.17*running)
    this.head.rotation.x=-this.torso.rotation.x*.78
    this.head.rotation.z=sway*.082
    for(const {s,shoulder,elbow,thigh,knee,ankle} of this.legs){
      const phase=p+(s>0?0:PI),step=sin(phase)
      const lift=Math.max(0,cos(phase))
      thigh.rotation.y=0
      thigh.rotation.x=f*((.46+.28*running)*step+.17*lift)
      knee.rotation.x=-.046-f*(.11+(.57+.68*running)*lift*lift)
      ankle.rotation.x=-(thigh.rotation.x+knee.rotation.x)*.87-.23*lift*f
      shoulder.rotation.x=-step*(.39+.37*running)*f-.079
      elbow.rotation.x=.2+f*(.22+.8*running-.144*step)
    }
  }
}
