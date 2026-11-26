import sys
import os
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))

import importlib
import reg
import lib

MODULES = [m for m in os.environ.get('PLANE_MODULES', 'fuselage,wing,engine,gear,interior').split(',') if m]
OUT_GLB = os.environ.get('PLANE_GLB', os.path.join(ROOT, 'app', 'public', 'models', 'plane.glb'))
OUT_RAW = os.environ.get('PLANE_RAW', os.path.join(HERE, 'parts_raw.json'))

bpy.ops.wm.read_factory_settings(use_empty=True)
for name in MODULES:
    mod = importlib.import_module(name)
    mod.build()

bad = [(p['id'], round(p['vol'], 4)) for p in reg.PARTS if p['mesh'] and p['vol'] <= 0]
print('NEGVOL', bad)
if os.environ.get('PLANE_FIT'):
    import fitcheck
    fitcheck.report([p['id'] for p in reg.PARTS if p['group'] in ('cabin', 'cockpit', 'systems', 'structure') and p['id'].startswith(('left-', 'forward', 'aft', 'avionics', 'captain', 'first', 'instrument', 'overhead', 'centre', 'keel', 'passenger', 'cargo', 'cabin', 'seat', 'fuselage-frame', 'stringers'))])
reg.dump(OUT_RAW)
bpy.ops.object.select_all(action='DESELECT')
for p in reg.PARTS:
    if p['mesh']:
        p['obj'].select_set(True)
bpy.ops.export_scene.gltf(filepath=OUT_GLB, export_format='GLB', use_selection=True, export_yup=True,
                          export_apply=False, export_materials='EXPORT', export_cameras=False, export_lights=False,
                          export_normals=True, export_texcoords=False)
print('EXPORTED', OUT_GLB, len([p for p in reg.PARTS if p['mesh']]))
