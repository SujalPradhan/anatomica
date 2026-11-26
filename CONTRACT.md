# Shared contract

Web app: `app/` (Vite, React 19, TypeScript, three 0.170, @react-three/fiber 9, @react-three/drei 10).
Look: light, clinical. Think a premium anatomy atlas: soft off-white canvas, crisp type, gentle studio lighting.

Each subject ships two files in `app/public/models/`:

- `<subject>.glb` - one glTF binary. Every selectable part is ONE mesh node whose `name` equals `Part.mesh`. Meshes are placed at their assembled position in world space. Y up, metres, model roughly centred on the origin at x/z, feet/landing gear near y=0. Draco or meshopt compression is allowed (the viewer must decode both: drei `useGLTF` handles Draco and meshopt).
- `<subject>.manifest.json` - matches `Manifest` in `app/src/manifest.ts`.

Field rules:

- `Part.id`: stable slug. For the body use the FMA concept id (e.g. `FMA7088`). For the plane use a kebab slug.
- `Part.mesh`: exact node name in the GLB. Unique.
- `Part.name`: display name. Body names come from the BodyParts3D header `English name`, sentence-cased. Never invented.
- `Part.group`: a `Group.id`. Groups are the layers/systems shown in the left panel.
- `Part.parent`: id of a parent Part, or null. Used for the parts tree. May reference a non-mesh grouping part (mesh `""`) when useful; keep those few.
- `Part.description`: 1-3 plain-English sentences for students, or null if not written. Only write what you are certain is factually correct.
- `Part.facts`: 0-3 short bullet facts. Same accuracy rule.
- `Part.center`: world-space bounding-box centre of the mesh, in metres.
- `Part.explode`: world-space offset in metres applied at explode = 1. The viewer lerps position from 0 to this vector. Pick vectors so parts separate clearly and stay within ~1.5x the model's assembled bounding size.
- `Part.layer`: depth order, 0 = innermost (bone / structure), higher = outer (skin / outer skin panels). Used for "peel" ordering.
- `Group.color`: hex. Used for the legend and as the mesh material base colour.

Attribution: the body must credit "BodyParts3D, (c) The Database Center for Life Science, licensed under CC BY 4.0 (originally CC BY-SA 2.1 Japan)".

## Round 2

Subjects: `body`, `plane`, `cell`, `earth`, `solar` (see `Manifest['subject']`). The dev-only `test` fixture is removed.

Stage look: the 3D viewport is a deep navy/charcoal stage inside the light UI. Assets should use vivid, saturated, clearly distinct colours that pop on a dark background (think the ivy_learns reels: glowing cell organelles, molten Earth core, fiery Sun). Avoid near-black parts. Emissive is allowed for things that glow (Sun, molten core).

### AI guide

`POST /api/guide` with JSON body `GuideRequest`, responds `GuideResponse` (or `{error}` with a 4xx/5xx status). Types in `app/src/guide.ts`.

- `mode: 'tour'`: returns 5-9 steps that walk a student through the subject from outside to inside. Each step has 1-3 short sentences in `say` and the view `actions` to perform before showing it.
- `mode: 'chat'`: answers the last user message in 1-3 steps, moving the view to show what it talks about.
- Every `id` must be a `Part.id` and every `group` a `Group.id` from that subject's manifest. The server drops actions with unknown ids. `explode` is 0..1, `peel` is an integer 0..(number of distinct layers - 1).
- The server loads manifests from the built `models/*.manifest.json`, sends the model a compact part list (id, name, group, layer, has-description) plus the group list and the descriptions, and tells it to treat manifest descriptions as ground truth and to only state well-established facts.
- Provider: LLM Foundry Gemini native endpoint `https://llmfoundry.straivedemo.com/gemini/v1beta/models/<model>:generateContent`, header `Authorization: Bearer <token>:anatomica`. Token from env `LLMFOUNDRY_TOKEN` (if it already contains `:` use as is). Model from env `GUIDE_MODEL`, default `gemini-3-flash-preview`. Ask for JSON output (`generationConfig.responseMimeType: application/json`). Ignore parts flagged `thought: true`.
- The key never reaches the browser. In dev, Vite proxies `/api` to the server on port 8787.

## Round 3: deep levels

The student starts at a root subject and keeps going deeper. Each level is its own scene, with its own GLB and manifest, following every rule above. A part with `drill: <LevelId>` opens that level. Types are in `app/src/manifest.ts` (`LevelId`, `Part.drill`, `Manifest.parentLevel`, `Manifest.scale`) and `app/src/guide.ts`.

Chains (build exactly these 12 levels):

