---
name: exploded-explorer
description: Build an interactive exploded-view 3D study app for any subject (human body, car, jet engine, city, computer, plant), where students explode a model, peel layers, pluck parts out, and drill from the whole system down through nested levels to the smallest parts. Use when asked to "break down", "explode", "tear apart", or "go all the way down" into how something is built.
---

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
