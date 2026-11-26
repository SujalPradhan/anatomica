import bpy,json,sys,math
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:]
ROOT,GLB,OUT,EXPLODE,HIDE,SCALE=a[0],a[1],a[2],a[3]=='1',a[4].split(','),float(a[5])
AZ=float(a[6]) if len(a)>6 else 30
EL=float(a[7]) if len(a)>7 else 12
man=json.load(open(ROOT+'/app/public/models/body.manifest.json'))
gcol={g['id']:g['color'] for g in man['groups']}
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete()
bpy.ops.import_scene.gltf(filepath=GLB)
byname={o.name.split('.')[0]:o for o in bpy.data.objects if o.type=='MESH'}
def lin(h):
    h=h.lstrip('#');c=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return [(x/12.92 if x<=0.04045 else ((x+0.055)/1.055)**2.4) for x in c]
for p in man['parts']:
    if not p['mesh']:continue
    o=byname.get(p['mesh'])
    if o is None:print('missing',p['mesh']);continue
    if p['group'] in HIDE:
        o.hide_render=True;o.hide_viewport=True;continue
    o.color=(*lin(gcol[p['group']]),1)
    if EXPLODE:
        e=p['explode'];o.location=o.location+Vector((e[0],-e[2],e[1]))
sc=bpy.context.scene
sc.render.engine='BLENDER_WORKBENCH'
sh=sc.display.shading
sh.light='STUDIO';sh.color_type='OBJECT';sh.show_object_outline=False;sh.show_specular_highlight=True
sc.display.render_aa='8'
if not sc.world:sc.world=bpy.data.worlds.new('w')
sc.world.color=(0.94,0.94,0.93)
sc.render.film_transparent=False
sc.view_settings.view_transform='Standard'
sc.render.resolution_x=1200;sc.render.resolution_y=1500
cam=bpy.data.cameras.new('c');cam.type='ORTHO';cam.ortho_scale=SCALE
co=bpy.data.objects.new('c',cam);sc.collection.objects.link(co);sc.camera=co
az=math.radians(AZ);el=math.radians(EL);D=12
tgt=Vector((0,0.0,0.88 if not EXPLODE else 0.95))
pos=tgt+Vector((math.sin(az)*math.cos(el)*D,-math.cos(az)*math.cos(el)*D,math.sin(el)*D))
co.location=pos
d=tgt-pos
co.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
sc.render.filepath=OUT
bpy.ops.render.render(write_still=True)
