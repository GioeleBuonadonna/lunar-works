// SPDX-License-Identifier: MIT
import {createOpenSCAD} from 'openscad-wasm'
import fs from 'node:fs'
import assert from 'node:assert/strict'
const tool=process.argv[2]
const read=file=>fs.readFileSync(tool+'/'+file,'utf8')
const rows=['13,"[40,26,23]",19926.52','7,"[8,24,12]",1785.6','12,"[93.5,20,23]",9368.6']
assert.equal(rows.length,3)
for(const row of rows){
 const id='LWC-'+row.split(',')[0].padStart(6,'0')
 const rev=id.endsWith('12')?'03':'02'
 const scad=read(id+'-R'+rev+'.scad')
 const engine=await createOpenSCAD()
 const stl=await engine.renderToStl(scad)
 const points=stl.split('\n').filter(l=>l.trim().startsWith('vertex ')).map(l=>l.trim().split(/\s+/).slice(1).map(Number))
 assert(points.length>0&&points.length%3===0)
 let volume=0
 for(let i=0;i<points.length;i+=3){
  const [[a,b,c],[d,e,f],[g,h,j]]=points.slice(i,i+3)
  volume+=(a*(e*j-f*h)-b*(d*j-f*g)+c*(d*h-e*g))/6
 }
 const expected=JSON.parse(row.split('"')[1])
 expected.forEach((v,i)=>{
  const coords=points.map(p=>p[i])
  assert(Math.abs(Math.max(...coords)-Math.min(...coords)-v)<0.001)
 })
 assert(Math.abs(volume-Number(row.split(',').at(-1)))<0.01)
 console.log(id,rev,volume)
}
for(let phase=0;phase<=4;phase++){
 const m=(await createOpenSCAD()).getInstance()
 m.FS.writeFile('/hammer.scad',read('LW-001-F1C.scad'))
 assert.equal(m.callMain(['/hammer.scad','-D','phase='+phase,'-D','section='+(phase!==0),'-o','/assembly.csg']),0)
 assert(m.FS.readFile('/assembly.csg').length>0)
 console.log('CSG phase',phase)
}
