import {NodeIO} from '@gltf-transform/core';
import {EXTMeshoptCompression,KHRMeshQuantization} from '@gltf-transform/extensions';
import {getBounds} from '@gltf-transform/functions';
import {MeshoptDecoder} from 'meshoptimizer';
import fs from 'fs';
import path from 'path';
const root=path.resolve(process.argv[2]);
const LEVELS=['head','eye','brain','heart'];
const LEVEL_IDS=['head','eye','retina','rod','brain','cortex','neuron','synapse','heart','heartwall','myocyte','sarcomere'];
const ATTR='BodyParts3D, (c) The Database Center for Life Science, licensed under CC BY 4.0 (originally CC BY-SA 2.1 Japan)';
await MeshoptDecoder.ready;
const io=new NodeIO().registerExtensions([EXTMeshoptCompression,KHRMeshQuantization]).registerDependencies({'meshopt.decoder':MeshoptDecoder});
let bad=0;
for(const lv of LEVELS){
  const errs=[];
  const glbPath=root+'/app/public/models/'+lv+'.glb';
  const man=JSON.parse(fs.readFileSync(root+'/app/public/models/'+lv+'.manifest.json','utf8'));
  const size=fs.statSync(glbPath).size;
  const doc=await io.read(glbPath);
  const meshNodes=doc.getRoot().listNodes().filter(n=>n.getMesh());
  const names=meshNodes.map(n=>n.getName());
  if(new Set(names).size!==names.length)errs.push('duplicate node names');
  const mset=new Set(man.parts.filter(p=>p.mesh).map(p=>p.mesh));
  const nset=new Set(names);
  for(const n of nset)if(!mset.has(n))errs.push('glb mesh not in manifest '+n);
  for(const n of mset)if(!nset.has(n))errs.push('manifest mesh not in glb '+n);
  if(man.subject!==lv)errs.push('subject '+man.subject);
  if(!man.parentLevel)errs.push('no parentLevel');
  if(!man.scale)errs.push('no scale');
  if(man.units!=='meters'||man.up!=='y')errs.push('units/up');
  if(man.attribution!==ATTR)errs.push('attribution');
  if(man.model!=='/models/'+lv+'.glb')errs.push('model path');
  const gids=new Set(man.groups.map(g=>g.id));
  const ids=new Set(),pids=new Set(man.parts.map(p=>p.id));
  let drills=0;
  for(const g of man.groups)if(!/^#[0-9A-Fa-f]{6}$/.test(g.color))errs.push('bad color '+g.id);
  for(const p of man.parts){
    if(ids.has(p.id))errs.push('dup id '+p.id);ids.add(p.id);
    if(!gids.has(p.group))errs.push('bad group '+p.id);
    if(p.parent&&!pids.has(p.parent))errs.push('bad parent '+p.id);
    if(p.drill!==undefined){drills++;if(!LEVEL_IDS.includes(p.drill))errs.push('bad drill '+p.id+' '+p.drill)}
    if(p.center?.length!==3||p.explode?.length!==3||p.explode.some(x=>!Number.isFinite(x)))errs.push('bad vec '+p.id);
    if(!Number.isInteger(p.layer))errs.push('bad layer '+p.id);
    if(!Array.isArray(p.facts))errs.push('facts '+p.id);
  }
  const mn=[1e9,1e9,1e9],mx=[-1e9,-1e9,-1e9];
  let maxCErr=0,tris=0;
  const byMesh=new Map(man.parts.map(p=>[p.mesh,p]));
  for(const n of meshNodes){
    const b=getBounds(n);
    for(let k=0;k<3;k++){mn[k]=Math.min(mn[k],b.min[k]);mx[k]=Math.max(mx[k],b.max[k])}
    const p=byMesh.get(n.getName());
    if(p)for(let k=0;k<3;k++)maxCErr=Math.max(maxCErr,Math.abs((b.min[k]+b.max[k])/2-p.center[k]));
    for(const prim of n.getMesh().listPrimitives()){tris+=prim.getIndices().getCount()/3;if(!prim.getAttribute('NORMAL'))errs.push('no normals '+n.getName())}
  }
  const dim=mx.map((x,k)=>x-mn[k]);
  const maxDim=Math.max(...dim);
  if(maxDim<0.6||maxDim>3)errs.push('bbox max dim '+maxDim.toFixed(2)+' outside 0.6..3');
  if(Math.abs((mn[0]+mx[0])/2)>0.02||Math.abs((mn[2]+mx[2])/2)>0.02)errs.push('not centred on x/z');
  if(Math.abs(mn[1])>0.01)errs.push('min y not 0: '+mn[1]);
  if(size>4*1048576)errs.push('size > 4MB');
  if(meshNodes.length>160)errs.push('mesh count > 160');
  if(maxCErr>0.01)errs.push('center error '+maxCErr);
  let lo=[1e9,1e9,1e9],hi=[-1e9,-1e9,-1e9];
  for(const p of man.parts)for(let k=0;k<3;k++){lo[k]=Math.min(lo[k],p.center[k]+p.explode[k]);hi[k]=Math.max(hi[k],p.center[k]+p.explode[k])}
  const exExt=hi.map((h,k)=>h-lo[k]);
  const maxEx=Math.max(...exExt);
  if(maxEx>1.5*maxDim)errs.push('explode extent '+maxEx.toFixed(2)+' > 1.5x bbox');
  const minEx=Math.max(...man.parts.map(p=>Math.hypot(...p.explode)));
  console.log(`${lv}: ${(size/1048576).toFixed(2)} MB, ${meshNodes.length} meshes, ${Math.round(tris)} tris, drill parts ${drills}, bbox ${dim.map(x=>x.toFixed(2)).join('x')}, center err ${maxCErr.toFixed(4)}, explode centre extent ${exExt.map(x=>x.toFixed(2)).join('x')}, max explode ${minEx.toFixed(2)}`);
  console.log(errs.length?'  ERRORS: '+errs.join('; '):'  OK');
  bad+=errs.length;
}
const body=JSON.parse(fs.readFileSync(root+'/app/public/models/body.manifest.json','utf8'));
const orig=JSON.parse(fs.readFileSync(root+'/tools/levels-bp3d/work/body.manifest.orig.json','utf8'));
let bodyErr=[];
if(body.parts.length!==orig.parts.length)bodyErr.push('part count changed');
for(let i=0;i<orig.parts.length;i++){
  const a={...orig.parts[i]},b={...body.parts[i]};
  delete a.drill;const bd=b.drill;delete b.drill;
  if(JSON.stringify(a)!==JSON.stringify(b))bodyErr.push('changed '+a.id);
  if(bd!==undefined&&!LEVEL_IDS.includes(bd))bodyErr.push('bad drill '+a.id);
}
const bx={...body},ox={...orig};delete bx.parts;delete ox.parts;
if(JSON.stringify(bx)!==JSON.stringify(ox))bodyErr.push('top-level changed');
console.log('body: drill head',body.parts.filter(p=>p.drill==='head').length,'heart',body.parts.filter(p=>p.drill==='heart').length,bodyErr.length?'ERRORS '+bodyErr.slice(0,5).join('; '):'only drill keys added: OK');
bad+=bodyErr.length;
process.exit(bad?1:0);
