import bpy
import os
import json
import math
import mathutils

GLB = os.environ['R_GLB']
MANIFEST = os.environ.get('R_MANIFEST', '')
OUT = os.environ['R_OUT']
EXPLODE = float(os.environ.get('R_EXPLODE', '0'))
W = int(os.environ.get('R_W', '1600'))
H = int(os.environ.get('R_H', '1000'))
SAMPLES = int(os.environ.get('R_SAMPLES', '48'))
ENGINE = os.environ.get('R_ENGINE', 'BLENDER_EEVEE')
FIT = float(os.environ.get('R_FIT', '0.5'))
VIEW = os.environ.get('R_VIEW', '1,0.55,1')
HIDE = [h for h in os.environ.get('R_HIDE', '').split(',') if h]

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=GLB)

for ob in bpy.data.objects:
    if ob.type != 'MESH' or not ob.data.color_attributes:
        continue
    ca = ob.data.color_attributes[0].name
    for m in ob.data.materials:
        nt = m.node_tree
        bsdf = nt.nodes.get('Principled BSDF')
        if bsdf is None:
            continue
        for l in list(bsdf.inputs['Base Color'].links):
            nt.links.remove(l)
        an = nt.nodes.new('ShaderNodeAttribute')
        an.attribute_name = ca
        nt.links.new(an.outputs['Color'], bsdf.inputs['Base Color'])

if MANIFEST and EXPLODE > 0:
    man = json.load(open(MANIFEST))
    ex = {p['mesh']: p['explode'] for p in man['parts'] if p['mesh']}
    for ob in bpy.data.objects:
        if ob.type == 'MESH' and ob.name in ex:
            d = ex[ob.name]
            ob.location = mathutils.Vector((d[0] * EXPLODE, -d[2] * EXPLODE, d[1] * EXPLODE))
for ob in bpy.data.objects:
    if ob.type == 'MESH' and ob.name in HIDE:
        ob.hide_render = True
bpy.context.view_layer.update()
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
scene.render.engine = ENGINE
scene.render.resolution_x = W
scene.render.resolution_y = H
scene.render.filepath = OUT
scene.view_settings.view_transform = 'Standard'
scene.view_settings.exposure = float(os.environ.get('R_EXPOSURE', '0.0'))
if ENGINE == 'CYCLES':
    scene.cycles.samples = SAMPLES
    scene.cycles.use_denoising = True
else:
    try:
        scene.eevee.taa_render_samples = SAMPLES
    except Exception:
        pass

world = bpy.data.worlds.new('w')
world.use_nodes = True
nt = world.node_tree
for n in list(nt.nodes):
    nt.nodes.remove(n)
out = nt.nodes.new('ShaderNodeOutputWorld')
bg_cam = nt.nodes.new('ShaderNodeBackground')
bg_cam.inputs['Color'].default_value = (0.0048, 0.0080, 0.0194, 1)
bg_amb = nt.nodes.new('ShaderNodeBackground')
bg_amb.inputs['Color'].default_value = (0.45, 0.55, 0.8, 1)
bg_amb.inputs['Strength'].default_value = float(os.environ.get('R_AMB', '0.55'))
lp = nt.nodes.new('ShaderNodeLightPath')
mx = nt.nodes.new('ShaderNodeMixShader')
nt.links.new(lp.outputs['Is Camera Ray'], mx.inputs['Fac'])
nt.links.new(bg_amb.outputs['Background'], mx.inputs[1])
nt.links.new(bg_cam.outputs['Background'], mx.inputs[2])
nt.links.new(mx.outputs['Shader'], out.inputs['Surface'])
scene.world = world


def sun(rot, energy, color=(1, 1, 1)):
    d = bpy.data.lights.new('s', 'SUN')
    d.energy = energy
    d.color = color
    d.angle = math.radians(10)
    o = bpy.data.objects.new('s', d)
    o.rotation_euler = rot
    scene.collection.objects.link(o)


sun((math.radians(55), math.radians(0), math.radians(40)), 3.4, (1.0, 0.97, 0.92))
sun((math.radians(70), math.radians(0), math.radians(-120)), 1.3, (0.6, 0.75, 1.0))
sun((math.radians(100), math.radians(0), math.radians(160)), 1.0, (0.7, 0.8, 1.0))

cam = bpy.data.cameras.new('c')
cam.lens = 45
co = bpy.data.objects.new('c', cam)
scene.collection.objects.link(co)
gx, gy, gz = [float(v) for v in VIEW.split(',')]
d = mathutils.Vector((gx, -gz, gy)).normalized()
fov = 2 * math.atan(36 / 2 / cam.lens)
dist = rad / math.sin(min(fov, fov * H / W) / 2) * FIT
FOCUS = os.environ.get('R_FOCUS', '')
if FOCUS:
    fx, fy, fz = [float(v) for v in FOCUS.split(',')]
    ctr = mathutils.Vector((fx, -fz, fy))
    dist = float(os.environ.get('R_DIST', '2'))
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
