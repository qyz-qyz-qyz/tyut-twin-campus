import * as T from './vendor/three.module.js'
import {Joint} from './student.js'

const pi=Math.PI,blue=0x373f98,navy=0x232961,rim=0x6e76c1,paint=0xf6f5ef,ink=0x182333
const tyre=0x262b31,steel=0x9baab3,alum=0xdee3e4,brass=0xe6b65a
const opt={metalness:.16,roughness:.43,vertexColors:true}
const bodyMat=new T.MeshStandardMaterial(opt)
const windowMat=new T.MeshStandardMaterial({color:0x556e82,metalness:.17,roughness:.21,transparent:true,opacity:.41,depthWrite:false,side:T.DoubleSide})
const wheelMat=new T.MeshStandardMaterial({vertexColors:true,roughness:.65})
let seal
const decals=new Map()
function logo(root,name,w,h,x,y,z,a=0){
  const plane=new T.PlaneGeometry(w,h)
  const mesh=new T.Mesh(plane,new T.MeshBasicMaterial({transparent:true,alphaTest:.12,side:T.FrontSide}))
  mesh.position.set(x,y,z)
  mesh.rotation.order='ZXY';mesh.rotation.set(pi/2,0,a)
  mesh.name='标识 · '+name
  mesh.userData.graphic=name
  root.add(mesh)
  if(typeof document==='undefined')return
  if(!decals.has(name)){
    const canvas=document.createElement('canvas')
    canvas.width=name==='侧面校名'?1024:512
    canvas.height=name==='侧面校名'?160:512
    const ctx=canvas.getContext('2d')
    ctx.textAlign='center';ctx.textBaseline='middle'
    ctx.fillStyle='#232961'
    if(name==='侧面校名'){
      ctx.font='bold 108px "Microsoft YaHei",sans-serif'
      ctx.fillText('太原理工大学',512,80,990)
    }else{
      if(name==='车头'){
        for(const [i,ch] of [...'TYUT'].entries()){
          const th=(i-1.5)*.235
          ctx.save();ctx.translate(256,256);ctx.rotate(th)
          ctx.font='bold 71px Georgia';ctx.fillText(ch,0,-180);ctx.restore()
        }
      }
      if(name==='门徽'){ctx.fillStyle='#343d83';ctx.fillRect(0,0,512,512)}
    }
    const map=new T.CanvasTexture(canvas)
    map.colorSpace=T.SRGBColorSpace;map.anisotropy=8
    decals.set(name,map)
    if(name!=='侧面校名'){
      seal??=new T.TextureLoader().loadAsync('./views/seal.png')
      seal.then(tex=>{
        const d=name==='门徽'?436:name==='车头'?201:510
        if(name==='门徽')ctx.filter='brightness(0) invert(1)'
        ctx.drawImage(tex.image,256-d/2,256-d/2,d,d)
        map.needsUpdate=true
      })
    }
  }
  mesh.material.map=decals.get(name)
}

