
# Exploded explorer

You are building a single-page web app that lets a student start at a whole system and keep zooming into its parts, level after level, until they reach the smallest meaningful building block. Example chains:

- Human body > Head > Eye > Retina > Rod cell
- Car > Engine > Cylinder > Piston and rings
- Jet engine > Combustor > Fuel injector
- Planet Earth > Crust > Rock > Mineral crystal

Every level is its own small 3D scene. Parts can be exploded apart, peeled away layer by layer, clicked for a short explanation, dragged out of the model, and, if they have an inside, entered.

## What you produce

One file, `index.html`, made from `template.html` in this skill (the full template follows at the end of this document when the skill is pasted into a chat tool). It runs from any static host with no build step and loads three.js from a CDN.

**Keep the template's code unchanged.** It already handles rendering, camera, explode, peel, selection, X-ray ghosting, pluck-by-drag, double-click, breadcrumb, fade transitions, search and the phone layout. Your job is to replace only the block between `SUBJECT DATA` and `END SUBJECT DATA`: `APP_TITLE`, `ROOT` and `LEVELS`.

If your environment insists on a framework (for example a React project in Google AI Studio), put the template's HTML, CSS and script into the project as they are (the script can live in a `useEffect` that runs once with a container element) rather than rewriting the viewer.

## Workflow

1. **Plan the chain.** Decide 3 to 6 levels from the whole down to the smallest unit the student asked for. Each level should be a real change of scale or a real "inside" (open the engine, then one cylinder, then the piston). Write the chain down first, with the real size of each level.
2. **List the parts of each level**, 4 to 20 per level. Use the names a textbook or a technical manual would use. Pick exactly one part per level (sometimes two) to lead to the next level, and set its `drill`.
3. **Model each part from shapes** (vocabulary below). Lay parts out in their real arrangement first, assembled, then give each an `explode` offset that moves it clearly away from its neighbours.
4. **Write descriptions** of one to three sentences for a student, plus up to three short facts. Only state well-established facts. If you are not sure, leave `facts` empty rather than guess.
5. **Check your work** against the checklist at the end, then output the whole `index.html`.

## Data format

```js
const APP_TITLE = 'Car explorer'
const ROOT = 'car'
const LEVELS = {
  car: {
    title: 'Car',                         // shown in the breadcrumb
    parent: null,                         // id of the level above, null for ROOT
    scale: 'About 4.5 m long',            // real size, shown as a chip
    groups: [                             // layers / systems, each with a vivid colour
      { id: 'body', name: 'Body panels', color: '#5b9bff' },
      { id: 'powertrain', name: 'Powertrain', color: '#ff7a45' },
    ],
    parts: [
      {
        id: 'engine',                     // unique slug within the level
        name: 'Engine',
        group: 'powertrain',
        layer: 0,                         // 0 = innermost; peel hides the highest layers first
        explode: [0, 0.9, 0],             // offset in scene units at full explode
        drill: 'engine',                  // optional: id of the level inside this part
        description: 'Burns fuel to turn the crankshaft.',
        facts: ['Most car engines have four strokes per cycle'],
        at: [0, 0.4, 0.9],                // optional: position of the whole part
        shapes: [ /* one or more shapes, see below */ ],
      },
    ],
  },
  engine: { title: 'Engine', parent: 'car', scale: 'About 60 cm wide', groups: [...], parts: [...] },
}
```

Optional part fields: `color` (overrides the group colour), `opacity` (0 to 1, use 0.2 to 0.4 for shells, membranes, glass and casings so the inside shows), `glow: true` (emissive, for hot, lit or energetic things).

Scene units: author every level at roughly 1 to 3 units across, sitting on or near y = 0. The true size goes in `scale`. The viewer centres each level and frames the camera automatically.

Conventions:

- y is up. For things with a front (vehicles, animals, buildings), make +x the front, so +z is the left side.
- A part's `at` moves the whole part and is where it explodes from. A shape's `at` places that shape inside its part.
- Each part has one `explode` vector. Things that should fly apart in different directions (four wheels, two doors, the corner atoms of a crystal) must be separate parts. Plain JavaScript inside the data block is fine for this, for example a helper function or `.map()` that builds the four wheels.
- Parts may overlap when assembled (a piston inside its cylinder, valves inside the head). Make the outer one see-through with `opacity`, and explode them apart.

## Shape vocabulary

Every shape accepts `at: [x,y,z]`, `rot: [degX,degY,degZ]`, `scale: n | [x,y,z]`, `color`, `opacity`, `glow`, and `metal: true` for shiny metal.

