import bpy
import os
import json
import math
import mathutils
import numpy as np
from numpy.fft import rfft2, irfft2

GLB = os.environ['R_GLB']
MANIFEST = os.environ.get('R_MANIFEST', '')
OUT = os.environ['R_OUT']
EXPLODE = float(os.environ.get('R_EXPLODE', '0'))
W = int(os.environ.get('R_W', '1800'))
H = int(os.environ.get('R_H', '1100'))
SAMPLES = int(os.environ.get('R_SAMPLES', '48'))
ENGINE = os.environ.get('R_ENGINE', 'CYCLES')
CAMDIR = [float(v) for v in os.environ.get('R_CAM', '0.25,0.62,1.0').split(',')]
FIT = float(os.environ.get('R_FIT', '1.0'))
TARGET = os.environ.get('R_TARGET', '')
BG = os.environ.get('R_BG', '#0f1626')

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
    if ob.type == 'MESH':
        for c in ob.bound_box:
            pts.append(ob.matrix_world @ mathutils.Vector(c))
lo = mathutils.Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
hi = mathutils.Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
ctr = (lo + hi) / 2
rad = (hi - lo).length / 2
if TARGET:
    tx, ty, tz = [float(v) for v in TARGET.split(',')]
    ctr = mathutils.Vector((tx, -tz, ty))
scene = bpy.context.scene
scene.render.engine = ENGINE
scene.render.resolution_x = W
scene.render.resolution_y = H
scene.render.filepath = OUT + '.raw.png'
scene.view_settings.view_transform = 'Standard'
scene.view_settings.exposure = float(os.environ.get('R_EXPOSURE', '0.0'))
if ENGINE == 'CYCLES':
    scene.cycles.samples = SAMPLES
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 6
    scene.cycles.transparent_max_bounces = 16
    scene.cycles.device = 'CPU'
else:
    scene.eevee.taa_render_samples = SAMPLES

h = BG.lstrip('#')
rgb = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
world = bpy.data.worlds.new('w')
world.use_nodes = True
bg = world.node_tree.nodes['Background']
bg.inputs['Color'].default_value = (lin[0], lin[1], lin[2], 1)
bg.inputs['Strength'].default_value = 1.0
scene.world = world


def lamp(rot, energy, col=(1, 1, 1)):
    d = bpy.data.lights.new('s', 'SUN')
    d.energy = energy
    d.angle = math.radians(20)
    d.color = col
    o = bpy.data.objects.new('s', d)
    o.rotation_euler = rot
    scene.collection.objects.link(o)


lamp((math.radians(55), 0, math.radians(20)), float(os.environ.get('R_KEY', '2.2')), (1.0, 0.96, 0.9))
lamp((math.radians(70), 0, math.radians(200)), float(os.environ.get('R_FILL', '0.8')), (0.8, 0.88, 1.0))

cam = bpy.data.cameras.new('c')
cam.lens = float(os.environ.get('R_LENS', '40'))
co = bpy.data.objects.new('c', cam)
scene.collection.objects.link(co)
cd = mathutils.Vector((CAMDIR[0], -CAMDIR[2], CAMDIR[1])).normalized()
fov = 2 * math.atan(36 / 2 / cam.lens)
dist = rad / math.sin(min(fov, fov * H / W) / 2) * FIT
co.location = ctr + cd * dist
tgt = bpy.data.objects.new('t', None)
tgt.location = ctr
scene.collection.objects.link(tgt)
tc = co.constraints.new('TRACK_TO')
tc.target = tgt
tc.track_axis = 'TRACK_NEGATIVE_Z'
tc.up_axis = 'UP_Y'
scene.camera = co
cam.clip_end = 1000
cam.clip_start = 0.01

bpy.ops.render.render(write_still=True)

img = bpy.data.images.load(OUT + '.raw.png')
w, h2 = img.size
a = np.array(img.pixels[:], dtype=np.float32).reshape(h2, w, 4)[..., :3]


def blur(x, s):
    ky = np.fft.fftfreq(x.shape[0])[:, None]
    kx = np.fft.rfftfreq(x.shape[1])[None, :]
    g = np.exp(-2 * (math.pi * s) ** 2 * (kx ** 2 + ky ** 2))
    return np.stack([irfft2(rfft2(x[..., c]) * g, s=x.shape[:2]) for c in range(3)], -1)


bright = np.clip(a - 0.92, 0, None)
glow = blur(bright, 6) * 0.9 + blur(bright, 22) * 0.9 + blur(bright, 60) * 0.7
out = np.clip(a + glow * float(os.environ.get('R_GLOW', '1.0')), 0, 1)
res = np.concatenate([out, np.ones(out.shape[:2] + (1,), dtype=np.float32)], -1)
im2 = bpy.data.images.new('final', w, h2)
im2.pixels.foreach_set(res.astype(np.float32).ravel())
im2.filepath_raw = OUT
im2.file_format = 'PNG'
im2.save()
os.remove(OUT + '.raw.png')
print('RENDERED', OUT)
