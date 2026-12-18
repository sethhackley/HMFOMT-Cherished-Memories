import sys; sys.path[:0]=['/var/home/Seth/Projects/fomt-plus/analysis','/var/home/Seth/Projects/fomt-plus/mod']
from sched import u32,f,m
import husband,struct
for m_ in husband.MEN:
    n,_,_,h,t=m_[:5]
    for d,o,g in ((f,h,'F'),(m,t,'M')):
        c=u32(d,o+4); tab=u32(d,o+8)-0x8000000
        for i in range(c):
            p=u32(d,tab+4*i)
            if not p: continue
            p-=0x8000000; k,e=u32(d,p),u32(d,p+4)-0x8000000
            row=[]
            for q in range(k):
                T,s=u32(d,e+8*q),u32(d,e+8*q+4)-0x8000000
                row.append((T,d[s:s+12].hex()))
            if len(sys.argv)>1 and sys.argv[1]==n: print(g,i,row[:4])