| type | fields | good for |
|---|---|---|
| `box` | `size: [w,h,d]`, `radius` | panels, chips, blocks, rooms, slabs (rounded corners) |
| `sphere` | `r`, `cut: true` opens a wedge so the inside shows | cells, planets, bulbs, shells |
| `ellipsoid` | `r: [x,y,z]` | organs, nuclei, droplets, seeds |
| `capsule` | `r`, `length` | bacteria, mitochondria, pills, fuel rods |
| `cylinder` | `r` or `rTop`/`rBottom`, `height`, `open` | shafts, pipes, pistons, columns, trunks |
| `cone` | `r`, `height` | nozzles, roofs, tips |
| `torus` | `r`, `tube`, `arc` (radians) | rings, gaskets, tyres, folded membranes |
| `lathe` | `points: [[radius, y], ...]` | anything round with a profile: vases, eyeballs, bells, nose cones, bottles, cell bodies |
| `tube` | `points: [[x,y,z], ...]`, `r` | wires, vessels, nerves, roads, hoses, axons |
| `helix` | `r`, `length`, `turns`, `tube` | springs, DNA, coils, threads |
| `extrude` | `outline: [[x,y], ...]`, `depth` | flat outlines with thickness: wings, gears' blanks, brackets, leaves |
| `branch` | `length`, `r`, `depth`, `fork`, `spread`, `roots`, `dir`, `seed` | trees, roots, dendrites, blood vessels, river deltas, lightning |
| `stack` | `shape`, `count`, `gap`, `axis` | discs, plates, floors, fins, cristae, battery cells |
| `ring` | `shape`, `count`, `radius` | bolts on a flange, blades on a hub, petals, teeth around a gear |
| `grid` | `shape`, `count`, `cols`, `gap` | arrays: pixels, solar cells, windows, chips, cell mosaics |
| `scatter` | `shape`, `count`, `region: [w,h,d]`, `seed` | ribosomes, vesicles, particles, stars, gravel |

Shapes nest: `stack`, `ring`, `grid` and `scatter` take a `shape` that can be any shape, including another pattern.

Orientation: `cylinder`, `cone`, `capsule`, `lathe` and `helix` stand along y. A `torus` stands upright facing z, so use `rot: [90, 0, 0]` to lay it flat around a vertical axis. `ring` places copies in a circle around the y axis, keeps each copy's own `rot`, and turns it to face outwards. `stack`, `grid` and `scatter` add their offsets to the child shape's `at`. `lathe` points go from bottom to top and the surface is visible from both sides.

## Making it look good

- Colour: one vivid, distinct hue per group, chosen to read on a dark navy stage. Avoid near-black and muddy browns. Highlight the drill part slightly (brighter `color` or `glow`) so students notice it.
- Shells: give outer casings and membranes `opacity` 0.2 to 0.4 or `cut: true`, so the assembled view shows the inside.
- Depth: give every part a `layer`. Outer skins and casings get the highest number, cores get 0. Peel then strips the outside off step by step.
- Explode: move outer parts outwards and inner parts less, along the axis they would come apart on in real life (a piston up its cylinder, layers of a slab vertically, panels outward from the centre). Keep everything within about 1.5 times the assembled size and make sure no two parts end up in the same place.
- Detail: three to eight shapes per important part beat one plain shape. Use `scatter`, `ring` and `stack` to add believable texture (bolts, vesicles, fins) cheaply.
- Keep it light: under about 200 shapes per level and under about 4000 total pattern copies, so phones stay smooth.

## Accuracy

