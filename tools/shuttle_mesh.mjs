import * as T from '../web/vendor/three.module.js'
import {shuttle} from '../web/shuttle.js'
import {gzipSync} from 'node:zlib'
import {writeFileSync} from 'node:fs'

// Preserve Three.js world coordinates, vertex color and UV layout for the local Blender scene.
const rows=[],p=new T.Vector3(),tint=new T.Color()
for(const train of [true,false]){
  const model=shuttle(train)
  model.position.set(train?-1.36:1.36,train?.4:-.19,0)
  model.updateMatrixWorld(true)
  model.traverse(m=>{
    if(!m.isMesh)return
    const g=m.geometry,attr=g.attributes,vertices=[],faces=[],colors=[],uv=[]
    const map=new Map()
    for(let i=0;i<(g.index?.count||attr.position.count);i+=3){
      const face=[]
      for(let j=i;j<i+3;j++){
        const q=g.index?g.index.getX(j):j
        p.fromBufferAttribute(attr.position,q).applyMatrix4(m.matrixWorld)
        const pt=p.toArray().map(v=>Math.round(v*1e6)/1e6)
        const key=pt.join(' ')
        if(!map.has(key)){map.set(key,vertices.length);vertices.push(pt)}
        face.push(map.get(key))
        if(attr.uv)uv.push([attr.uv.getX(q),attr.uv.getY(q)])
        if(j===i&&attr.color)colors.push(tint.fromBufferAttribute(attr.color,q).getHexString())
      }
      faces.push(face)
    }
    rows.push({model:model.name,name:m.name||m.parent.name||'车身',vertices,faces,colors,uv,graphic:m.userData.graphic,glass:m.userData.glass})
  })
}
writeFileSync('output/小白龙网格.json.gz',gzipSync(JSON.stringify(rows)))
console.log(rows.length,'meshes',rows.reduce((n,r)=>n+r.faces.length,0),'triangles')
