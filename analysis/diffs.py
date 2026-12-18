import sys,collections; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/analysis')
from align import *
r={int(k):v for k,v in json.load(open(R+'../align.json')).items()}
st=collections.Counter(); pairs=[]
for n in sorted(F):
    if r[n] not in M or not F[n][0]: st['none']+=1; continue
    a,b=F[n][0],M[r[n]][0]; la,lb=[norm(x) for x in a.values()],[norm(x) for x in b.values()]
    sh=len(set(la)&set(lb))/max(len(set(la)),1)
    k='identical' if set(la)==set(lb) else 'high' if sh>.7 else 'mid' if sh>.3 else 'low'
    st[k]+=1; pairs.append((n,r[n],k,len(la),len(lb)))
print(st)
for q in('mid','low'): print(q,[(p[0],p[1],p[3],p[4]) for p in pairs if p[2]==q])
