"""Derive FoMT<->MFoMT constant maps from aligned scripts: for each command & argument position, votes of (M value -> F value)."""
import sys,collections,difflib; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/analysis')
from align import *
import align2
al=json.load(open(R+'../align.json')); al={int(k):v for k,v in al.items()}
TK=re.compile(r'[A-Za-z_]\w*|\d+|==|!=|<=|>=|&&|\|\||\S')
def toks(code): return TK.findall(re.sub(r'MESSAGE_\d+','MSG',code[code.index('{'):]))
def ctx(t):
    """for each number token: (command,argpos) or other context"""
    out={}; st=[]; i=0
    last=None
    for i,x in enumerate(t):
        if x=='(': st.append([t[i-1] if i and re.match(r'[A-Za-z]\w*$',t[i-1]) else '',0])
        elif x==')' :
            if st: last=st.pop()
        elif x==',' and st: st[-1][1]+=1
        elif x.isdigit():
            if st and st[-1][0] not in('','if','while','switch'): out[i]=(st[-1][0],st[-1][1])
            elif t[i-1] in('==','!=','>=','<=','<','>'): out[i]=('cmp',last[0] if last else '')
            elif t[i-1]=='case': out[i]=('case','')
            else: out[i]=('other','')
    return out
def collect():
    V=collections.defaultdict(lambda:collections.defaultdict(collections.Counter)); n=0
    for f,m in al.items():
        if m not in M: continue
        A,B=toks(F[f][1]),toks(M[m][1])
        if len(A)>60000 or len(B)>60000: continue
        a=[('#' if x.isdigit() else x) for x in A]; b=[('#' if x.isdigit() else x) for x in B]
        ca,cb=ctx(A),ctx(B)
        if a==b: blocks=[(0,0,len(a))]; n+=1
        else:
            sm=difflib.SequenceMatcher(None,a,b,autojunk=False) if len(a)<6000 and len(b)<6000 else None
            if not sm or sm.quick_ratio()<.6: continue
            blocks=[x for x in sm.get_matching_blocks() if x[2]>=25]
        for i,j,k in blocks:
            for d in range(k):
                if A[i+d].isdigit() and ca.get(i+d)==cb.get(j+d): V[ca[i+d]][int(B[j+d])][int(A[i+d])]+=1
    return V,n
if __name__=='__main__':
    V,n=collect(); print('identical shape',n)
    import pickle; pickle.dump({k:{a:dict(b) for a,b in v.items()} for k,v in V.items()},open(R+'../maps.pkl','wb'))
    for key in sorted(V,key=lambda k:-sum(sum(c.values()) for c in V[k].values())):
        v=V[key]; same=sum(c.get(a,0) for a,c in v.items()); tot=sum(sum(c.values()) for c in v.values())
        amb=sum(1 for c in v.values() if len(c)>1)
        print(key,'values',len(v),'votes',tot,'same %d%%'%(100*same/tot),'ambiguous',amb)
