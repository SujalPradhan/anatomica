import json,sys
ROOT=sys.argv[1]
sys.path.insert(0,ROOT+'/tools/levels-bp3d')
import defs,explode
L=defs.build(ROOT)
for key,lv in L.items():
    geom=json.load(open(ROOT+'/tools/levels-bp3d/work/'+key+'_geom.json'))
    cen={p['id']:[(geom[p['mesh']]['min'][i]+geom[p['mesh']]['max'][i])/2 for i in range(3)] for p in lv['parts']}
    ex=explode.FUNCS[key](lv['parts'],cen)
    parts=[]
    for p in lv['parts']:
        d=dict(id=p['id'],mesh=p['mesh'],name=p['name'],group=p['group'],parent=None,description=p['desc'],facts=p['facts'],center=[round(x,4) for x in cen[p['id']]],explode=[round(x,4) for x in ex[p['id']]],layer=p['layer'])
        if p['drill']:d['drill']=p['drill']
        parts.append(d)
    m=dict(subject=key,parentLevel=lv['parentLevel'],scale=lv['scale'],title=lv['title'],model='/models/'+key+'.glb',units='meters',up='y',attribution=defs.ATTR,groups=lv['groups'],parts=parts)
    json.dump(m,open(ROOT+'/app/public/models/'+key+'.manifest.json','w'),indent=1)
    print(key,len(parts))
