import json,re,collections,sys
exec(open('tools/body/h.py').read())
ROOT=sys.argv[1] if len(sys.argv)>1 else '.'
byfj={m['fj']:m for m in meta}
A={m['fj']:anc(m['fma'])|{m['fma']} for m in meta}
for fj,m in byfj.items():
    if not m['name'] and fj+'M' in byfj and byfj[fj+'M']['name']:
        t=byfj[fj+'M']
        m['fma']=t['fma'];m['name']=t['name'];m['half']=True
        A[fj]=A[fj+'M']

def num(fj):return int(re.match(r'FJ(\d+)',fj).group(1))
def side_free(n):return re.sub(r'\b(left|right)\b ?','',n,flags=re.I).strip().lower()

def classify(m):
    fj=m['fj'];n=m['name'];a=A[fj];v=m['vol'];nl=n.lower()
    if not n:return None
    if n in('Skin','Hair of head','Pubic hair','Eyebrow'):return 'integumentary'
    if re.search(r'sesamoid',nl):return None
    if 'FMA5018' in a:return 'skeletal'
    if n in('Manubrium','Body of sternum','Xiphoid process'):return 'skeletal'
    if 'FMA10446' in a and 'intervertebral' in nl:return 'skeletal'
    if re.search(r'costal cartilage',nl):return 'skeletal'
    if nl in('thyroid cartilage','cricoid cartilage','epiglottis','trachea') or re.search(r'main bronchus|bronchial tree',nl):return 'respiratory'
    if nl=='diaphragm':return 'muscular'
    if re.search(r'papillary|sphincter|arytenoid|vocalis|vocal|aryepiglott|cricothyroid|uvular|levator veli|tensor veli|salpingo|stylopharyng|palatopharyng',nl):return None
    if 1383<=num(fj)<=1601 and not re.search(r'membrane|ligament|retinaculum|linea alba|tendinous arch|intermediate tendon|tendon of|ganglion|nerve|artery|vein|choroid|sclera|cornea|lens|iris|retina|vitreous|trochlea|check|lacrimal|eyelid|common tendinous|canal|rectus$|oblique$|levator palpebrae',nl):
        return 'muscular'
    if re.search(r'extra-ocular',nl):return None
    if 'FMA5022' in a and v>=1.0 and not re.search(r'cardiac|ventricle|atrium',nl):return 'muscular'
    if re.search(r'levator ani|coccygeus|iliococcygeus|pubococcygeus|puborectalis',nl) and 'arch' not in nl:return 'muscular'
    if nl in('tongue','esophagus','stomach','duodenum','appendix','ascending colon','transverse colon','descending colon','rectum','gallbladder','pancreas','ileocecal junction','common hepatic duct') or re.search(r'part of (jejunum|ileum)',nl) or re.search(r'submandibular gland',nl):return 'digestive'
    if re.search(r'hepatovenous segment|caudate lobe of liver',nl):return 'digestive'
    if nl in('wall of ventricle','wall of left atrium','wall of right atrium'):return 'cardiovascular'
    if nl in('arch of aorta','ascending aorta','descending aorta','pulmonary trunk','superior vena cava','inferior vena cava','azygos vein','coronary sinus','great cardiac vein','hepatic portal vein','pre-hepatic portal vein') or fj in('FJ2631','FJ2723'):return 'cardiovascular'
    if re.search(r'kidney|ureter$|urinary bladder|urethra',nl):return 'urinary'
    if re.search(r'testis|epididymis|deferent duct|seminal vesicle|prostate|corpus cavernosum|corpus spongiosum|glans penis',nl):return 'reproductive'
    if re.search(r'pituitary|pineal|adrenal gland',nl):return 'endocrine'
    if re.search(r'thymus|^spleen$',nl):return 'lymphatic'
    if 'FMA50720' in a or 'FMA50723' in a or re.search(r'(artery|vein|arteries)$',nl):
        isart='FMA50720' in a or nl.endswith('artery') or nl.endswith('arteries')
        if re.search(r'segmental|lobar|branch|part of|recurrent|genicular|epigastric|phrenic|testicular|colic|lumbar|circumflex|thoraco-acromial|lingular|tributary|gluteal|iliolumbar|musculophrenic|sigmoid|perforating|digital|metacarpal|network|arch$|^set of|plantar|dorsal|trunk of|anterior intercostal|hepatic artery|gastro|mesenteric vein|cystic|ethmoid|temporal|cerebral|cerebell|basilar|communicating|ophthalmic|facial|occipital|maxillary|lingual|thyroid|vertebral|pharyngeal|choroidal|labyrinth|callos|callosal|pericallosal|orbit|frontopolar|striate|ciliary|callosomarginal|prefrontal|parietal|rolandic|precentral|central|angular|insular|artery of|marginal|supra|infra|posterior communicating|callosum',nl):
            ok=False
        else:ok=True
        if nl=='superior mesenteric artery' or nl=='celiac artery' or nl=='inferior mesenteric artery' or nl=='splenic artery' or nl=='splenic vein' or nl=='superior mesenteric vein' or nl=='inferior mesenteric vein' or 'vertebral artery' in nl or 'internal carotid' in nl:ok=True
        if nl=='posterior intercostal arteries':ok=True
        if ok and v>=(0.8 if isart else 0.9):return 'cardiovascular'
        return None
    if re.search(r'pulmonary (artery|vein)$',nl) and 'segmental' not in nl:return 'cardiovascular'
    if re.search(r'gyrus|lobule|occipital lobe|^cerebellum|medulla oblongata|^pons$|^midbrain$|corpus callosum|(?<!hypo)thalamus|optic (nerve|chiasm|tract)|orbital gyrus',nl) and 'stria' not in nl and 'brachium' not in nl:return 'nervous'
    return None

