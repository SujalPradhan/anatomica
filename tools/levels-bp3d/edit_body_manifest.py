import json,sys
ROOT=sys.argv[1]
sys.path.insert(0,ROOT+'/tools/levels-bp3d')
import defs
L=defs.build(ROOT)
path=ROOT+'/app/public/models/body.manifest.json'
m=json.load(open(path))
heart_fj=set()
for p in L['heart']['parts']:
    heart_fj.update(f for f in p['fjs'])
    if p.get('split'):heart_fj.add(p['split'][0])
heart_fj.update(['FJ2428'])
head_fj=set()
for p in L['head']['parts']:
    if p['group'] in('skeleton','brain','eye') and p['id']!='hyoid-bone' or 'rectus' in p['id'] or 'oblique' in p['id']:
        head_fj.update(p['fjs'])
n_head=n_heart=0
for p in m['parts']:
    p.pop('drill',None)
    if not p['mesh']:continue
    if p['mesh'] in heart_fj or p['id']=='FMA7088':
        p['drill']='heart';n_heart+=1
    elif p['group']=='nervous' or p['mesh'] in head_fj:
        p['drill']='head';n_head+=1
json.dump(m,open(path,'w'),indent=1)
print('body drill head',n_head,'heart',n_heart)