- Body > `head` > `eye` > `retina` > `rod`
- Body > `head` > `brain` > `cortex` > `neuron` > `synapse`
- Body > `heart` > `heartwall` > `myocyte` > `sarcomere`

Level manifest fields:

- `subject`: the level id. `parentLevel`: the level above (`body` for head and heart).
- `scale`: a short real-size label shown in the UI, e.g. `"Eyeball, about 24 mm across"`, `"Retina, about 0.25 mm thick"`.
- Author every new level at display scale: assembled bounding box between 0.6 and 3 units across, centred on x/z, sitting on y=0. `units` stays `'meters'`; the true size lives in `scale`. BodyParts3D levels may keep real metres if they fall in that range, otherwise scale uniformly and say so in `scale`.

Drill links (part ids are fixed so the agents line up):

| Level | Part id(s) with drill | drill to |
|---|---|---|
| body | every brain, skull, eye-region part (gyri, cerebellum, brainstem, thalamus, optic nerves/chiasm/tracts, skull bones) | `head` |
| body | `FMA7088` (Heart) and other heart wall parts | `heart` |
| head | brain parts | `brain` |
| head | eyeball parts | `eye` |
| eye | the retina part | `retina` |
| retina | `rod-cell` | `rod` |
| brain | every cerebral gyrus part | `cortex` |
| cortex | `pyramidal-neuron` (the large layer V one) | `neuron` |
| neuron | `axon-terminal` | `synapse` |
| heart | every myocardium / chamber wall part | `heartwall` |
| heartwall | `cardiac-muscle-cell` | `myocyte` |
| myocyte | `myofibril` | `sarcomere` |

Size budget per level: at most 4 MB GLB for BodyParts3D levels and 3 MB for Blender levels, at most 160 meshes, meshopt compressed (`gltfpack -cc` or the existing pipeline). Download time dominates load time. Keep parts that students can name; merge tiny fragments.

### Canonical contents

Reference for all microscopic levels: OpenStax *Anatomy and Physiology 2e* (chapter in brackets). Use exactly these parts, in this order of depth (layer 0 = deepest). Do not invent extra layers or cell types. Descriptions follow the accuracy rule above.