function disc(j,c,x,y,z,r,depth){
  j.part(new T.CylinderGeometry(r,r,depth,36),c,x,y,z)
}
function bumper(j,c,x,y,z,w,d,h,b=.04){
  j.pack(c,x,y,z,w,d,h,Math.min(b,w*.39,h*.39))
}
function windowPane(root,x,y,z,w,d,h,rx=0){
  const m=new T.Mesh(new T.BoxGeometry(w,d,h),windowMat)
  m.position.set(x,y,z);m.rotation.x=rx
  m.name='茶色玻璃';m.userData.glass=true
  root.add(m)
}
function roadWheel(root,x,y,z){
  const a=new Joint(root,x,y,z),s=Math.sign(x)
  a.name='轮毂'
  a.part(new T.TorusGeometry(.249,.079,12,36),tyre,0,0,0,0,pi/2)
  a.tube(tyre,0,0,0,.228,.228,.132,1,0,pi/2)
  a.tube(ink,.073*s,0,0,.19,.19,.017,1,0,pi/2)
  a.part(new T.TorusGeometry(.192,.01,6,40),alum,.088*s,0,0,0,pi/2)
  for(let j=0;j<14;j++){
    const v=j*pi/7
    a.box(alum,s*.09,.115*Math.sin(v),.115*Math.cos(v),.018,.016,.15,-v)
  }
  a.tube(steel,.091*s,0,0,.06,.06,.036,1,0,pi/2)
  a.tube(blue,.113*s,0,0,.045,.045,.014,1,0,pi/2)
  a.finish()
  a.children[0].material=wheelMat
  return a
}
function arch(a,s,y){
  const pts=[]
  for(let j=0;j<=17;j++){
    const t=pi*j/17
    pts.push([s*.812,y+.384*Math.cos(t),.344+.397*Math.sin(t)])
  }
  a.line(blue,.045,...pts)
}
function driver(a,mid){
  const x=-.379,y=mid
  a.oval(0x243d5b,x,y,1.157,.193,.142,.281)
  a.oval(0xe5ac83,x,y+.022,1.53,.112,.116,.148)
  a.oval(0x29303e,x,y-.006,1.607,.125,.135,.083)
  a.tube(0x303a4d,x,y,1.65,.12,.128,.057)
  a.oval(0x222c44,x,y+.105,1.629,.138,.087,.017)
  a.part(new T.TorusGeometry(.164,.019,6,24),0x552d26,x,y+.314,1.187,.58)
  a.line(ink,.037,[x,y+.397,.916],[x,y+.314,1.187])
  for(const s of [-1,1]){
    a.line(0x2b4665,.058,[x+s*.169,y,1.312],[x+s*.21,y+.121,1.146],[x+s*.159,y+.278,1.21])
    a.oval(0xe5ac83,x+s*.159,y+.302,1.192,.049,.058,.054)
  }
}
function head(a,root){
  // The two-tone boiler, flared stack and front rail follow the university logistics department photographs.
  bumper(a,paint,0,1.718,.684,1.58,1.071,.785,.124)
  disc(a,paint,0,1.783,.912,.405,1.053)
  disc(a,navy,0,2.326,.912,.434,.062)
  disc(a,paint,0,2.368,.912,.389,.042)
  disc(a,alum,0,2.399,.912,.365,.029)
  disc(a,paint,0,2.422,.912,.348,.021)
  for(let i=-4;i<=4;i++){
    const x=i*.068
    if(!i)continue
    a.box(alum,x,2.438,.898,.014,.016,.18)
  }
  logo(root,'车头',.715,.715,0,2.454,.912,pi)
  for(const y of [1.535,1.612]){
    disc(a,blue,0,y,.912,.432,.077)
  }
  disc(a,rim,0,1.579,.912,.436,.061)
  a.tube(paint,0,1.979,1.422,.074,.132,.264)
  a.tube(blue,0,1.979,1.626,.076,.075,.164)
  a.tube(paint,0,1.979,1.811,.117,.076,.217)
  a.tube(navy,0,1.979,1.925,.119,.119,.019)
  a.tube(paint,0,1.378,1.422,.076,.116,.23)
  a.tube(blue,0,1.378,1.587,.059,.071,.106)
  a.tube(paint,0,1.378,1.693,.059,.059,.113)
  for(const s of [-1,1]){
    const x=.558*s
    disc(a,ink,x,2.206,1.036,.111,.233)
    disc(a,steel,x,2.333,1.036,.112,.037)
    disc(a,0xfff3cc,x,2.356,1.036,.089,.017)
    disc(a,ink,x,2.275,.888,.053,.062)
    disc(a,alum,x,2.314,.888,.044,.027)
    disc(a,paint,s*.652,2.204,.606,.184,.307)
    disc(a,blue,s*.652,2.373,.606,.184,.052)
    disc(a,paint,s*.652,2.406,.606,.143,.027)
    disc(a,brass,s*.652,2.425,.606,.056,.023)
    a.oval(0xf2b243,s*.779,1.722,.939,.03,.069,.031)
    a.line(steel,.014,[s*.428,1.366,1.23],[s*.428,1.416,1.267],[s*.428,1.754,1.267],[s*.428,1.787,1.23])
  }
  a.box(navy,0,2.351,.663,1.018,.097,.053)
  a.box(navy,0,2.465,.355,1.053,.084,.063)
  for(let j=-5;j<=5;j++)a.box(navy,.098*j,2.423,.513,.049,.079,.336,.32)
  for(const z of [1.199,2.047])a.box(ink,0,1.217,z,1.578,.055,.046)
  for(const s of [-1,1])a.box(ink,s*.729,1.217,1.628,.045,.051,.87)
  a.box(paint,0,1.255,1.102,1.586,.067,.26)
  windowPane(root,0,1.243,1.636,1.487,.014,.861)

  for(const s of [-1,1]){
    a.line(ink,.014,[s*.491,1.27,1.279],[s*.204,1.282,1.335],[s*.097,1.286,1.344])
    a.tube(brass,s*.752,1.276,2.011,.025,.039,.077)
  }
}
function roundedHead(a,root){
  bumper(a,paint,0,2.018,.679,1.586,.535,.827,.182)
  for(const s of [-1,1]){
    a.line(navy,.054,[s*.748,2.23,1.034],[s*.74,2.224,1.633],[s*.653,2.174,1.922],[s*.49,2.144,2.05])
    a.line(ink,.027,[s*.695,2.263,1.035],[s*.692,2.253,1.618],[s*.613,2.187,1.889],[s*.459,2.162,2.036])
  }
  windowPane(root,0,2.211,1.555,1.397,.023,1.046,.099)
  bumper(a,navy,0,2.244,1.064,1.476,.131,.062,.022)
  bumper(a,ink,0,2.16,2.077,1.153,.172,.139,.063)
  logo(root,'校徽',.275,.275,0,2.325,.798,pi)
  for(const s of [-1,1]){
    bumper(a,blue,s*.565,2.262,.812,.475,.146,.309,.113)
    disc(a,steel,s*.557,2.354,.81,.101,.032)
    disc(a,0xffecbe,s*.557,2.379,.81,.08,.026)
    disc(a,ink,s*.64,2.303,.495,.078,.054)
    disc(a,alum,s*.64,2.336,.495,.061,.025)
    a.line(ink,.019,[s*.614,2.331,1.123],[s*.232,2.342,1.258],[s*.132,2.349,1.29])
    a.line(ink,.014,[s*.087,2.349,1.311],[s*.393,2.349,1.218])
  }
}

