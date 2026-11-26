import os,re,json,sys
D=sys.argv[1]
out=[]
for f in sorted(os.listdir(D+'/isa/isa_BP3D_4.0_obj_99')):
    if not f.endswith('.obj'):continue
    h={}
    nf=0
    with open(D+'/isa/isa_BP3D_4.0_obj_99/'+f) as fh:
        for l in fh:
            if l.startswith('#'):
                m=re.match(r'# (Concept ID|English name|Bounds\(mm\)|Volume\(cm3\)) ?: (.*)',l)
                if m:h[m.group(1)]=m.group(2).strip()
            elif l.startswith('f '):nf+=1
    b=[float(x) for x in re.findall(r'-?\d+\.?\d*',h['Bounds(mm)'])]
    out.append(dict(fj=f[:-4],fma=h['Concept ID'],name=h['English name'],b=b,vol=float(h['Volume(cm3)']),nf=nf))
json.dump(out,open(sys.argv[2],'w'))
print(len(out),sum(o['nf'] for o in out))