- `head` (BodyParts3D): skull bones (merge small ones), mandible, teeth (merged), brain (a handful of large parts: left and right cerebral hemispheres merged from gyri, cerebellum, brainstem), both eyeballs (one merged mesh each), six extraocular muscles per eye, optic nerves and chiasm, tongue, main facial and chewing muscles, major head arteries. Skin optional.
- `eye` (BodyParts3D, right eye): cornea, sclera, choroid, iris, lens, suspensory ligament (zonule), vitreous body, anterior chamber, optic part of retina, optic nerve, the six extraocular muscles (superior/inferior/medial/lateral rectus, superior/inferior oblique). `scale`: about 24 mm.
- `retina` (Blender) [15.3]: a slab cut through the back of the eye, light arriving from the vitreous side (top). From outside in: choroid (with capillaries), Bruch's membrane, retinal pigment epithelium, photoreceptor layer (rods and cones: outer and inner segments), outer limiting membrane, outer nuclear layer, outer plexiform layer, inner nuclear layer (bipolar, horizontal and amacrine cells), inner plexiform layer, ganglion cell layer, nerve fibre layer (ganglion axons heading to the optic nerve), inner limiting membrane. Also Müller glia spanning the layers. Representative cells as separate parts: `rod-cell` (drill), cone cells (three colours for S/M/L cones), bipolar, horizontal, amacrine, ganglion cells. Groups by layer. `scale`: about 0.25 mm thick.
- `rod` (Blender) [15.3]: outer segment (stacked membrane discs, around 30 to 40 shown, inside the plasma membrane), rhodopsin molecules on one exposed disc, connecting cilium, inner segment (ellipsoid packed with mitochondria; myoid with Golgi and ER), cell body with nucleus, axon, synaptic terminal (spherule) with synaptic ribbon and vesicles. `scale`: about 2 µm wide and 100 µm long.
- `brain` (BodyParts3D): all cerebral gyri (left and right), insula, cingulate and parahippocampal gyri, corpus callosum, fornix, lateral ventricles, thalamus, hypothalamus, hippocampus, amygdala, caudate nucleus, putamen, globus pallidus, pituitary gland, pineal body, midbrain, pons, medulla oblongata, cerebellum, optic nerves/chiasm/tracts. Groups: cerebral cortex lobes (frontal, parietal, temporal, occipital, limbic), deep structures, ventricles, brainstem, cerebellum. `scale`: about 15 cm long.
- `cortex` (Blender) [13.2, 12.2]: a block of cortex with pia mater and a surface blood vessel on top, then layers I molecular, II external granular, III external pyramidal, IV internal granular, V internal pyramidal, VI multiform, then white matter. Cells: pyramidal neurons (layers III and V; `pyramidal-neuron` is a large layer V one with drill), stellate/granule cells (IV), astrocytes, oligodendrocytes, microglia, capillaries. `scale`: about 2.5 mm thick.
- `neuron` (Blender) [12.2, 12.4]: dendrites with spines, soma, nucleus, nucleolus, Nissl bodies (rough ER), Golgi apparatus, mitochondria, axon hillock, axon, myelin sheath segments, nodes of Ranvier, oligodendrocyte wrapping one segment, `axon-terminal` (drill, a cluster of terminal boutons). `scale`: cell body about 20 µm.
- `synapse` (Blender) [12.5]: presynaptic terminal (membrane), synaptic vesicles (some docked at the active zone, one fusing), neurotransmitter molecules in the cleft, voltage-gated calcium channels, mitochondrion, synaptic cleft, postsynaptic membrane on a dendritic spine, postsynaptic density, ligand-gated receptor channels, reuptake transporters, an astrocyte process. `scale`: cleft about 20 nm wide.
- `heart` (BodyParts3D): right atrium, left atrium, right ventricle, left ventricle (myocardium meshes, drill), tricuspid, mitral, aortic and pulmonary valve leaflets/cusps, papillary muscles, coronary arteries and veins, aorta, pulmonary trunk and arteries, superior and inferior vena cava, pulmonary veins. Pick leaf element files; many FJ files are shared between composite concepts, so never include one twice. `scale`: about 12 cm.
- `heartwall` (Blender) [19.1]: a block through the wall: fibrous pericardium, parietal serous pericardium, pericardial cavity (thin fluid layer), epicardium (visceral pericardium) with fat and a coronary artery and vein, myocardium (cardiac muscle in spiralling bundles), endocardium (endothelium), Purkinje fibres beneath the endocardium. `cardiac-muscle-cell` (drill) is one highlighted cell inside the myocardium. `scale`: about 1 cm thick.
- `myocyte` (Blender) [19.1, 10.7]: one branching cardiac muscle cell joined to neighbours by intercalated discs (with gap junctions and desmosomes), one or two central nuclei, `myofibril` bundles with visible striations (drill), many mitochondria between them, sarcolemma, T-tubules, sarcoplasmic reticulum. `scale`: about 100 µm long.
- `sarcomere` (Blender) [10.2, 10.3]: Z-discs at both ends, thin filaments (actin with tropomyosin and troponin), thick filaments (myosin with heads), titin, M-line. A band, I band and H zone as faint translucent marker parts in their own group. `scale`: about 2 µm long.

### Viewer behaviour (app)

- Root subject pills stay as they are. Levels open only by drilling. The URL carries the path, e.g. `?subject=body&path=head,eye,retina`.
- A part with `drill` shows a "Go inside" button in details and a small badge in the parts tree; double-clicking such a part also enters. Entering flies the camera into the part, fades, and opens the next level from close in to its home view. A breadcrumb above the viewport (Body > Head > Eye) goes back up; going up returns to the parent with the drilled part selected.
- When a level is ready, the viewer prefetches the GLBs of its drill targets so the next step is quick.
- Pluck: once a part is selected, dragging it pulls it out of the model (orbit is disabled only while dragging a selected part); on touch, long-press a part to select and grab it. A plucked offset adds to the explode offset. "Put back" (and Reset) returns it.

### Guide across levels

- `GuideState.path` is the level path from the root, current level last.
- Actions `enter {id}` (the part must have `drill`) and `up`. The server validates each step's ids against the level that is current at that point in the step list, so ids after an `enter` belong to the new level.
- `mode: 'dive'` with `focusId`: a 6-12 step walkthrough that starts at that part and goes down every level beneath it, using `enter`. The viewer waits for each new level to be ready before running the rest of a step's actions.
- The server sends the model the current level plus the compact part lists of the levels below it, at most 4 levels deep.

### Voice

`POST /api/tts` with `{ "text": string }` (1 to 400 characters) returns `audio/wav` speech made with Kokoro-82M on the server (voice `af_heart`). Its own per-IP limit (90 clips per 10 minutes) and daily cap (6000 clips); repeats are served from an in-memory cache and do not count. 503 means voice is off or busy, 429 a limit. Synthesis is around realtime speed, so the viewer requests one sentence at a time and prefetches ahead. The viewer reads each guide step aloud when voice is on (default on, a mute toggle in the guide panel), highlights the step while it plays, and in tours moves to the next step when the clip ends.