- Names, arrangement and order of layers must match a standard reference for the subject (a textbook, an encyclopedia, a manufacturer's manual). Do not invent layers, organelles or components.
- Descriptions are short, plain and certain. No numbers you are not sure of.
- The `scale` chip states the real size and, where the model is not to scale, says so, for example "Drawn enlarged, not to scale".

## Checklist before you output

- `ROOT` exists in `LEVELS`, every `parent` and every `drill` names a real level, and every level except the root is reachable from some part's `drill`.
- Every part has a unique `id`, a `group` that exists in its level, a `layer`, an `explode` vector, and at least one shape.
- At least one level is three steps below the root, unless the subject truly has fewer levels.
- Explode and peel make sense: open the app in your head, drag the explode slider, and confirm parts move apart rather than through each other.
- Nothing in the template outside the subject data block was changed.
- The output is the complete `index.html`, not a fragment.

## template.html

```html
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>Exploded Explorer</title>
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet" />
<script type="importmap">
{ "imports": {
  "three": "https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js",
  "three/addons/": "https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"
} }
</script>
<style>
:root { --bg:#eef1f6; --panel:#ffffff; --ink:#172033; --muted:#6b7487; --line:#e3e7ef; --accent:#5b9bff; --stage:#0d1328; }
* { box-sizing: border-box; }
html, body { margin:0; height:100%; background:var(--bg); color:var(--ink); font:14px/1.45 Inter, system-ui, sans-serif; }
.app { display:grid; grid-template-columns:260px 1fr 300px; grid-template-rows:56px 1fr; gap:12px; height:100%; padding:12px; }
.top { grid-column:1/4; display:flex; align-items:center; gap:12px; background:var(--panel); border-radius:14px; padding:0 14px; box-shadow:0 1px 2px #0001; }
.top h1 { font-size:15px; margin:0; font-weight:700; }
.top input { margin-left:auto; width:260px; max-width:40vw; border:1px solid var(--line); border-radius:10px; padding:8px 12px; font:inherit; background:#f6f8fb; }
.panel { background:var(--panel); border-radius:14px; padding:14px; overflow:auto; box-shadow:0 1px 2px #0001; }
.panel h2 { font-size:11px; letter-spacing:.08em; text-transform:uppercase; color:var(--muted); margin:0 0 10px; }
.layer { display:flex; align-items:center; gap:8px; padding:6px 4px; border-radius:8px; cursor:pointer; }
.layer:hover { background:#f3f5f9; }
.layer .dot { width:10px; height:10px; border-radius:50%; flex:none; }
.layer .n { margin-left:auto; color:var(--muted); font-size:12px; }
.layer.off { opacity:.4; }
.part { padding:5px 8px 5px 22px; border-radius:8px; cursor:pointer; display:flex; gap:6px; align-items:center; }
.part:hover { background:#f3f5f9; } .part.sel { background:#e8f0ff; color:#2457c5; font-weight:600; }
.badge { margin-left:auto; font-size:10px; color:#2457c5; background:#e8f0ff; border-radius:6px; padding:1px 6px; }
.stage { position:relative; border-radius:18px; overflow:hidden; background:var(--stage); }
.stage canvas { display:block; width:100%; height:100%; touch-action:none; }
.hud { position:absolute; left:12px; right:12px; top:12px; display:flex; flex-direction:column; align-items:flex-start; gap:6px; pointer-events:none; }
.hud > * { pointer-events:auto; }
.crumbs { display:flex; flex-wrap:wrap; gap:4px; background:#ffffffe6; border-radius:12px; padding:6px 10px; font-weight:500; }
.crumbs span { color:var(--muted); cursor:pointer; } .crumbs span:last-child { color:var(--ink); font-weight:600; cursor:default; }
.crumbs i { color:#a0a7b5; font-style:normal; }
.scale { background:#0d1328cc; color:#dfe6ff; border:1px solid #ffffff22; border-radius:10px; padding:3px 10px; font-size:12px; }
.controls { position:absolute; left:50%; bottom:14px; transform:translateX(-50%); width:min(460px, calc(100% - 24px)); background:#ffffffe6; border-radius:14px; padding:10px 14px; display:grid; grid-template-columns:auto 1fr auto; gap:6px 10px; align-items:center; font-size:12px; color:var(--muted); }
.controls input { width:100%; accent-color:var(--accent); }
.fade { position:absolute; inset:0; background:var(--stage); opacity:0; pointer-events:none; transition:opacity .35s; }
.fade.on { opacity:1; }
.hover { position:absolute; pointer-events:none; background:#fff; border-radius:8px; padding:3px 8px; font-size:12px; font-weight:600; box-shadow:0 2px 8px #0003; display:none; }
.details h3 { font-size:20px; margin:4px 0 6px; } .details .grp { font-size:12px; color:var(--muted); }
.details p { color:#3a4458; } .details ul { padding-left:18px; color:#3a4458; }
.btn { display:block; width:100%; border:0; border-radius:10px; padding:10px; font:600 13px Inter, sans-serif; cursor:pointer; margin-top:8px; background:#f1f4f9; color:var(--ink); }
.btn.primary { background:var(--accent); color:#fff; }
.empty { color:var(--muted); }
@media (max-width: 900px) {
  .app { grid-template-columns:1fr; grid-template-rows:auto 58vh auto auto; height:auto; }
  .stage { grid-row:2; }
  .top { grid-column:1; flex-wrap:wrap; padding:10px; } .top input { width:100%; max-width:none; margin:0; }
  .panel { max-height:40vh; }
}
</style>
</head>
<body>
<div class="app">
  <header class="top"><h1 id="title"></h1><input id="search" placeholder="Search parts" /></header>
  <aside class="panel" id="left"></aside>
  <main class="stage" id="stage">
    <div class="hud"><div class="crumbs" id="crumbs"></div><div class="scale" id="scale"></div></div>
    <div class="controls">
      <span>Assembled</span><input id="explode" type="range" min="0" max="1" step="0.001" value="0" /><span>Exploded</span>
      <span>Peel</span><input id="peel" type="range" min="0" max="0" step="1" value="0" /><span id="peelLabel">All layers</span>
    </div>
    <div class="hover" id="hover"></div>
    <div class="fade" id="fade"></div>
  </main>
  <aside class="panel details" id="right"></aside>
</div>
<script type="module">
import * as THREE from 'three'
import { OrbitControls } from 'three/addons/controls/OrbitControls.js'
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js'
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js'
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js'

/* ==== SUBJECT DATA: replace APP_TITLE, ROOT and LEVELS for a new subject ==== */
const APP_TITLE = 'Cell explorer'
const ROOT = 'cell'
const LEVELS = {
  cell: {
    title: 'Animal cell', parent: null, scale: 'About 20 µm across',
    groups: [
      { id: 'membrane', name: 'Membrane', color: '#7fd4ff' },
      { id: 'core', name: 'Nucleus', color: '#b07cff' },
      { id: 'organelles', name: 'Organelles', color: '#ff9a3d' },
    ],
    parts: [
      { id: 'plasma-membrane', name: 'Plasma membrane', group: 'membrane', layer: 2, explode: [0, 0, 1.1], opacity: 0.25,
        description: 'A thin double layer of lipids that encloses the cell and controls what enters and leaves.', facts: ['Made mostly of phospholipids and proteins'],
        shapes: [{ type: 'sphere', r: 1, cut: true }] },
      { id: 'nucleus', name: 'Nucleus', group: 'core', layer: 1, explode: [0, 0.9, 0],
        description: 'Holds the cell\'s DNA and controls its activities.', facts: ['Surrounded by a double membrane'],
        shapes: [{ type: 'sphere', r: 0.36 }, { type: 'sphere', r: 0.12, at: [0.08, 0.06, 0.26], color: '#ff5fa2' }] },
      { id: 'mitochondria', name: 'Mitochondria', group: 'organelles', layer: 0, explode: [0.9, -0.2, 0], drill: 'mitochondrion',
        description: 'Produce most of the cell\'s ATP through cellular respiration.', facts: ['Have their own DNA'],
        shapes: [{ type: 'scatter', count: 7, region: [1.2, 0.5, 1.2], seed: 3, shape: { type: 'capsule', r: 0.07, length: 0.2 } }] },
      { id: 'er', name: 'Endoplasmic reticulum', group: 'organelles', layer: 0, explode: [-0.9, -0.2, 0],
        description: 'A network of membranes that makes and transports proteins and lipids.', facts: [],
        shapes: [{ type: 'stack', count: 5, gap: 0.05, axis: 'y', shape: { type: 'torus', r: 0.5, tube: 0.018, arc: 3.6 }, at: [0, -0.1, 0] }] },
    ],
  },
  mitochondrion: {
    title: 'Mitochondrion', parent: 'cell', scale: 'About 1 µm long',
    groups: [
      { id: 'membranes', name: 'Membranes', color: '#ff9a3d' },
      { id: 'inside', name: 'Inside', color: '#ffd166' },
    ],
    parts: [
      { id: 'outer-membrane', name: 'Outer membrane', group: 'membranes', layer: 2, explode: [0, 0.8, 0], opacity: 0.3,
        description: 'Smooth outer boundary of the mitochondrion.', facts: [], shapes: [{ type: 'capsule', r: 0.45, length: 1.2, rot: [0, 0, 90], cut: true }] },
      { id: 'cristae', name: 'Cristae', group: 'membranes', layer: 1, explode: [0, 0, 0.8],
        description: 'Folds of the inner membrane that increase the surface area for making ATP.', facts: [],
        shapes: [{ type: 'stack', count: 9, gap: 0.14, axis: 'x', shape: { type: 'ellipsoid', r: [0.025, 0.34, 0.3] } }] },
      { id: 'matrix', name: 'Matrix', group: 'inside', layer: 0, explode: [0, -0.7, 0], opacity: 0.5,
        description: 'Fluid inside the inner membrane where the Krebs cycle takes place.', facts: [], shapes: [{ type: 'capsule', r: 0.36, length: 1.05, rot: [0, 0, 90] }] },
    ],
  },
}
/* ==== END SUBJECT DATA ==== */

const $ = (id) => document.getElementById(id)
const stage = $('stage')
const renderer = new THREE.WebGLRenderer({ antialias: true })
renderer.setPixelRatio(Math.min(devicePixelRatio, 2))
renderer.toneMapping = THREE.NeutralToneMapping
renderer.outputColorSpace = THREE.SRGBColorSpace
stage.prepend(renderer.domElement)
const scene = new THREE.Scene()
scene.background = new THREE.Color('#0d1328')
scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture
scene.environmentIntensity = 0.55
const key = new THREE.DirectionalLight('#ffffff', 2.2); key.position.set(3, 5, 4); scene.add(key)
scene.add(new THREE.HemisphereLight('#bcd2ff', '#1a1430', 0.9))
const camera = new THREE.PerspectiveCamera(32, 1, 0.01, 500)
const controls = new OrbitControls(camera, renderer.domElement)
controls.enableDamping = true; controls.screenSpacePanning = true

function rng(seed) { let s = seed >>> 0 || 1; return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296) }
const DEG = Math.PI / 180

function geometryFor(s) {
  switch (s.type) {
    case 'box': return new RoundedBoxGeometry(...(s.size ?? [1, 1, 1]), 4, s.radius ?? 0.02)
    case 'sphere': return new THREE.SphereGeometry(s.r ?? 0.5, 48, 32, s.cut ? Math.PI * 0.25 : 0, s.cut ? Math.PI * 1.5 : Math.PI * 2)
    case 'ellipsoid': { const g = new THREE.SphereGeometry(1, 40, 24); g.scale(...(s.r ?? [0.5, 0.3, 0.3])); return g }
    case 'capsule': return new THREE.CapsuleGeometry(s.r ?? 0.1, s.length ?? 0.4, 8, 24)
    case 'cylinder': return new THREE.CylinderGeometry(s.rTop ?? s.r ?? 0.2, s.rBottom ?? s.r ?? 0.2, s.height ?? 1, 40, 1, !!s.open)
    case 'cone': return new THREE.ConeGeometry(s.r ?? 0.3, s.height ?? 0.6, 40)
    case 'torus': return new THREE.TorusGeometry(s.r ?? 0.5, s.tube ?? 0.05, 16, 64, s.arc ?? Math.PI * 2)
    case 'lathe': return new THREE.LatheGeometry((s.points ?? [[0.3, 0], [0.3, 1]]).map(([r, y]) => new THREE.Vector2(r, y)), 48)
    case 'tube': {
      const curve = new THREE.CatmullRomCurve3((s.points ?? [[0, 0, 0], [0, 1, 0]]).map((p) => new THREE.Vector3(...p)))
      return new THREE.TubeGeometry(curve, Math.max(16, (s.points?.length ?? 2) * 12), s.r ?? 0.03, 12, false)
    }
    case 'helix': {
      const pts = [], turns = s.turns ?? 4, n = Math.round(turns * 32)
      for (let i = 0; i <= n; i++) { const a = (i / n) * turns * Math.PI * 2; pts.push(new THREE.Vector3(Math.cos(a) * (s.r ?? 0.1), (i / n) * (s.length ?? 1) - (s.length ?? 1) / 2, Math.sin(a) * (s.r ?? 0.1))) }
      return new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), n, s.tube ?? 0.02, 8, false)
    }
    case 'extrude': {
      const shape = new THREE.Shape((s.outline ?? [[0, 0], [1, 0], [1, 1]]).map(([x, y]) => new THREE.Vector2(x, y)))
      const g = new THREE.ExtrudeGeometry(shape, { depth: s.depth ?? 0.1, bevelEnabled: true, bevelSize: 0.01, bevelThickness: 0.01, bevelSegments: 2 })
      g.center(); return g
    }
    default: return null
  }
}

function place(obj, s) {
  if (s.at) obj.position.set(...s.at)
  if (s.rot) obj.rotation.set(s.rot[0] * DEG, s.rot[1] * DEG, s.rot[2] * DEG)
  if (s.scale) Array.isArray(s.scale) ? obj.scale.set(...s.scale) : obj.scale.setScalar(s.scale)
  return obj
}

function material(color, part, s) {
  const opacity = s.opacity ?? part.opacity ?? 1
  return new THREE.MeshPhysicalMaterial({
    color, roughness: 0.42, metalness: s.metal ? 0.8 : 0.02, clearcoat: 0.35, clearcoatRoughness: 0.4,
    emissive: s.glow || part.glow ? color : '#000000', emissiveIntensity: s.glow || part.glow ? 0.6 : 0,
    transparent: opacity < 1, opacity, depthWrite: opacity >= 1, side: opacity < 1 || s.cut || s.type === 'lathe' || s.open ? THREE.DoubleSide : THREE.FrontSide,
  })
}

function buildShape(s, part, color) {
  const c = s.color ?? color
  if (s.type === 'stack' || s.type === 'scatter' || s.type === 'ring' || s.type === 'grid') {
    const g = new THREE.Group(), r = rng(s.seed ?? 7), n = s.count ?? 6
    for (let i = 0; i < n; i++) {
      const child = buildShape(s.shape, part, c)
      if (s.type === 'stack') { const off = (i - (n - 1) / 2) * (s.gap ?? 0.1); child.position[s.axis ?? 'y'] += off }
      else if (s.type === 'ring') { const a = (i / n) * Math.PI * 2, slot = new THREE.Group(); slot.add(child); slot.position.set(Math.cos(a) * (s.radius ?? 0.5), 0, Math.sin(a) * (s.radius ?? 0.5)); slot.rotation.y = -a; g.add(slot); continue }
      else if (s.type === 'grid') { const cols = s.cols ?? Math.ceil(Math.sqrt(n)), sp = s.gap ?? 0.2; child.position.x += (i % cols - (cols - 1) / 2) * sp; child.position.z += (Math.floor(i / cols) - (Math.ceil(n / cols) - 1) / 2) * sp }
      else { const [w, h, d] = s.region ?? [1, 1, 1]; child.position.add(new THREE.Vector3((r() - 0.5) * w, (r() - 0.5) * h, (r() - 0.5) * d)); child.rotation.set(r() * 6.28, r() * 6.28, r() * 6.28) }
      g.add(child)
    }
    return place(g, s)
  }
  if (s.type === 'branch') {
    const r = rng(s.seed ?? 11), geos = []
    const grow = (from, dir, len, rad, depth) => {
      const to = from.clone().addScaledVector(dir, len)
      const mid = from.clone().lerp(to, 0.5).add(new THREE.Vector3((r() - 0.5) * len * 0.3, (r() - 0.5) * len * 0.3, (r() - 0.5) * len * 0.3))
      geos.push(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([from, mid, to]), 8, rad, 8, false))
      if (depth <= 0) return
      for (let k = 0; k < (s.fork ?? 2); k++) {
        const nd = dir.clone().add(new THREE.Vector3((r() - 0.5) * (s.spread ?? 1.2), (r() - 0.5) * (s.spread ?? 1.2), (r() - 0.5) * (s.spread ?? 1.2))).normalize()
        grow(to, nd, len * 0.7, rad * 0.65, depth - 1)
      }
    }
    for (let k = 0; k < (s.roots ?? 1); k++) grow(new THREE.Vector3(), new THREE.Vector3(...(s.dir ?? [0, 1, 0])).add(new THREE.Vector3((r() - 0.5) * 0.6 * k, 0, (r() - 0.5) * 0.6 * k)).normalize(), s.length ?? 0.4, s.r ?? 0.03, s.depth ?? 3)
    return place(new THREE.Mesh(mergeGeometries(geos), material(c, part, s)), s)
  }
  const geo = geometryFor(s)
  if (!geo) return new THREE.Group()
  return place(new THREE.Mesh(geo, material(c, part, s)), s)
}

const state = { path: [ROOT], level: null, rig: null, selected: null, hidden: new Set(), plucks: {}, explode: 0, peel: 0, busy: false }

function buildLevel(id) {
  const L = LEVELS[id], root = new THREE.Group(), colors = Object.fromEntries(L.groups.map((g) => [g.id, g.color]))
  const parts = []
  for (const p of L.parts) {
    const node = new THREE.Group()
    for (const s of p.shapes ?? []) node.add(buildShape(s, p, p.color ?? colors[p.group] ?? '#9fb3d9'))
    if (p.at) node.position.set(...p.at)
    root.add(node)
    const meshes = []
    node.traverse((o) => { if (o.isMesh) { meshes.push(o); o.userData.part = p.id; o.userData.base = o.material } })
    parts.push({ p, node, meshes, origin: node.position.clone(), explode: new THREE.Vector3(...(p.explode ?? [0, 0, 0])) })
  }
  const box = new THREE.Box3().setFromObject(root), c = box.getCenter(new THREE.Vector3())
  root.position.set(-c.x, -box.min.y, -c.z)
  return { L, root, parts, byId: new Map(parts.map((x) => [x.p.id, x])) }
}

const ghostCache = new WeakMap()
function ghost(m) { let g = ghostCache.get(m); if (!g) { g = m.clone(); g.transparent = true; g.opacity = 0.12; g.depthWrite = false; g.emissiveIntensity = 0; ghostCache.set(m, g) } return g }
const selCache = new WeakMap()
function highlight(m) { let g = selCache.get(m); if (!g) { g = m.clone(); g.emissive = m.color.clone(); g.emissiveIntensity = 0.35; g.opacity = Math.max(m.opacity, 0.6); selCache.set(m, g) } return g }

function maxLayer() { return Math.max(0, ...state.level.L.parts.map((p) => p.layer ?? 0)) }
function visible(p) { return !state.hidden.has(p.group) && (p.layer ?? 0) <= maxLayer() - state.peel }

function applyLook() {
  for (const x of state.rig.parts) {
    const on = visible(x.p)
    for (const m of x.meshes) {
      m.visible = on
      m.material = state.selected ? (x.p.id === state.selected ? highlight(m.userData.base) : ghost(m.userData.base)) : m.userData.base
    }
  }
}

function applyExplode() {
  for (const x of state.rig.parts) {
    x.node.position.copy(x.origin).addScaledVector(x.explode, state.explode)
    const pl = state.plucks[x.p.id]; if (pl) x.node.position.add(pl)
  }
}

let tween = null
function flyTo(box, instant, margin = 1.25) {
  const sphere = box.getBoundingSphere(new THREE.Sphere())
  const dist = (sphere.radius / Math.sin((camera.fov * DEG) / 2)) * margin / Math.min(1, camera.aspect)
  const dir = camera.position.clone().sub(controls.target)
  if (dir.lengthSq() < 1e-6 || instant) dir.set(0.55, 0.3, 1)
  dir.normalize()
  const to = sphere.center.clone().addScaledVector(dir, Math.max(dist, 0.05))
  camera.near = Math.max(dist / 200, 0.001); camera.far = dist * 50; camera.updateProjectionMatrix()
  controls.maxDistance = dist * 6
  tween?.done()
  if (instant) { camera.position.copy(to); controls.target.copy(sphere.center); tween = null; return Promise.resolve() }
  return new Promise((done) => { tween = { fp: camera.position.clone(), tp: to, ft: controls.target.clone(), tt: sphere.center.clone(), t: 0, done } })
}
function partBox(id) { const x = state.rig.byId.get(id); return x ? new THREE.Box3().setFromObject(x.node) : null }
function homeBox() { return new THREE.Box3().setFromObject(state.rig.root) }

async function openLevel(id, { from, via } = {}) {
  if (!LEVELS[id]) return
  if (state.rig) { scene.remove(state.rig.root) }
  state.rig = buildLevel(id); state.level = state.rig; scene.add(state.rig.root)
  Object.assign(state, { selected: null, hidden: new Set(), plucks: {}, explode: 0, peel: 0 })
  $('explode').value = 0; $('peel').value = 0; $('peel').max = maxLayer()
  applyExplode(); applyLook(); renderUI()
  const home = homeBox()
  if (from === 'inside') { const s = home.getBoundingSphere(new THREE.Sphere()); flyTo(new THREE.Box3().setFromCenterAndSize(s.center, new THREE.Vector3().setScalar(s.radius * 0.25)), true); await flyTo(home) }
  else await flyTo(home, true)
  if (via) select(via)
}

async function enter(partId) {
  const p = state.rig.byId.get(partId)?.p
  if (!p?.drill || !LEVELS[p.drill] || state.busy) return
  state.busy = true
  await flyTo(partBox(partId), false, 0.6)
  $('fade').classList.add('on'); await new Promise((r) => setTimeout(r, 350))
  state.path.push(p.drill)
  await Promise.all([openLevel(p.drill, { from: 'inside' }), new Promise((r) => setTimeout(r, 50)).then(() => $('fade').classList.remove('on'))])
  state.busy = false
}

async function goTo(index) {
  if (index >= state.path.length - 1 || state.busy) return
  state.busy = true
  const child = state.path[index + 1]
  state.path = state.path.slice(0, index + 1)
  $('fade').classList.add('on'); await new Promise((r) => setTimeout(r, 300))
  const target = state.path[state.path.length - 1]
  const via = LEVELS[target].parts.find((p) => p.drill === child)?.id
  await openLevel(target, { via }); $('fade').classList.remove('on')
  state.busy = false
}

function select(id, focus) {
  state.selected = id; applyLook(); renderUI()
  if (id && focus) flyTo(partBox(id))
}

function renderUI() {
  const L = state.level.L
  $('title').textContent = APP_TITLE
  $('scale').textContent = L.scale ?? ''
  $('crumbs').innerHTML = state.path.map((id, i) => `<span data-i="${i}">${LEVELS[id].title}</span>`).join('<i>›</i>')
  $('crumbs').querySelectorAll('span').forEach((el) => (el.onclick = () => goTo(+el.dataset.i)))
  const q = $('search').value.trim().toLowerCase()
  $('left').innerHTML = '<h2>Layers</h2>' + L.groups.map((g) => {
    const items = L.parts.filter((p) => p.group === g.id && (!q || p.name.toLowerCase().includes(q)))
    return `<div class="layer ${state.hidden.has(g.id) ? 'off' : ''}" data-g="${g.id}"><span class="dot" style="background:${g.color}"></span>${g.name}<span class="n">${L.parts.filter((p) => p.group === g.id).length}</span></div>` +
      items.map((p) => `<div class="part ${state.selected === p.id ? 'sel' : ''}" data-p="${p.id}">${p.name}${p.drill && LEVELS[p.drill] ? '<span class="badge">inside</span>' : ''}</div>`).join('')
  }).join('')
  $('left').querySelectorAll('.layer').forEach((el) => (el.onclick = () => { const g = el.dataset.g; state.hidden.has(g) ? state.hidden.delete(g) : state.hidden.add(g); applyLook(); renderUI() }))
  $('left').querySelectorAll('.part').forEach((el) => (el.onclick = () => select(el.dataset.p, true)))
  const p = L.parts.find((x) => x.id === state.selected)
  if (!p) { $('right').innerHTML = `<h2>Details</h2><p class="empty">Click a part to read about it. Drag to rotate, scroll to zoom, double-click to fly to a part or go inside it. Drag a selected part to pull it out.</p>`; return }
  const g = L.groups.find((x) => x.id === p.group)
  $('right').innerHTML = `<h2>Details</h2><div class="grp">${g?.name ?? ''}</div><h3>${p.name}</h3><p>${p.description ?? ''}</p>${p.facts?.length ? `<ul>${p.facts.map((f) => `<li>${f}</li>`).join('')}</ul>` : ''}` +
    (p.drill && LEVELS[p.drill] ? `<button class="btn primary" id="go">Go inside ${LEVELS[p.drill].title}</button>` : '') +
    (state.plucks[p.id] ? '<button class="btn" id="back">Put back</button>' : '') + '<button class="btn" id="clear">Clear selection</button>'
  $('go') && ($('go').onclick = () => enter(p.id))
  $('back') && ($('back').onclick = () => { delete state.plucks[p.id]; applyExplode(); renderUI() })
  $('clear').onclick = () => select(null)
}

$('explode').oninput = (e) => { state.explode = +e.target.value; applyExplode() }
$('peel').oninput = (e) => { state.peel = +e.target.value; $('peelLabel').textContent = state.peel ? `Peeled ${state.peel}` : 'All layers'; applyLook() }
$('search').oninput = () => renderUI()

const ray = new THREE.Raycaster(), ndc = new THREE.Vector2()
function hit(e) {
  const r = renderer.domElement.getBoundingClientRect()
  ndc.set(((e.clientX - r.left) / r.width) * 2 - 1, -((e.clientY - r.top) / r.height) * 2 + 1)
  ray.setFromCamera(ndc, camera)
  const hits = ray.intersectObject(state.rig.root, true).filter((h) => h.object.visible && h.object.userData.part)
  return hits.find((h) => h.object.userData.part === state.selected) ?? hits[0] ?? null
}
let drag = null, down = null
renderer.domElement.addEventListener('pointerdown', (e) => {
  down = { x: e.clientX, y: e.clientY }
  const h = hit(e)
  if (h && h.object.userData.part === state.selected) {
    controls.enabled = false
    const plane = new THREE.Plane().setFromNormalAndCoplanarPoint(camera.getWorldDirection(new THREE.Vector3()).negate(), h.point)
    drag = { id: state.selected, plane, start: h.point.clone(), base: (state.plucks[state.selected] ?? new THREE.Vector3()).clone() }
    renderer.domElement.setPointerCapture(e.pointerId)
  }
})
renderer.domElement.addEventListener('pointermove', (e) => {
  if (drag) {
    const r = renderer.domElement.getBoundingClientRect()
    ndc.set(((e.clientX - r.left) / r.width) * 2 - 1, -((e.clientY - r.top) / r.height) * 2 + 1)
    ray.setFromCamera(ndc, camera)
    const p = new THREE.Vector3()
    if (ray.ray.intersectPlane(drag.plane, p)) { state.plucks[drag.id] = drag.base.clone().add(p.sub(drag.start).divide(state.rig.root.scale)); applyExplode() }
    return
  }
  const h = hit(e), tip = $('hover')
  if (h) { const p = state.rig.byId.get(h.object.userData.part).p; const r = stage.getBoundingClientRect(); tip.style.display = 'block'; tip.textContent = p.name; tip.style.left = `${e.clientX - r.left + 12}px`; tip.style.top = `${e.clientY - r.top + 12}px` }
  else tip.style.display = 'none'
  renderer.domElement.style.cursor = h ? 'pointer' : ''
})
renderer.domElement.addEventListener('pointerup', (e) => {
  const moved = down && Math.hypot(e.clientX - down.x, e.clientY - down.y) > 4
  if (drag) { drag = null; controls.enabled = true; renderUI(); if (moved) return }
  if (!moved) { const h = hit(e); select(h ? h.object.userData.part : null) }
})
renderer.domElement.addEventListener('dblclick', (e) => {
  const h = hit(e); if (!h) return
  const p = state.rig.byId.get(h.object.userData.part).p
  p.drill && LEVELS[p.drill] ? enter(p.id) : select(p.id, true)
})

function resize() { const r = stage.getBoundingClientRect(); renderer.setSize(r.width, r.height, false); camera.aspect = r.width / r.height; camera.updateProjectionMatrix() }
new ResizeObserver(resize).observe(stage)
const ease = (x) => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2)
let last = performance.now()
renderer.setAnimationLoop((now) => {
  const dt = Math.min(0.05, (now - last) / 1000); last = now
  if (tween) {
    tween.t = Math.min(1, tween.t + dt / 0.85); const k = ease(tween.t)
    camera.position.lerpVectors(tween.fp, tween.tp, k); controls.target.lerpVectors(tween.ft, tween.tt, k)
    if (tween.t >= 1) { const d = tween.done; tween = null; d() }
  }
  controls.update(); renderer.render(scene, camera)
})
resize()
openLevel(ROOT)
</script>
</body>
</html>
```
