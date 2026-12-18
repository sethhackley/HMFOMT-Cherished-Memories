import sys; sys.path[:0]=['/var/home/Seth/Projects/fomt-plus/analysis','/var/home/Seth/Projects/fomt-plus/mod']
from sched import u32,f,m
import husband,struct
def routs(d,o,mf):
    c=u32(d,o+4); tab=u32(d,o+8)-0x8000000; out=[]
    for i in range(c):
        p=u32(d,tab+4*i)
        if not p: out.append(None); continue
        p-=0x8000000; k,e=u32(d,p),u32(d,p+4)-0x8000000; row=[]
        for q in range(k):
            T,s=u32(d,e+8*q),u32(d,e+8*q+4)-0x8000000; pp,n,x,y,w=struct.unpack_from('<IHhhH',d,s); l=w&0x3ff
            row.append((T,n,x,y,w>>10,husband.NOWHERE.get(l,l) if mf else l, d[pp-0x8000000:pp-0x8000000+8*n].hex() if pp else ''))
        out.append(row)
    return out
for m_ in husband.MEN:
    n,_,_,h,t=m_[:5]; F=routs(f,h,0); M=routs(m,t,1); print(n,len(F),len(M))
    for i,x in enumerate(M):
        if x is None: print('  M',i,None, F[i] is None if i<len(F) else ''); continue
        j=max((j for j,y in enumerate(F) if y),key=lambda j:len(set(x)&set(F[j])))
        same=len(set(x)&set(F[j])); print('  M',i,'= F' if set(x)==set(F[j]) else '~ F',j,same,'/',len(x),len(F[j]), [(e[0],e[2:6]) for e in x if e not in F[j]][:4] if same>len(x)//2 else '', [(e[0],e[2:6]) for e in F[j] if e not in x][:4] if same>len(x)//2 else '')
