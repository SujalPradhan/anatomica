import bpy
import os
import json
import math
import mathutils

GLB = os.environ['R_GLB']
MANIFEST = os.environ.get('R_MANIFEST', '')
OUT = os.environ['R_OUT']
EXPLODE = float(os.environ.get('R_EXPLODE', '0'))
VIEW = os.environ.get('R_VIEW', '3q')
W = int(os.environ.get('R_W', '1600'))
H = int(os.environ.get('R_H', '1000'))
SAMPLES = int(os.environ.get('R_SAMPLES', '48'))
FOCUS = os.environ.get('R_FOCUS', '')

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=GLB)

if MANIFEST and EXPLODE > 0:
    man = json.load(open(MANIFEST))
    ex = {p['mesh']: p['explode'] for p in man['parts'] if p['mesh']}
    for ob in bpy.data.objects:
        if ob.type == 'MESH' and ob.name in ex:
            d = ex[ob.name]
            ob.location = mathutils.Vector((d[0] * EXPLODE, -d[2] * EXPLODE, d[1] * EXPLODE))
pts = []
for ob in bpy.data.objects:
    if ob.type == 'MESH' and not ob.hide_render:
        for c in ob.bound_box:
            pts.append(ob.matrix_world @ mathutils.Vector(c))
lo = mathutils.Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
hi = mathutils.Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
ctr = (lo + hi) / 2
rad = (hi - lo).length / 2

scene = bpy.context.scene
scene.render.engine = os.environ.get('R_ENGINE', 'BLENDER_EEVEE')
scene.render.resolution_x = W
scene.render.resolution_y = H
scene.render.filepath = OUT
scene.view_settings.view_transform = 'Standard'
scene.view_settings.look = 'None'
scene.view_settings.exposure = float(os.environ.get('R_EXPOSURE', '-0.2'))
try:
    scene.eevee.taa_render_samples = SAMPLES
except Exception:
    pass
if scene.render.engine == 'CYCLES':
    scene.cycles.samples = SAMPLES
    scene.cycles.use_denoising = True

world = bpy.data.worlds.new('w')
world.use_nodes = True
bg = world.node_tree.nodes['Background']
bg.inputs['Color'].default_value = (0.82, 0.85, 0.9, 1)
bg.inputs['Strength'].default_value = 1.0
scene.world = world

def sun(rot, energy):
    d = bpy.data.lights.new('s', 'SUN')
    d.energy = energy
    d.angle = math.radians(12)
    o = bpy.data.objects.new('s', d)
    o.rotation_euler = rot
    scene.collection.objects.link(o)

sun((math.radians(50), math.radians(10), math.radians(-35)), 3.2)
sun((math.radians(60), math.radians(-20), math.radians(140)), 1.2)

cam = bpy.data.cameras.new('c')
cam.lens = float(os.environ.get('R_LENS', '45'))
co = bpy.data.objects.new('c', cam)
scene.collection.objects.link(co)
dirs = {
    '3q': (0.85, 0.62, 0.42),
    '3qr': (0.85, -0.62, 0.42),
    'side': (0.0, 1.0, 0.08),
    'top': (0.0, 0.01, 1.0),
    'front': (1.0, 0.0, 0.12),
    'rear': (-0.8, 0.6, 0.35),
    'low': (0.8, 0.6, -0.15),
}
d = mathutils.Vector(dirs[VIEW]).normalized()
fov = 2 * math.atan(36 / 2 / cam.lens)
fit = float(os.environ.get('R_FIT', '0.5'))
dist = rad / math.sin(min(fov, fov * H / W * 1.0) / 2) * fit
if FOCUS:
    fx, fy, fz = [float(v) for v in FOCUS.split(',')]
    ctr = mathutils.Vector((fx, fy, fz))
    dist = float(os.environ.get('R_DIST', '12'))
co.location = ctr + d * dist
tgt = bpy.data.objects.new('t', None)
tgt.location = ctr
scene.collection.objects.link(tgt)
tc = co.constraints.new('TRACK_TO')
tc.target = tgt
tc.track_axis = 'TRACK_NEGATIVE_Z'
tc.up_axis = 'UP_Y'
scene.camera = co
cam.clip_end = 1000

bpy.ops.render.render(write_still=True)
print('RENDERED', OUT)
