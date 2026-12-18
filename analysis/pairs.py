import sys; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/analysis')
from align import *
from difflib import SequenceMatcher as SM
r={int(k):v for k,v in json.load(open(R+'../align.json')).items()}
BOOKS=set(range(1029,1058))
cl=lambda x:re.sub(r' +',' ',re.sub(r'(\\x05|\\x0C|\\r|\\n)+',' ',x)).strip()
allM={}
for n,v in M.items():
    for k,x in v[0].items(): allM.setdefault(norm(x),(n,k[8:],x))
G=re.compile(r"\b(boys?|m[ae]n|guys?|sir|son|husband|wife|wives|bride|groom|mister|lad|handsome|bachelor(ette)?|brother|sister|dude|gentlem[ae]n|(girl|boy)friend|daddy|dad|papa|father|mommy|mom|mama|mother|he|him|his|himself|she|her|hers|herself|girls?|lad(y|ies)|miss|pretty|beautiful|cute|wom[ae]n|daughter|lass|ma'?am|dear|young)\b",re.I)
out=[]
for n in sorted(F):
    if n in BOOKS or not F[n][0]: continue
    cand=[(k,x,norm(x).split()) for k,x in M.get(r[n],({},))[0].items()]
    for k,x in F[n][0].items():
        a=norm(x)
        if not a or a in allM: continue
        A=a.split(); best=(0,)
        for kk,y,B in cand:
            s=SM(None,A,B,autojunk=False)
            if s.real_quick_ratio()<=best[0] or s.quick_ratio()<=best[0]: continue
            q=s.ratio()
            if q>best[0]: best=(q,kk,y,B,s)
        if best[0]<.55: out.append((n,k,0,x,None)); continue
        ch=' '.join(' '.join(A[i:j]+best[3][p:q]) for t,i,j,p,q in best[4].get_opcodes() if t!='equal')
        if G.search(ch): out.append((n,k,round(best[0],2),x,(r[n],best[1],best[2])))
if __name__=='__main__':
    for n,k,q,x,m in out:
        if m: print(f'{n}.{k[8:]} [{q}] {cl(x)}\n     => {m[0]}.{m[1][8:]} {cl(m[2])}')
