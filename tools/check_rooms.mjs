import {readFileSync,writeFileSync} from 'node:fs'
import {RoomSurface,doors} from '../web/interior.js'
import {Surface} from '../web/walk.js'
import {gunzipSync} from 'node:zlib'
const rooms=JSON.parse(readFileSync('web/rooms.json','utf8'))
const summary={}
for(const [name,q] of Object.entries(rooms)){
  const s=new RoomSurface(q)
  const actions=q.actions.map(a=>({mode:a[1],title:a[5],distance:Infinity}))
  const [x0,y0]=q.start,first=[x0,y0,s.heightAt(x0,y0),0]
  const path=[first],seen=new Set(),cell=.109
  for(let i=0;i<path.length;i++){
    const [x,y,z,f]=path[i]
    if(!Number.isFinite(z))throw Error(name+' blocked arrival')
    for(let j=0;j<actions.length;j++){
      const [level,mode,u,v]=q.actions[j]
      if(level!==f)continue
      actions[j].distance=Math.min(actions[j].distance,Math.hypot(x-u,y-v))
    }
    for(const [dx,dy] of [[0,cell],[0,-cell],[cell,0],[-cell,0]]){
      const u=x+dx,v=y+dy
      s.floor=f
      const h=s.heightAt(u,v)
      if(!Number.isFinite(h)||Math.abs(h-z)>.39)continue
      s.track([u,v,h])
      const key=Math.round(u/cell)+Math.round(v/cell)*512+s.floor*512*512
      if(!seen.has(key)){seen.add(key);path.push([u,v,h,s.floor])}
    }
  }
  const blocked=actions.filter((a,i)=>a.distance>q.actions[i][4])
  const record=summary[name]={n:path.length,actions:actions.length,blocked}
  console.log(name,record)
  if(blocked.length)process.exitCode=1
}
for(const code of ['mx','yx']){
  const nav=new Surface(gunzipSync(readFileSync('generated/'+code+'-nav.bin.gz')))
  for(const [k,[type,[x,y]]] of Object.entries(doors[code])){
    const p=nav.nearest(x,y)
    const delta=Math.hypot(x-p[0],y-p[1])
    console.log(code,k,delta.toFixed(2))
    if(delta>13.4)process.exitCode=1
  }
}
writeFileSync('output/导览校核/室内通行.json',JSON.stringify(summary,null,2))