export function shuttle(train=true){
  const root=new T.Group(),a=new Joint(root)
  root.name=train?'小白龙 · 火车头款':'小白龙 · 圆头款'
  const nose=train?1.205:2.108,back=-2.294,mid=(back+nose)*.5,length=nose-back
  const wheelY=train?[1.184,-1.662]:[1.468,-1.64]
  bumper(a,ink,0,-.152,.397,1.382,4.312,.181,.067)
  bumper(a,paint,0,mid,.742,1.596,length,.776,.096)
  bumper(a,paint,0,mid,2.106,1.719,length+.148,.106,.049)
  bumper(a,blue,0,mid,2.165,1.741,length+.164,.052,.024)
  a.box(0xb2b7c1,0,mid,.502,1.614,length,.068)
  for(const s of [-1,1]){
    const panel=nose-.456
    const rows=train?5:6
    const door=length/rows
    for(let j=0;j<rows;j++){
      const y=nose-(j+.5)*door
      a.box(0xaaaeb0,.799*s,y,.854,.019,door-.012,.626)
      a.box(!train&&j>0?blue:paint,.813*s,y,.857,.021,door-.031,.597)
      for(const leg of [-1,1]){
        a.box(ink,s*.798,y+leg*(door-.117)/2,1.611,.041,.033,.924)
        a.box(ink,s*.798,y,1.61+leg*.448,.039,door-.077,.035)
      }
      a.box(paint,s*.803,y-door*.5,1.587,.043,.084,.971)
      a.box(ink,s*.832,y-.212,1.078,.043,.136,.045)
      a.box(steel,s*.844,y-.212,1.098,.034,.14,.014)

      windowPane(root,s*.817,y,1.609,.012,door-.13,.818)
    }
    a.box(paint,.798*s,nose,1.619,.096,.069,1.047)
    a.box(paint,.796*s,back,1.625,.083,.092,1.042)
    a.line(ink,.017,[s*.8,nose-.02,1.977],[s*.957,nose+.033,1.947],[s*.983,nose+.059,1.717])
    bumper(a,ink,s*.984,nose+.069,1.688,.142,.088,.291,.044)
    bumper(a,steel,s*.984,nose+.014,1.688,.106,.027,.248,.032)
    a.box(alum,s*.822,mid,.434,.122,length-.057,.053)
    a.box(blue,s*.832,mid,.477,.028,length-.092,.033)
    logo(root,'门徽',.407,.407,.832*s,panel,.826,s*pi/2)
    if(train)logo(root,'侧面校名',1.213,.176,.84*s,mid-.262,.842,s*pi/2)
    for(const y of wheelY)arch(a,s,y)
    a.box(blue,s*.72,back-.025,.822,.107,.055,.435)
    bumper(a,0xc83930,.719*s,back-.062,.873,.101,.056,.237,.038)
    bumper(a,0xffcb62,.719*s,back-.062,.677,.101,.06,.099,.022)
  }
  driver(a,nose-.397)
  for(let i=0;i<4;i++){
    const y=nose-.683-i*.731
    a.box(0x4a5462,0,y,1.103,1.411,.103,.518,-.12)
    a.box(0x374c65,0,y+.217,.936,1.41,.469,.109)
    a.line(steel,.018,[-.659,y,1.311],[-.617,y,1.403],[.617,y,1.403],[.659,y,1.311])
  }
  for(const s of [-1,1]){
    a.box(paint,.721*s,back,1.605,.135,.073,1.016)
    a.box(paint,0,back,1.606+s*.449,1.456,.093,.118)
    a.box(ink,0,back-.029,1.606+s*.391,1.348,.064,.04)
    a.box(ink,s*.646,back-.029,1.605,.04,.083,.803)
  }
  windowPane(root,0,back-.033,1.609,1.293,.019,.751)
  bumper(a,blue,0,back-.081,.474,1.534,.079,.089,.039)
  logo(root,'侧面校名',1.046,.154,0,back-.093,.931)
  logo(root,'校徽',.244,.244,0,back-.092,.706)
  if(train)head(a,root)
  else roundedHead(a,root)
  a.finish()
  a.children[0].material=bodyMat
  root.wheels=[]
  for(const s of [-1,1])for(const y of wheelY)root.wheels.push(roadWheel(root,s*.735,y,.329))
  return root
}
