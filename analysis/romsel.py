from selct import *
def rel(D,n,mf):
    if n not in D: return True
    t=D[n][1]; lo,hi=(72,159) if mf else (70,151)
    fl={int(x) for x in re.findall(r'(?:Func03E|Proc03F)\((\d+)',t)}
    return bool({x for x in fl if lo<=x<=hi} or re.search(r'Func089|Proc08A|Proc08B|Func11F',t))
if __name__=='__main__':
    inv={m:f for f,m in M_.items()}
    for line in open('analysis/shots/select.txt').read().split('\n')[2:]:
        p=line.split(' ',4)
        if len(p)<4: continue
        f,m,x,y=map(int,p[:4])
        if 465<=f<=489 or f==202: continue
        if rel(FF,f,0) or rel(MM,m,1) or 589<=f<=688:
            if max(x,y)<9 : continue
            print(f,m,x,y,p[4][:260] if len(p)>4 else '',end=' | ')
