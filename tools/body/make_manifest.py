import json,re,sys,collections
sys.path.insert(0,'tools/body')
exec(open('tools/body/h.py').read())
from descriptions import RULES
sel=json.load(open('tools/body/selection.json'))
geom=json.load(open('tools/body/geom_final.json'))
G=json.load(open('tools/body/groups.json'))
ORDER=['skeletal','muscular','nervous','cardiovascular','respiratory','digestive','urinary','reproductive','endocrine','lymphatic','integumentary']
LAYER={'skeletal':0,'nervous':1,'cardiovascular':2,'respiratory':2,'digestive':2,'urinary':2,'reproductive':2,'endocrine':2,'lymphatic':2,'muscular':3,'integumentary':4}
OFF={'skeletal':(0,0,-0.55),'nervous':(0,0.38,-0.32),'cardiovascular':(0,0.0,-0.08),'respiratory':(0,0.18,0.14),'digestive':(0,-0.04,0.22),'urinary':(-0.36,-0.20,0.04),'reproductive':(0,-0.50,0.16),'endocrine':(0.36,0.22,0.06),'lymphatic':(0.40,-0.02,0.12),'muscular':(0,0,0.62),'integumentary':(0,0,1.05)}
PUSH={'skeletal':(0.30,0.12,0.30),'nervous':(0.6,0.35,0.6),'cardiovascular':(0.30,0.12,0.30),'respiratory':(1.0,0.4,0.6),'digestive':(0.9,0.3,0.6),'urinary':(1.2,0.5,0.6),'reproductive':(1.4,0.8,0.6),'endocrine':(1.0,0.6,0.6),'lymphatic':(1.0,0.6,0.6),'muscular':(0.35,0.12,0.35),'integumentary':(0.2,0.05,0.2)}
PARENTS={
'skeletal':[9915,9139,9921,7591,10446,24493,24492,24491,23914,9612,23889,7574],
'muscular':[37369,37372,22470,22471,37371,37370,33531,64922,9617,22594,9619,58274,46619],
'nervous':[83874],'respiratory':[31739],'digestive':[14092]}
parts=[]
cent={}
for p in sel:
    gm=geom[p['mesh']]
    c=[(gm['min'][i]+gm['max'][i])/2 for i in range(3)]
    cent[p['mesh']]=c
gc={}
for g in ORDER:
    cs=[cent[p['mesh']] for p in sel if p['group']==g]
    gc[g]=[sum(c[i] for c in cs)/len(cs) for i in range(3)]
cnt=collections.Counter(p['fma'] for p in sel)
def sidefree(n):return re.sub(r'\s+',' ',re.sub(r'\b(left|right)\b','',n,flags=re.I)).strip().lower()
def desc(name):
    k=sidefree(name)
    for rx,d,f in RULES:
        if re.search(rx,k):return d,f
    return None,[]
def parent_for(p):
    g=p['group']
    a=anc(p['fma'])
    if g=='cardiovascular':
        nl=p['name'].lower()
        if 'FMA50720' in a or re.search(r'(artery|arteries|aorta)$',nl):return 50720
        if 'FMA50723' in a or re.search(r'(vein|vena cava)$',nl):return 50723
        return None
    for pid in PARENTS.get(g,[]):
        if f'FMA{pid}' in a:return pid
    return None
raw=[]
for p in sel:
    pid=parent_for(p)
    raw.append((p,pid))
pc=collections.Counter((p['group'],pid) for p,pid in raw if pid)
out=[];groupparts={}
for p,pid in raw:
    gm=geom[p['mesh']];c=cent[p['mesh']]
    pid_s=f"grp-FMA{pid}" if pid and pc[(p['group'],pid)]>=3 else None
    if pid_s:groupparts.setdefault((p['group'],pid_s),[]).append(c)
    g=p['group']
    k=PUSH[g];o=OFF[g]
    e=[o[i]+(c[i]-gc[g][i])*k[i] for i in range(3)]
    d,f=desc(p['name'])
    pidx=p['fma'] if cnt[p['fma']]==1 else f"{p['fma']}-{p['mesh']}"
    out.append(dict(id=pidx,mesh=p['mesh'],name=p['name'],group=g,parent=pid_s,description=d,facts=f,center=[round(x,4) for x in c],explode=[round(x,4) for x in e],layer=LAYER[g]))
for (g,pid),cs in groupparts.items():
    n=nm.get('FMA'+pid.split('FMA')[-1])
    n=n[0].upper()+n[1:]
    c=[sum(x[i] for x in cs)/len(cs) for i in range(3)]
    ex=[0,0,0]
    members=[q for q in out if q['parent']==pid and q['group']==g]
    ex=[sum(q['explode'][i] for q in members)/len(members) for i in range(3)]
    out.append(dict(id=pid,mesh="",name=n,group=g,parent=None,description=None,facts=[],center=[round(x,4) for x in c],explode=[round(x,4) for x in ex],layer=LAYER[g]))
m=dict(subject='body',title='Human body',model='/models/body.glb',units='meters',up='y',attribution='BodyParts3D, (c) The Database Center for Life Science, licensed under CC BY 4.0 (originally CC BY-SA 2.1 Japan)',
 groups=[dict(id=g,name=G[g]['name'],color=G[g]['color'],description=G[g]['description']) for g in ORDER],parts=out)
json.dump(m,open('app/public/models/body.manifest.json','w'),indent=1)
print(len(out),sum(1 for q in out if q['description']),len([q for q in out if not q['mesh']]))
mx=[max(abs(q['explode'][i]) for q in out) for i in range(3)];print('max explode abs',mx)
import collections as C
print(C.Counter(q['parent'] for q in out if q['parent']).most_common(30))
