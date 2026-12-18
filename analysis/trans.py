"""Number translation MFoMT -> FoMT for scripts."""
import sys,json,pickle,collections; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/analysis')
from maps import *
V=pickle.load(open(R+'../maps.pkl','rb')); AN={int(a):b for a,b in json.load(open(R+'../anims.json')).items()}; VD=json.load(open(R+'../vars.json'))
PAIR={2:19,26:3,23:25,7:12,20:21,19:2,3:26,25:23,12:7,21:20}
def varmap():
    f,m=VD['fomt'],VD['mfomt']; o={}; ev={tuple([x[3],x[4] or 0,x[5]]):i for i,x in reversed(list(enumerate(f))) if x[0]=='call' and x[1]==0x455d8}
    tot=collections.defaultdict(collections.Counter)
    for k in (('Func03E',0),('Proc03F',0)):
        for x,c in V[k].items(): tot[x].update(c)
    for i,x in enumerate(m):
        if i<62: o[i]=i; continue
        if x[0]=='call' and x[1]==0x45cf0:
            o[i]=ev.get((PAIR.get(x[3],x[3]),x[4] or 0,x[5])) ; continue
        if x[0]=='call' and i<72: o[i]=i-2 if i>=66 else None
    sig=lambda x: ('flag',x[3]) if x[0]=='flag' else ('call',x[4],x[5]) if x[0]=='call' else x
    for lo,hi,d in ((118,389,-8),(416,422,-30),(436,501,-44)):
        for i in range(lo,hi):
            if m[i][0]=='flag' and sig(m[i])==sig(f[i+d]): o[i]=i+d
    P=[(i,y,n) for i in range(501,728) for y,n in tot[i].items() if m[i][0]=='flag' and sig(m[i])==sig(f[y]) and y>449]
    P.sort(key=lambda p:(p[0],-p[1])); best=[0]*591; arg=[None]*591; rec=[]
    for i,y,n in P:
        k=max(range(y),key=best.__getitem__); s=best[k]+n; rec.append((i,y,arg[k]))
        if s>best[y]: best[y]=s; arg[y]=len(rec)-1
    k=arg[max(range(591),key=best.__getitem__)]
    while k is not None: i,y,k2=rec[k]; o[i]=y; k=k2
    return o
VM=varmap(); SM_={m:f for f,m in al.items()}
def tr(code,key=None):
    """translate a token list; returns tokens, unresolved [(ctx,value)]"""
    t=toks(code); c=ctx(t); bad=[]
    for i,k in c.items():
        x=int(t[i]); y=x
        if k in(('Func03E',0),('Proc03F',0)): y=VM.get(x)
        elif k==('SetEntityAnim',1): y=AN.get(x,x)
        elif k==('Proc038',0): y=SM_.get(x)
        elif k[0]=='case' or k[0]=='other': pass
        elif k in V and x in V[k]:
            q=collections.Counter(V[k][x]).most_common(1)[0]; y=q[0] if q[1]>.6*sum(V[k][x].values()) else x
        if y is None: bad.append((k,x)); y=-x
        t[i]=str(y)
    return t,bad
if __name__=='__main__':
    same=[];diff=[]
    for f,m in sorted(al.items()):
        if m not in M: diff.append((f,m,'?')); continue
        a=toks(F[f][1]); b,bad=tr(M[m][1])
        if a==b: same.append(f)
        else: diff.append((f,m,sum(x!=y for x,y in zip(a,b)) if len(a)==len(b) else len(b)-len(a)))
    print('same code',len(same),'different',len(diff)); out=[]
    for f,m,n in diff: out.append(f'{f}/{m}:{n}')
    print(' '.join(out)); print('unmapped vars',[i for i in range(728) if i not in VM or VM[i] is None])
    json.dump(dict(same=same,diff=diff),open(R+'../transdiff.json','w'))
