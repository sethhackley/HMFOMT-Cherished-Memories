import sys; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/analysis')
from align import *
A=re.compile(sys.argv[1],re.I); w=int(sys.argv[2]); ex=set(map(int,sys.argv[3].split(','))) if len(sys.argv)>3 and sys.argv[3] else set()
lo,hi=(int(sys.argv[4]),int(sys.argv[5])) if len(sys.argv)>5 else (0,2000)
for n in sorted(F):
    if n in ex or not lo<=n<hi: continue
    for k,x in F[n][0].items():
        y=re.sub(r'(\\x05|\\x0C|\\r|\\n)+',' ',x); y=re.sub(r' +',' ',y); ms=list(A.finditer(y)); last=-1
        for m in ms:
            if m.start()<last: continue
            s,e=max(0,m.start()-w),m.end()+w; last=e
            print(f'{n}.{k[8:]}: {y[s:e]}')
