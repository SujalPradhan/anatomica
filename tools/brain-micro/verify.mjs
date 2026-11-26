import {NodeIO} from '@gltf-transform/core';
import {EXTMeshoptCompression, KHRMeshQuantization, KHRMaterialsEmissiveStrength, KHRMaterialsClearcoat} from '@gltf-transform/extensions';
import {getBounds} from '@gltf-transform/functions';
import {MeshoptDecoder} from 'meshoptimizer';
import fs from 'fs';
import path from 'path';
import {fileURLToPath} from 'url';

const here = path.dirname(fileURLToPath(import.meta.url));
const models = path.join(here, '..', '..', 'app', 'public', 'models');
const ATTR = 'Procedural model by Anatomica, based on OpenStax Anatomy and Physiology 2e (CC BY 4.0)';
const SPEC = {
  cortex: {parent: 'brain', drills: {'pyramidal-neuron': 'neuron'}},
  neuron: {parent: 'cortex', drills: {'axon-terminal': 'synapse'}},
  synapse: {parent: 'neuron', drills: {}},
};
const LEVELS = new Set(['head', 'eye', 'retina', 'rod', 'brain', 'cortex', 'neuron', 'synapse', 'heart', 'heartwall', 'myocyte', 'sarcomere']);

async function load(glbPath) {
  const io = new NodeIO().registerExtensions([EXTMeshoptCompression, KHRMeshQuantization, KHRMaterialsEmissiveStrength, KHRMaterialsClearcoat]).registerDependencies({'meshopt.decoder': MeshoptDecoder});
  await MeshoptDecoder.ready;
  return io.read(glbPath);
}

function check(subject, man, doc, bytes) {
  const errors = [];
  const err = (m) => errors.push(m);
  const spec = SPEC[subject];
  const root = doc.getRoot();
  const nodes = root.listNodes();
  const meshNodes = nodes.filter((n) => n.getMesh());
  const names = meshNodes.map((n) => n.getName());
  if (meshNodes.length !== nodes.length) err('non-mesh nodes present');
  if (nodes.some((n) => n.listChildren().length)) err('node with children');
  if (new Set(names).size !== names.length) err('duplicate node names');
  const mp = man.parts.filter((p) => p.mesh);
  const ms = new Set(mp.map((p) => p.mesh));
  for (const m of ms) if (!names.includes(m)) err('manifest mesh not in glb: ' + m);
  for (const n of names) if (!ms.has(n)) err('glb mesh not in manifest: ' + n);
  if (man.parts.length !== mp.length) err('grouping parts present');
  const ids = man.parts.map((p) => p.id);
  if (new Set(ids).size !== ids.length) err('duplicate ids');
  const gids = man.groups.map((g) => g.id);
  if (new Set(gids).size !== gids.length) err('duplicate group ids');
  const idset = new Set(ids);
  const layers = [...new Set(man.parts.map((p) => p.layer))].sort((a, b) => a - b);
  if (layers.some((l, i) => l !== i)) err('layers not contiguous from 0: ' + layers);
  if (man.subject !== subject) err('subject mismatch');
  if (man.parentLevel !== spec.parent) err('parentLevel ' + man.parentLevel);
  if (!man.scale || man.scale.length < 10) err('scale label missing');
  if (man.attribution !== ATTR) err('attribution');
  if (man.model !== '/models/' + subject + '.glb' || man.units !== 'meters' || man.up !== 'y') err('header');
  const drills = {};
  for (const p of man.parts) {
    for (const k of ['id', 'mesh', 'name', 'group', 'parent', 'description', 'facts', 'center', 'explode', 'layer']) if (!(k in p)) err('missing ' + k + ' ' + p.id);
    if (!gids.includes(p.group)) err('bad group ' + p.id);
    if (p.parent !== null && !idset.has(p.parent)) err('bad parent ' + p.id);
    if (p.parent === p.id) err('self parent ' + p.id);
    if (p.facts.length > 3) err('facts > 3 ' + p.id);
    if (!p.description) err('no description ' + p.id);
    else {
      const sc = p.description.trim().split(/(?<=[.!?])\s+/).filter(Boolean).length;
      if (sc < 1 || sc > 3) err('sentence count ' + sc + ' ' + p.id);
    }
    if (p.drill) {
      drills[p.id] = p.drill;
      if (!LEVELS.has(p.drill)) err('bad drill level ' + p.id);
    }
  }
  if (JSON.stringify(drills) !== JSON.stringify(spec.drills)) err('drill set ' + JSON.stringify(drills));
  for (const g of man.groups) {
    if (!/^#[0-9a-fA-F]{6}$/.test(g.color)) err('group colour ' + g.id);
    if (!man.parts.some((p) => p.group === g.id)) err('empty group ' + g.id);
  }
  if (meshNodes.length > 160) err('mesh count ' + meshNodes.length);
  if (bytes > 3e6) err('size ' + bytes);
  const lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9];
  const bb = {};
  for (const n of meshNodes) {
    const b = getBounds(n);
    bb[n.getName()] = b;
    for (let i = 0; i < 3; i++) { lo[i] = Math.min(lo[i], b.min[i]); hi[i] = Math.max(hi[i], b.max[i]); }
    const prim = n.getMesh().listPrimitives();
    if (prim.length !== 1) err('primitives ' + n.getName());
    else {
      if (!prim[0].getAttribute('COLOR_0')) err('no colour ' + n.getName());
      if (!prim[0].getAttribute('NORMAL')) err('no normal ' + n.getName());
    }
  }
  const size = lo.map((l, i) => hi[i] - l);
  const ctr = lo.map((l, i) => (l + hi[i]) / 2);
  const mx = Math.max(...size);
  if (mx < 0.6 || mx > 3.0) err('bbox max dimension ' + mx);
  if (Math.abs(ctr[0]) > 0.02 || Math.abs(ctr[2]) > 0.02) err('not centred x/z ' + ctr);
  if (Math.abs(lo[1]) > 0.003) err('not on y=0: ' + lo[1]);
  let worst = 0;
  const elo = [1e9, 1e9, 1e9], ehi = [-1e9, -1e9, -1e9];
  for (const p of mp) {
    const b = bb[p.mesh];
    if (!b) continue;
    for (let i = 0; i < 3; i++) {
      const c = (b.min[i] + b.max[i]) / 2;
      worst = Math.max(worst, Math.abs(c - p.center[i]));
      elo[i] = Math.min(elo[i], b.min[i] + p.explode[i]);
      ehi[i] = Math.max(ehi[i], b.max[i] + p.explode[i]);
    }
    if (Math.hypot(...p.explode) < 0.08) {
      if (p.explode.every((v) => v === 0)) { /* allowed */ }
    }
  }
  if (worst > 5e-4) err('centre mismatch ' + worst);
  const emx = Math.max(...ehi.map((h, i) => h - elo[i]));
  if (emx / mx > 1.6) err('explode ratio ' + (emx / mx));
  const moved = mp.filter((p) => Math.hypot(...p.explode) > 0.05).length;
  if (moved < mp.length * 0.8) err('too few parts move on explode ' + moved + '/' + mp.length);
  const stats = {meshes: meshNodes.length, parts: man.parts.length, bytes, size: size.map((v) => +v.toFixed(3)), lowY: +lo[1].toFixed(4), centreErr: worst, explodeRatio: +(emx / mx).toFixed(2), layers: layers.length, groups: gids.length, drills};
  return {errors, stats};
}

