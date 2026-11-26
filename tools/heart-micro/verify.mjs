import {NodeIO} from '@gltf-transform/core';
import {EXTMeshoptCompression, KHRMeshQuantization, KHRMaterialsClearcoat} from '@gltf-transform/extensions';
import {getBounds} from '@gltf-transform/functions';
import {MeshoptDecoder} from 'meshoptimizer';
import fs from 'fs';
import path from 'path';

const root = path.resolve(process.argv[2]);
const subjects = {
  heartwall: {parent: 'heart', drills: {'cardiac-muscle-cell': 'myocyte'}},
  myocyte: {parent: 'heartwall', drills: {myofibril: 'sarcomere'}},
  sarcomere: {parent: 'myocyte', drills: {}},
};
const need = {
  heartwall: ['fibrous-pericardium', 'parietal-serous-pericardium', 'pericardial-cavity', 'epicardium', 'epicardial-fat', 'coronary-artery', 'coronary-vein', 'myocardium', 'cardiac-muscle-cell', 'endocardium', 'purkinje-fibres'],
  myocyte: ['myofibril', 'mitochondria', 'sarcolemma', 't-tubules', 'sarcoplasmic-reticulum', 'nucleus-1', 'intercalated-disc-a', 'gap-junctions-a', 'desmosomes-a', 'neighbour-cell-a'],
  sarcomere: ['z-disc-left', 'z-disc-right', 'actin', 'tropomyosin', 'troponin', 'thick-filaments', 'myosin-heads', 'titin', 'm-line', 'a-band', 'i-band', 'h-zone'],
};
await MeshoptDecoder.ready;
const io = new NodeIO().registerExtensions([EXTMeshoptCompression, KHRMeshQuantization, KHRMaterialsClearcoat]).registerDependencies({'meshopt.decoder': MeshoptDecoder});
const ATTR = 'Procedural model by Anatomica, based on OpenStax Anatomy and Physiology 2e (CC BY 4.0)';
let fail = 0;
for (const [sub, cfg] of Object.entries(subjects)) {
  const errs = [];
  const gp = `${root}/app/public/models/${sub}.glb`;
  const man = JSON.parse(fs.readFileSync(`${root}/app/public/models/${sub}.manifest.json`, 'utf8'));
  const doc = await io.read(gp);
  const meshNodes = doc.getRoot().listNodes().filter(n => n.getMesh());
  const names = meshNodes.map(n => n.getName());
  if (new Set(names).size !== names.length) errs.push('duplicate node names');
  const meshes = man.parts.map(p => p.mesh);
  if (new Set(meshes).size !== meshes.length) errs.push('duplicate manifest mesh');
  for (const m of meshes) if (!names.includes(m)) errs.push('manifest mesh missing in glb: ' + m);
  for (const n of names) if (!meshes.includes(n)) errs.push('glb node missing in manifest: ' + n);
  const ids = man.parts.map(p => p.id);
  if (new Set(ids).size !== ids.length) errs.push('duplicate ids');
  const gids = new Set(man.groups.map(g => g.id));
  const idset = new Set(ids);
  for (const g of man.groups) if (!/^#[0-9a-fA-F]{6}$/.test(g.color)) errs.push('bad group colour ' + g.id);
  const layers = [...new Set(man.parts.map(p => p.layer))].sort((a, b) => a - b);
  layers.forEach((l, i) => { if (l !== i) errs.push('layers not contiguous'); });
  const byId = Object.fromEntries(man.parts.map(p => [p.id, p]));
  for (const p of man.parts) {
    if (!gids.has(p.group)) errs.push('bad group ' + p.id);
    if (p.parent !== null && !idset.has(p.parent)) errs.push('bad parent ' + p.id);
    if (!Array.isArray(p.center) || p.center.length !== 3 || !Array.isArray(p.explode) || p.explode.length !== 3) errs.push('bad vec ' + p.id);
    if (p.facts.length > 3) errs.push('too many facts ' + p.id);
    if (p.description) { const n = p.description.split(/(?<=[.!?])\s+/).length; if (n < 1 || n > 3) errs.push('description sentences ' + p.id); }
    const want = cfg.drills[p.id];
    if (want && p.drill !== want) errs.push(`drill of ${p.id} should be ${want}`);
    if (!want && p.drill) errs.push('unexpected drill ' + p.id);
  }
  for (const r of need[sub]) if (!idset.has(r)) errs.push('required part missing ' + r);
  if (man.subject !== sub) errs.push('subject');
  if (man.parentLevel !== cfg.parent) errs.push('parentLevel');
  if (man.model !== `/models/${sub}.glb`) errs.push('model path');
  if (!man.scale) errs.push('scale missing');
  if (man.attribution !== ATTR) errs.push('attribution');
  if (man.units !== 'meters' || man.up !== 'y') errs.push('units/up');
  const mb = fs.statSync(gp).size / 1048576;
  if (mb > 3) errs.push('size > 3MB ' + mb.toFixed(2));
  if (meshNodes.length > 160) errs.push('too many meshes');
  const exts = doc.getRoot().listExtensionsUsed().map(e => e.extensionName);
  if (!exts.includes('EXT_meshopt_compression')) errs.push('not meshopt compressed');
  let tris = 0;
  const mn = [1e9, 1e9, 1e9], mx = [-1e9, -1e9, -1e9];
  let maxErr = 0, worst = '';
  for (const n of meshNodes) {
    for (const pr of n.getMesh().listPrimitives()) {
      tris += pr.getIndices().getCount() / 3;
      if (!pr.getAttribute('NORMAL')) errs.push('no normals ' + n.getName());
      if (!pr.getAttribute('COLOR_0')) errs.push('no vertex colour ' + n.getName());
    }
    const bb = getBounds(n);
    for (let k = 0; k < 3; k++) { mn[k] = Math.min(mn[k], bb.min[k]); mx[k] = Math.max(mx[k], bb.max[k]); }
    const p = man.parts.find(q => q.mesh === n.getName());
    if (p) for (let k = 0; k < 3; k++) { const e = Math.abs((bb.min[k] + bb.max[k]) / 2 - p.center[k]); if (e > maxErr) { maxErr = e; worst = p.id; } }
  }
  if (maxErr > 0.003) errs.push(`centre error ${maxErr.toFixed(4)} at ${worst}`);
  const size = mx.map((v, k) => v - mn[k]);
  const cx = (mx[0] + mn[0]) / 2, cz = (mx[2] + mn[2]) / 2;
  const across = Math.max(size[0], size[2]);
  if (across < 0.6 || across > 3.0) errs.push('across ' + across.toFixed(2));
  if (Math.abs(cx) > 0.03 || Math.abs(cz) > 0.03) errs.push('not centred x/z');
  if (Math.abs(mn[1]) > 0.005) errs.push('not on y=0: ' + mn[1]);
  const lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9];
  for (const n of meshNodes) {
    const bb = getBounds(n);
    const p = man.parts.find(q => q.mesh === n.getName());
    if (!p) continue;
    for (let k = 0; k < 3; k++) { lo[k] = Math.min(lo[k], bb.min[k] + p.explode[k]); hi[k] = Math.max(hi[k], bb.max[k] + p.explode[k]); }
  }
  const esize = hi.map((v, k) => v - lo[k]);
  const ratio = Math.max(...esize) / Math.max(...size);
  if (ratio > 1.6) errs.push('explode ratio ' + ratio.toFixed(2));
  if (lo[1] < -0.05) errs.push('exploded below ground ' + lo[1].toFixed(2));
  let minSep = 1e9;
  console.log(`== ${sub}: ${mb.toFixed(2)} MB, ${meshNodes.length} meshes, ${tris} tris, groups ${man.groups.length}, layers ${layers.length}`);
  console.log('   bbox size', size.map(v => +v.toFixed(3)), 'min y', +mn[1].toFixed(4), 'explode extent', esize.map(v => +v.toFixed(2)), 'ratio', ratio.toFixed(2), 'centre err', maxErr.toFixed(5));
  console.log('   parts:', man.parts.map(p => p.id + (p.drill ? '>' + p.drill : '')).join(', '));
  console.log('   extensions:', exts.join(','));
  console.log(errs.length ? '   ERRORS:\n    ' + errs.join('\n    ') : '   OK');
  fail += errs.length;
}
process.exit(fail ? 1 : 0);
