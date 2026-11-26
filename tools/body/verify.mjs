import {NodeIO} from '@gltf-transform/core';
import {EXTMeshoptCompression,KHRMeshQuantization} from '@gltf-transform/extensions';
import {getBounds} from '@gltf-transform/functions';
import {MeshoptDecoder} from 'meshoptimizer';
import fs from 'fs';
import path from 'path';
const root=path.resolve(process.argv[2]);
const glbPath=root+'/app/public/models/body.glb';
const man=JSON.parse(fs.readFileSync(root+'/app/public/models/body.manifest.json','utf8'));
await MeshoptDecoder.ready;
const io=new NodeIO().registerExtensions([EXTMeshoptCompression,KHRMeshQuantization]).registerDependencies({'meshopt.decoder':MeshoptDecoder});
const doc=await io.read(glbPath);
const nodes=doc.getRoot().listNodes();
const meshNodes=nodes.filter(n=>n.getMesh());
const names=new Map();
for(const n of meshNodes){if(names.has(n.getName()))throw new Error('dup node '+n.getName());names.set(n.getName(),n)}
let errs=[];
const ids=new Set(),meshes=new Set();
const gids=new Set(man.groups.map(g=>g.id));
const pids=new Set(man.parts.map(p=>p.id));
for(const p of man.parts){
  if(ids.has(p.id))errs.push('dup id '+p.id);ids.add(p.id);
  if(!gids.has(p.group))errs.push('bad group '+p.group+' '+p.id);
  if(p.parent&&!pids.has(p.parent))errs.push('bad parent '+p.parent);
  if(p.mesh){if(meshes.has(p.mesh))errs.push('dup mesh '+p.mesh);meshes.add(p.mesh);if(!names.has(p.mesh))errs.push('missing node '+p.mesh)}
  if(!Array.isArray(p.center)||p.center.length!==3||!Array.isArray(p.explode)||p.explode.length!==3)errs.push('bad vec '+p.id);
}
for(const n of names.keys())if(!meshes.has(n))errs.push('node not in manifest '+n);
let tris=0;const mn=[1e9,1e9,1e9],mx=[-1e9,-1e9,-1e9];
let maxCenterErr=0,worst='';
const byMesh=new Map(man.parts.filter(p=>p.mesh).map(p=>[p.mesh,p]));
for(const n of meshNodes){
  const m=n.getMesh();
  for(const prim of m.listPrimitives()){
    tris+=prim.getIndices().getCount()/3;
    if(!prim.getAttribute('NORMAL'))errs.push('no normals '+n.getName());
    if(!prim.getMaterial())errs.push('no material '+n.getName());
  }
  const bb=getBounds(n);const lo=bb.min,hi=bb.max;
  for(let k=0;k<3;k++){mn[k]=Math.min(mn[k],lo[k]);mx[k]=Math.max(mx[k],hi[k])}
  const p=byMesh.get(n.getName());
  if(p){for(let k=0;k<3;k++){const e=Math.abs((lo[k]+hi[k])/2-p.center[k]);if(e>maxCenterErr){maxCenterErr=e;worst=p.mesh}}}
}
const counts={};for(const p of man.parts){const k=p.group+(p.mesh?'':' (grouping)');counts[k]=(counts[k]||0)+1}
console.log('parts',man.parts.length,'meshes',meshNodes.length);
console.log('per group',JSON.stringify(counts));
console.log('triangles',tris);
console.log('file MB',(fs.statSync(glbPath).size/1048576).toFixed(2));
console.log('bounds min',mn.map(x=>+x.toFixed(3)),'max',mx.map(x=>+x.toFixed(3)));
console.log('max center error (m)',maxCenterErr.toFixed(5),worst);
let ex=[0,0,0],lo=[1e9,1e9,1e9],hi=[-1e9,-1e9,-1e9];
for(const p of man.parts.filter(p=>p.mesh))for(let k=0;k<3;k++){lo[k]=Math.min(lo[k],p.center[k]+p.explode[k]);hi[k]=Math.max(hi[k],p.center[k]+p.explode[k])}
console.log('exploded centre extent',hi.map((h,k)=>+(h-lo[k]).toFixed(2)),'body height',(mx[1]-mn[1]).toFixed(2));
console.log('described',man.parts.filter(p=>p.description).length,'extensions',doc.getRoot().listExtensionsUsed().map(e=>e.extensionName).join(','));
console.log(errs.length?'ERRORS:\n'+errs.slice(0,20).join('\n'):'OK: no errors');
process.exit(errs.length?1:0);
