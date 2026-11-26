def side(id):
    if id.endswith('-right') or '-right-' in id:return -1
    if id.endswith('-left') or '-left-' in id:return 1
    return 0

def add(*vs):
    return [sum(v[i] for v in vs) for i in range(3)]

def rad(c,C,k):
    return [(c[i]-C[i])*k[i] for i in range(3)]

def sx(id,off):
    s=side(id) or 1
    return [off[0]*s,off[1],off[2]]

def head(parts,cen):
    C=[0,0.5,0]
    out={}
    for p in parts:
        id=p['id'];c=cen[id];g=p['group']
        if id=='mandible':e=[0,-0.32,0.2]
        elif id=='teeth':e=[0,-0.15,0.4]
        elif id=='hyoid-bone':e=[0,-0.3,0.0]
        elif g=='skeleton':e=add(rad(c,C,[0.8,0.5,0.7]),[0,0.05,0])
        elif g=='brain':
            e=add([0,0.4,0],rad(c,[0,0.5,0],[0.8,0.4,0.7]))
            if id=='cerebellum':e=add(e,[0,0,-0.25])
            if id=='brainstem':e=add(e,[0,-0.15,-0.05])
        elif g=='eye':
            if 'optic-chiasm'==id:e=[0,0.15,0.3]
            elif 'optic-nerve' in id:e=sx(id,[0.1,0.1,0.35])
            else:e=sx(id,[0.25,0,0.45])
        elif g=='muscle' and any(k in id for k in('rectus','oblique')):
            ec=cen['eyeball-'+id.split('-')[-1]]
            e=add(sx(id,[0.25,0,0.45]),rad(c,ec,[1.4,1.4,0.5]))
        elif id=='tongue':e=[0,-0.25,0.35]
        elif g=='muscle':e=add([0,-0.3,0.2],rad(c,[0,0.5,0],[0.4,0.2,0.4]))
        else:e=add([0,0.05,-0.3],rad(c,[0,0.55,0],[0.8,0.4,0.7]))
        out[id]=e
    return out

def eye(parts,cen):
    E=cen['vitreous-body']
    z={'cornea':1.2,'anterior-chamber':0.85,'iris':0.6,'lens':0.4,'zonule':0.2,'vitreous-body':0,'retina':-0.3,'choroid':-0.6,'sclera':-0.9,'optic-nerve':-1.0}
    out={}
    for p in parts:
        id=p['id']
        if id in z:e=[0,0,z[id]]
        else:
            c=cen[id]
            e=[(c[0]-E[0])*1.1,(c[1]-E[1])*1.1,-0.95]
        out[id]=e
    return out

def brain(parts,cen):
    C=[0,0.5,0]
    lobe={'frontal':[0,0.05,0.25],'parietal':[0,0.3,-0.05],'temporal':[0.22,-0.2,0.05],'occipital':[0,0.05,-0.28],'limbic':[0,0.0,0],'deep':[0,0,0],'ventricles':[0,0.1,0],'brainstem':[0,-0.3,-0.05],'cerebellum':[0,-0.15,-0.35]}
    out={}
    for p in parts:
        id=p['id'];c=cen[id];g=p['group']
        if g in('frontal','parietal','temporal','occipital'):e=add(sx(id,lobe[g]),rad(c,C,[0.65,0.4,0.55]))
        elif g=='limbic':e=add(sx(id,[0.2,0.0,0]),rad(c,C,[0.8,0.4,0.6]))
        elif g=='deep':
            if 'optic' in id:e=add([0,-0.1,0.35],rad(c,C,[0.6,0.2,0.4]))
            else:e=add([0,0.1,0],rad(c,C,[0.7,0.4,0.7]))
        elif g=='ventricles':e=add([0,0.25,0],rad(c,C,[0.6,0.4,0.6]))
        else:e=add(lobe[g],rad(c,C,[0.3,0.3,0.3]))
        out[id]=e
    return out

def heart(parts,cen):
    C=[0,0.65,0]
    off={'right-atrium':[-0.4,0.3,-0.1],'left-atrium':[0.25,0.35,-0.5],'right-ventricle':[-0.2,-0.15,0.5],'left-ventricle':[0.5,-0.3,0.0]}
    vm={'tricuspid-valve':[-0.3,0.1,0.15],'mitral-valve':[0.35,0.0,-0.1],'aortic-valve':[0.1,0.35,-0.15],'pulmonary-valve':[-0.05,0.4,0.4]}
    out={}
    for p in parts:
        id=p['id'];c=cen[id];g=p['group']
        if id in off:e=off[id]
        elif g=='valves':e=vm[id]
        elif g=='papillary':e=add(off['right-ventricle'] if 'right' in id else off['left-ventricle'],[0,-0.05,0])
        elif g=='arteries':e=add([0,0.35,0],rad(c,C,[0.8,0.5,0.8]))
        elif g=='veins':e=add([0,0.1,0],rad(c,C,[1.0,0.6,1.0]))
        else:e=add([0,0.0,0.15],rad(c,C,[1.0,0.9,1.0]))
        out[id]=e
    return out

FUNCS=dict(head=head,eye=eye,brain=brain,heart=heart)