async function run(subject) {
  const glb = path.join(models, subject + '.glb');
  const man = JSON.parse(fs.readFileSync(path.join(models, subject + '.manifest.json'), 'utf8'));
  const doc = await load(glb);
  const bytes = fs.statSync(glb).size;
  const exts = doc.getRoot().listExtensionsUsed().map((e) => e.extensionName);
  const r = check(subject, man, doc, bytes);
  if (!exts.includes('EXT_meshopt_compression')) r.errors.push('not meshopt compressed');
  return {r, man, doc, bytes};
}

const args = process.argv.slice(2);
let fail = 0;
if (args[0] === '--selftest') {
  const {r, man, doc, bytes} = await run('neuron');
  const bad = [
    ['unknown group', (m) => { m.parts[0].group = 'nope'; }],
    ['duplicate id', (m) => { m.parts[1].id = m.parts[0].id; }],
    ['bad parent', (m) => { m.parts[2].parent = 'ghost'; }],
    ['missing drill', (m) => { delete m.parts.find((p) => p.id === 'axon-terminal').drill; }],
    ['extra mesh', (m) => { m.parts.push({...m.parts[0], id: 'x', mesh: 'Ghost mesh'}); }],
    ['wrong center', (m) => { m.parts[3].center[0] += 0.5; }],
    ['wrong parentLevel', (m) => { m.parentLevel = 'brain'; }],
  ];
  let ok = true;
  for (const [name, mut] of bad) {
    const m = JSON.parse(JSON.stringify(man));
    mut(m);
    const res = check('neuron', m, doc, bytes);
    const caught = res.errors.length > 0;
    console.log('selftest', name, caught ? 'caught' : 'MISSED');
    if (!caught) ok = false;
  }
  const big = check('neuron', man, doc, 4e6);
  console.log('selftest oversize', big.errors.length ? 'caught' : 'MISSED');
  if (!big.errors.length) ok = false;
  console.log('selftest baseline errors', r.errors.length);
  process.exit(ok && r.errors.length === 0 ? 0 : 1);
}
for (const s of args.length ? args : ['cortex', 'neuron', 'synapse']) {
  const {r} = await run(s);
  console.log('==', s);
  console.log(JSON.stringify(r.stats));
  console.log('ERRORS', r.errors.length);
  for (const e of r.errors) console.log('  ', e);
  if (r.errors.length) fail = 1;
}
process.exit(fail);
