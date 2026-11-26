import json,collections
D='data/bp3d/'
meta=json.load(open('tools/body/meta.json'))
par=collections.defaultdict(set);nm={}
for l in open(D+'isa_inclusion_relation_list.txt').read().splitlines()[1:]:
    p=l.split('\t');par[p[2]].add(p[0]);nm[p[0]]=p[1];nm[p[2]]=p[3]
def anc(c):
    s=set();st=[c]
    while st:
        x=st.pop()
        for p in par.get(x,()):
            if p not in s:s.add(p);st.append(p)
    return s
