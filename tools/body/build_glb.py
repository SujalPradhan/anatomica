import bpy,bmesh,json,sys,os,math
import numpy as np
ROOT=sys.argv[sys.argv.index('--')+1]
TARGET=int(sys.argv[sys.argv.index('--')+2]) if len(sys.argv)>sys.argv.index('--')+2 else 1100000
OBJD=ROOT+'/data/bp3d/isa/isa_BP3D_4.0_obj_99/'
sel=json.load(open(ROOT+'/tools/body/selection.json'))
COL=json.load(open(ROOT+'/tools/body/groups.json'))
skin=[p for p in sel if p['name']=='Skin'][0]
xc=(skin['b'][0]+skin['b'][3])/2
yc=(skin['b'][1]+skin['b'][4])/2
zmin=min(p['b'][2] for p in sel)

def load(fj):
    V=[];F=[]
    with open(OBJD+fj+'.obj') as fh:
        for l in fh:
            if l[0]=='v' and l[1]==' ':V.append(l[2:])
            elif l[0]=='f':F.append(l[2:])
    v=np.array(' '.join(V).split(),dtype=np.float64).reshape(-1,3)
    toks=' '.join(F).replace('//',' ').split()
    f=np.array(toks,dtype=np.int64)
    n=len(F)
    f=f.reshape(n,-1)
    k=f.shape[1]//2
    f=f[:,0::2][:,:3]-1 if k==3 else None
    return v,f

def ratio_for(r):
    return sum(min(p['nf'],max(p['nf']*r,min(p['nf'],300))) for p in sel)
lo,hi=0.0,1.0
for _ in range(40):
    mid=(lo+hi)/2
    if ratio_for(mid)>TARGET:hi=mid
    else:lo=mid
R=lo
print('ratio',R,ratio_for(R))

bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete()
mats={}
for g in COL:
    h=COL[g]['color'].lstrip('#');c=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    lin=[(x/12.92 if x<=0.04045 else ((x+0.055)/1.055)**2.4) for x in c]
    m=bpy.data.materials.new('mat_'+g);m.use_nodes=True
    b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*lin,1);b.inputs['Roughness'].default_value=0.55;b.inputs['Metallic'].default_value=0.0
    m.diffuse_color=(*lin,1)
    mats[g]=m
info={}
total=0
for p in sel:
    vs=[];fs=[];off=0
    for fj in p['members']:
        v,f=load(fj)
        vs.append(v);fs.append(f+off);off+=len(v)
    v=np.concatenate(vs);f=np.concatenate(fs)
    v=np.stack([(v[:,0]-xc)/1000,(v[:,1]-yc)/1000,(v[:,2]-zmin)/1000],1)
    me=bpy.data.meshes.new(p['mesh'])
    me.from_pydata(v.astype(np.float32).tolist(),[],f.tolist())
    me.validate()
    ob=bpy.data.objects.new(p['mesh'],me)
    bpy.context.collection.objects.link(ob)
    ob.data.materials.append(mats[p['group']])
    tgt=min(p['nf'],max(p['nf']*R,min(p['nf'],300)))
    if len(p['members'])>1:
        bm=bmesh.new();bm.from_mesh(me)
        bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=0.00005)
        bm.to_mesh(me);bm.free()
    nf=len(me.polygons)
    if tgt<nf*0.98:
        bpy.context.view_layer.objects.active=ob
        for o in bpy.context.selected_objects:o.select_set(False)
        ob.select_set(True)
        md=ob.modifiers.new('d','DECIMATE');md.ratio=max(0.001,tgt/nf);md.use_collapse_triangulate=True
        bpy.ops.object.modifier_apply(modifier='d')
    me=ob.data
    for pl in me.polygons:pl.use_smooth=True
    me.update()
    co=np.empty(len(me.vertices)*3,dtype=np.float32);me.vertices.foreach_get('co',co);co=co.reshape(-1,3)
    mn=co.min(0);mx=co.max(0)
    tris=sum(len(pl.vertices)-2 for pl in me.polygons)
    total+=tris
    gmn=[float(mn[0]),float(mn[2]),float(-mx[1])];gmx=[float(mx[0]),float(mx[2]),float(-mn[1])]
    info[p['mesh']]=dict(min=gmn,max=gmx,tris=tris)
print('TOTAL TRIS',total)
json.dump(info,open(ROOT+'/tools/body/geom.json','w'))
bpy.ops.export_scene.gltf(filepath=ROOT+'/tools/body/body_raw.glb',export_format='GLB',export_yup=True,export_normals=True,export_materials='EXPORT',export_apply=False,export_cameras=False,export_lights=False,export_texcoords=False,export_draco_mesh_compression_enable=False)
