import bpy
import os
import json
import math
import mathutils

GLB = os.environ['R_GLB']
MANIFEST = os.environ.get('R_MANIFEST', '')
OUT = os.environ['R_OUT']
EXPLODE = float(os.environ.get('R_EXPLODE', '0'))
W = int(os.environ.get('R_W', '1800'))
H = int(os.environ.get('R_H', '1100'))
SAMPLES = int(os.environ.get('R_SAMPLES', '64'))
AZ = float(os.environ.get('R_AZ', '-38'))
EL = float(os.environ.get('R_EL', '30'))
FIT = float(os.environ.get('R_FIT', '1.0'))
FOCUS = os.environ.get('R_FOCUS', '')
LENS = float(os.environ.get('R_LENS', '55'))

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=GLB)

if MANIFEST and EXPLODE > 0:
    man = json.load(open(MANIFEST))
    ex = {p['mesh']: p['explode'] for p in man['parts'] if p['mesh']}
    for ob in bpy.data.objects:
        base = ob.name
        if base in ex:
            d = ex[base]
            ob.location = mathutils.Vector((d[0] * EXPLODE, -d[2] * EXPLODE, d[1] * EXPLODE))

bpy.context.view_layer.update()
pts = []
for ob in bpy.data.objects:
    if ob.type == 'MESH':
        for c in ob.bound_box:
            pts.append(ob.matrix_world @ mathutils.Vector(c))
lo = mathutils.Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
hi = mathutils.Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
ctr = (lo + hi) / 2
rad = (hi - lo).length / 2

scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.render.resolution_x = W
scene.render.resolution_y = H
scene.render.filepath = OUT
scene.view_settings.view_transform = 'Standard'
scene.view_settings.exposure = float(os.environ.get('R_EXPOSURE', '0.0'))
scene.cycles.samples = SAMPLES
scene.cycles.use_denoising = True
scene.cycles.transparent_max_bounces = 16
scene.cycles.max_bounces = 8
scene.cycles.device = 'CPU'

world = bpy.data.worlds.new('w')
world.use_nodes = True
bg = world.node_tree.nodes['Background']
bg.inputs['Color'].default_value = (0.0048, 0.0080, 0.0194, 1)
bg.inputs['Strength'].default_value = 1.0
scene.world = world

def light(kind, loc, energy, color=(1, 1, 1), size=1.0):
    d = bpy.data.lights.new('l', kind)
    d.energy = energy
    d.color = color
    if kind == 'AREA':
        d.size = size
    o = bpy.data.objects.new('l', d)
    o.location = loc
    scene.collection.objects.link(o)
    tgt = o.constraints.new('TRACK_TO')
    tgt.target = anchor
    tgt.track_axis = 'TRACK_NEGATIVE_Z'
    tgt.up_axis = 'UP_Y'

anchor = bpy.data.objects.new('a', None)
anchor.location = ctr
scene.collection.objects.link(anchor)
r = rad
light('AREA', ctr + mathutils.Vector((r * 1.6, -r * 1.4, r * 2.4)), 70 * r * r, (1.0, 0.97, 0.92), r * 2.5)
light('AREA', ctr + mathutils.Vector((-r * 2.2, -r * 1.0, r * 1.2)), 25 * r * r, (0.7, 0.8, 1.0), r * 2.5)
light('AREA', ctr + mathutils.Vector((-r * 0.5, r * 2.2, r * 1.5)), 40 * r * r, (0.8, 0.75, 1.0), r * 2.0)

cam = bpy.data.cameras.new('c')
cam.lens = LENS
co = bpy.data.objects.new('c', cam)
scene.collection.objects.link(co)
az = math.radians(AZ)
el = math.radians(EL)
d = mathutils.Vector((math.sin(-az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
d = mathutils.Vector((math.cos(el) * math.sin(math.radians(-AZ)) * -1, 0, 0)) if False else mathutils.Vector((math.cos(el) * math.cos(math.radians(AZ + 90)), math.cos(el) * math.sin(math.radians(AZ + 90)), math.sin(el)))
d = mathutils.Vector((math.cos(el) * math.sin(math.radians(-AZ)), -math.cos(el) * math.cos(math.radians(AZ)), math.sin(el)))
fov = 2 * math.atan(36 / 2 / cam.lens)
dist = rad / math.sin(min(fov, fov * H / W) / 2) * FIT
if FOCUS:
    fx, fy, fz = [float(v) for v in FOCUS.split(',')]
    ctr = mathutils.Vector((fx, fy, fz))
    anchor.location = ctr
    dist = float(os.environ.get('R_DIST', '1.0'))
co.location = ctr + d * dist
tc = co.constraints.new('TRACK_TO')
tc.target = anchor
tc.track_axis = 'TRACK_NEGATIVE_Z'
tc.up_axis = 'UP_Y'
scene.camera = co
cam.clip_end = 100
bpy.ops.render.render(write_still=True)
print('RENDERED', OUT)
