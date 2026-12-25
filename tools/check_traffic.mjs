import {readFileSync,writeFileSync} from 'node:fs'
import {gunzipSync} from 'node:zlib'
import {campusPaths,footPaths} from '../web/routes.js'
import {Surface} from '../web/walk.js'
import {Traffic} from '../web/traffic.js'
import {ShuttleTrip} from '../web/shuttle_trip.js'

function testStop(code,nav){
  // Exercise the production simulation without constructing any WebGL objects.
  const w={active:true,pos:[9000,9000],engine:{code,surface:nav,scene:{add(){}},climate:{motion:{matches:false}}}}
  const sim=w.traffic=new Traffic(w)
  w.trip=new ShuttleTrip(w)
  sim.prepare()
  const [front,back]=sim.buses
  w.trip.bus=front
  w.trip.stopped=true
  front.d=7
  back.d=front.route.length-42
  const gap=()=>front.route.length+front.d-back.d
  const prev=globalThis.document
  globalThis.document={querySelector:()=>null}
  try{
    for(let t=100;t<=20000;t+=100)sim.tick(t)
    const parked=gap()
    if(Math.abs(parked-8.9)>.001)throw Error('queue gap '+parked)
    const start=back.d
    w.trip.bus=null
    for(let t=20100;t<=26000;t+=100)sim.tick(t)
    if(back.d-start<27||gap()<8.89)throw Error('queue failed to resume')
    return {stoppedGap:+parked.toFixed(2),resumed:+(back.d-start).toFixed(2)}
  }finally{
    globalThis.document=prev
  }
}

const result={}
for(const code of ['mx','yx']){
  const nav=new Surface(gunzipSync(readFileSync('generated/'+code+'-nav.bin.gz')))
  const paths=campusPaths(code),report=[]
  for(const [i,path] of paths.entries()){
    const probes=[],bus=i===0||code==='mx'
    const length=bus?2.51:.73,width=bus?.96:.28
    for(let d=0;d<path.length;d+=.16){
      const {x,y,a}=path.orient(d)
      let fail=false
      for(const l of [-length,0,length])for(const w of [-width,0,width]){
        const h=nav.heightAt(x+Math.sin(a)*l+w*Math.cos(a),y+Math.cos(a)*l-w*Math.sin(a))
        if(!Number.isFinite(h)||Math.abs(h-.08)>.2)fail=true
      }
      if(fail)probes.push([d,x,y])
    }
    const marks=probes.filter((_,j)=>j%55===0).map(p=>p.map(i=>+i.toFixed(1)))
    const row={route:i,meters:+path.length.toFixed(1),blocked:probes.length,marks}
    report.push(row)
    console.log(code,JSON.stringify(row).slice(0,800))
    if(probes.length)process.exitCode=1
  }
  for(const [i,[x,y,u,v]] of footPaths(code).entries()){
    const n=Math.ceil(Math.hypot(u-x,v-y)/.12)
    let longest=0,segment=0,range=[0,0]
    for(let j=0;j<=n;j++){
      const h=nav.heightAt(x+(u-x)*j/n,y+(v-y)*j/n)
      if(!Number.isFinite(h))segment=0
      else if(++segment>longest){
        longest=segment;range=[(j-segment+1)/n,j/n]
      }
    }
    report.push({pedestrian:i,meters:+(longest*.12).toFixed(1),range})
    console.log(code,i,(longest*.12).toFixed(1),range.map(t=>[+(x+(u-x)*t).toFixed(1),+(y+(v-y)*t).toFixed(1)]))
  }
  const queue=testStop(code,nav)
  console.log(code,'queue',queue)
  report.push({queue})
  result[code]=report
}
writeFileSync('output/导览校核/场景交通.json',JSON.stringify(result,null,2))
