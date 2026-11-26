import bpy,json,sys,math
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:]
GLB,MAN,OUT,EXPLODE=a[0],a[1],a[2],a[3]=='1'
AZ=float(a[4]) if len(a)>4 else 25
EL=float(a[5]) if len(a)>5 else 12
man=json.load(open(MAN))
gcol={g['id']:g['color'] for g in man['groups']}
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete()
bpy.ops.import_scene.gltf(filepath=GLB)
byname={o.name.split('.')[0]:o for o in bpy.data.objects if o.type=='MESH'}
def lin(h):
    h=h.lstrip('#');c=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return [(x/12.92 if x<=0.04045 else ((x+0.055)/1.055)**2.4) for x in c]
for p in man['parts']:
    o=byname.get(p['mesh'])
    if o is None:print('missing',p['mesh']);continue
    o.color=(*lin(gcol[p['group']]),1)
    if EXPLODE:
        e=p['explode'];o.location=o.location+Vector((e[0],-e[2],e[1]))
bpy.context.view_layer.update()
mn=Vector((1e9,)*3);mx=Vector((-1e9,)*3)
for o in byname.values():
    for c in o.bound_box:
        w=o.matrix_world@Vector(c)
        mn=Vector(min(mn[i],w[i]) for i in range(3));mx=Vector(max(mx[i],w[i]) for i in range(3))
tgt=(mn+mx)/2;size=max(mx-mn)
sc=bpy.context.scene
sc.render.engine='BLENDER_WORKBENCH'
sh=sc.display.shading
sh.light='STUDIO';sh.color_type='OBJECT';sh.show_object_outline=False;sh.show_specular_highlight=True
sc.display.render_aa='8'
if not sc.world:sc.world=bpy.data.worlds.new('w')
sc.world.color=(0.09,0.11,0.17)
sc.view_settings.view_transform='Standard'
sc.render.resolution_x=1200;sc.render.resolution_y=1000
cam=bpy.data.cameras.new('c');cam.type='ORTHO';cam.ortho_scale=size*1.35
co=bpy.data.objects.new('c',cam);sc.collection.objects.link(co);sc.camera=co
az=math.radians(AZ);el=math.radians(EL);D=20
pos=tgt+Vector((math.sin(az)*math.cos(el)*D,-math.cos(az)*math.cos(el)*D,math.sin(el)*D))
co.location=pos
co.rotation_euler=(tgt-pos).to_track_quat('-Z','Y').to_euler()
cam.clip_end=100
sc.render.filepath=OUT
bpy.ops.render.render(write_still=True)
