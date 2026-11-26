import bpy,bmesh,json,sys,os
import numpy as np
a=sys.argv[sys.argv.index('--')+1:]
ROOT,LEVEL=a[0],a[1]
sys.path.insert(0,ROOT+'/tools/levels-bp3d')
import defs
lv=defs.build(ROOT)[LEVEL]
OBJD=ROOT+'/data/bp3d/isa/isa_BP3D_4.0_obj_99/'
WORK=ROOT+'/tools/levels-bp3d/work'
os.makedirs(WORK,exist_ok=True)
S=lv['scale_factor']

def reindex(v,f):
    u,inv=np.unique(f.ravel(),return_inverse=True)
    return v[u],inv.reshape(-1,3)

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
    f=f[:,0::2][:,:3]-1 if k==3 else f[:,:3]-1
    v,f=reindex(v,f)
    n=len(v)
    lab=np.arange(n)
    for _ in range(5000):
        m=lab[f].min(1)
        new=lab.copy()
        for k in range(3):np.minimum.at(new,f[:,k],m)
        new=new[new]
        if (new==lab).all():break
        lab=new
    fl=lab[f[:,0]]
    cnt=np.bincount(fl,minlength=n)
    big=cnt.max()
    if big>2000:
        keep=cnt[fl]>=40
        if not keep.all():
            v,f=reindex(v,f[keep])
    return v,f

def geom(p):
    if p.get('split'):
        src,ca,cb,side=p['split']
        v,f=load(src)
        va,_=load(ca);vb,_=load(cb)
        cen=v[f].mean(1)
        def dmin(c,pts):
            out=np.empty(len(c))
            for i in range(0,len(c),2000):
                d=((c[i:i+2000,None,:]-pts[None,:,:])**2).sum(2)
                out[i:i+2000]=d.min(1)
            return out
        da=dmin(cen,va);db=dmin(cen,vb)
        keep=(da<db) if side==0 else (db<=da)
        v,f=reindex(v,f[keep])
        return v,f
    vs=[];fs=[];off=0
    for fj in p['fjs']:
        v,f=load(fj)
        vs.append(v);fs.append(f+off);off+=len(v)
    return np.concatenate(vs),np.concatenate(fs)

data={}
allmin=np.array([1e18]*3);allmax=np.array([-1e18]*3)
for p in lv['parts']:
    v,f=geom(p)
    data[p['id']]=(v,f)
    allmin=np.minimum(allmin,v.min(0));allmax=np.maximum(allmax,v.max(0))
xc=(allmin[0]+allmax[0])/2;yc=(allmin[1]+allmax[1])/2;zmin=allmin[2]
nfs={k:len(f) for k,(v,f) in data.items()}
TARGET=lv['tris']
def ratio_for(r):
    return sum(min(n,max(n*r,min(n,300))) for n in nfs.values())
lo,hi=0.0,1.0
for _ in range(40):
    mid=(lo+hi)/2
    if ratio_for(mid)>TARGET:hi=mid
    else:lo=mid
R=lo
print('ratio',R,ratio_for(R))

bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete()
mats={}
for g in lv['groups']:
    h=g['color'].lstrip('#');c=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    lin=[(x/12.92 if x<=0.04045 else ((x+0.055)/1.055)**2.4) for x in c]
    m=bpy.data.materials.new('mat_'+g['id']);m.use_nodes=True
    b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*lin,1);b.inputs['Roughness'].default_value=0.5;b.inputs['Metallic'].default_value=0.0
    m.diffuse_color=(*lin,1)
    mats[g['id']]=m
info={}
total=0
for p in lv['parts']:
    v,f=data[p['id']]
    v=np.stack([(v[:,0]-xc)*S/1000,(v[:,1]-yc)*S/1000,(v[:,2]-zmin)*S/1000],1)
    me=bpy.data.meshes.new(p['mesh'])
    me.from_pydata(v.astype(np.float32).tolist(),[],f.tolist())
    me.validate()
    ob=bpy.data.objects.new(p['mesh'],me)
    bpy.context.collection.objects.link(ob)
    ob.data.materials.append(mats[p['group']])
    n=nfs[p['id']]
    tgt=min(n,max(n*R,min(n,300)))
    if len(p['fjs'])>1:
        bm=bmesh.new();bm.from_mesh(me)
        bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=0.00005*S)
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
    info[p['mesh']]=dict(min=[float(mn[0]),float(mn[2]),float(-mx[1])],max=[float(mx[0]),float(mx[2]),float(-mn[1])],tris=tris)
print('TOTAL TRIS',total)
json.dump(info,open(WORK+'/'+LEVEL+'_geom.json','w'))
bpy.ops.export_scene.gltf(filepath=WORK+'/'+LEVEL+'_raw.glb',export_format='GLB',export_yup=True,export_normals=True,export_materials='EXPORT',export_apply=False,export_cameras=False,export_lights=False,export_texcoords=False,export_draco_mesh_compression_enable=False)