sel=[]
for m in meta:
    g=classify(m)
    if g:
        sel.append(dict(m,group=g))

def iou(a,b):
    lo=[max(a[i],b[i]) for i in range(3)];hi=[min(a[i+3],b[i+3]) for i in range(3)]
    if any(h<=l for l,h in zip(lo,hi)):return 0
    inter=1
    for l,h in zip(lo,hi):inter*=h-l
    va=1;vb=1
    for i in range(3):va*=a[i+3]-a[i];vb*=b[i+3]-b[i]
    return inter/(va+vb-inter)
sel.sort(key=lambda m:-m['vol'])
keep=[]
for m in sel:
    if any(k['group']==m['group'] and k['fma']==m['fma'] and iou(k['b'],m['b'])>0.9 for k in keep):continue
    if any(k['group']==m['group'] and k['fma']!=m['fma'] and iou(k['b'],m['b'])>0.9 and k['name'].split()[-1]==m['name'].split()[-1] for k in keep):continue
    keep.append(m)
sel=keep
drop_fj={'FJ1931','FJ1932'}
sel=[m for m in sel if m['fj'] not in drop_fj]
drop_names=['White matter']
sel=[m for m in sel if not (m['group']=='nervous' and 'insula' in m['name'].lower())]
byc=collections.defaultdict(list)
for m in sel:byc[(m['group'],m['fma'])].append(m)
parts=[]
HEART={'FMA13884','FMA9531','FMA9457'}
LIVER=lambda m:m['group']=='digestive' and re.search(r'hepatovenous|caudate lobe of liver',m['name'],re.I)
done=set()
def mk(members,fma,name,group):
    members=sorted(members,key=lambda x:-x['vol'])
    return dict(fma=fma,name=name,group=group,mesh=members[0]['fj'],members=[x['fj'] for x in members],vol=sum(x['vol'] for x in members),nf=sum(x['nf'] for x in members),b=[min(x['b'][i] for x in members) if i<3 else max(x['b'][i] for x in members) for i in range(6)])
heart=[m for m in sel if m['fma'] in HEART]
if heart:parts.append(mk(heart,'FMA7088','Heart','cardiovascular'))
liv=[m for m in sel if LIVER(m)]
if liv:parts.append(mk(liv,'FMA7197','Liver','digestive'))
used={m['fj'] for m in heart+liv}
for (g,f),ms in byc.items():
    ms=[m for m in ms if m['fj'] not in used]
    if not ms:continue
    ms.sort(key=lambda x:-x['vol'])
    parts.append(mk(ms,f,ms[0]['name'],g))
def cap(n):return n[0].upper()+n[1:]
thr={'muscular':1.0}
out=[]
for p in parts:
    p['name']=cap(p['name'])
    if p['group']=='muscular' and p['vol']<1.0:continue
    out.append(p)
json.dump(out,open('tools/body/selection.json','w'),indent=0)
c=collections.Counter(p['group'] for p in out)
print(len(out),c,sum(p['nf'] for p in out))
for g in c:
    print('==',g)
    print('; '.join(f"{p['mesh'][2:]}:{p['name']}({round(p['vol'],1)}{',x'+str(len(p['members'])) if len(p['members'])>1 else ''})" for p in sorted(out,key=lambda p:p['mesh']) if p['group']==g))
