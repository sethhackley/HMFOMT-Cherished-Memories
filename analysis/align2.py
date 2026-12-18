import sys; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/analysis')
from align import *
from difflib import SequenceMatcher as SM
toks={}
def tok(g,n):
    if (g,n) not in toks:
        v=(F if g=='F' else M)[n]; toks[g,n]=(set(norm(x) for x in v[0].values())-{''}, re.findall(r'[A-Z]\w+(?=\()',v[1]))
    return toks[g,n]
def sim(a,b):
    A,B=tok('F',a),tok('M',b); t=len(A[0]&B[0])/max(1,max(len(A[0]),len(B[0]))) if A[0] or B[0] else 0
    la,lb=len(A[1]),len(B[1]); c=1-abs(la-lb)/max(la,lb,1)
    return 2*t+.5*c+(.5 if la<80 and lb<80 and A[1]==B[1] and la>2 else 0)
def align():
    # DP, monotone, band 0..90
    ids=sorted(F); mid=sorted(M); import math
    off=range(-2,100); INF=-1e9
    prev={o:0 for o in off}; back=[]
    for n in ids:
        cur={};bk={}
        run=(INF,None)
        bestprev=None;bv=INF
        for o in off:
            pv=prev[o]
            if pv>bv: bv,bestprev=pv,o
            # allow offset increase (cost) or stay
            cand=[(prev[o]+.3,o),(bv-.8,bestprev)]
            v,b=max(cand); s=sim(n,n+o) if n+o in M else -.5
            cur[o]=v+s; bk[o]=b
        back.append(bk); prev=cur
    o=max(prev,key=prev.get); r={}
    for n,bk in zip(reversed(ids),reversed(back)): r[n]=n+o; o=bk[o]
    return r
if __name__=='__main__':
    r=align(); json.dump(r,open(R+'../align.json','w'))
    last=None
    for n in sorted(r):
        if r[n]-n!=last: print(n,'offset',r[n]-n,round(sim(n,r[n]),2) if r[n] in M else None); last=r[n]-n
