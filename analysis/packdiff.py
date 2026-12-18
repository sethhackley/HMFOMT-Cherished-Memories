import sys,re,glob; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/analysis')
from sprites import *
use=set()
for f in glob.glob('/var/home/Seth/Projects/fomt-plus/fomt/asm/*.s'):
    use|={int(x,16)-0x8000000 for x in re.findall(r'gUnk_(08[5-7][0-9A-F]{5})',open(f).read())}
g=lambda r,P,n:r[P[n][0]:P[n][0]+P[n][1]*SZ[NM.index(n)]]
MP=scan(m); seen=set()
for P in scan(d):
    if P['start'] not in use or P['start'] in seen: continue
    seen.add(P['start'])
    c=[Q for Q in MP if all(Q[n][1]==P[n][1] for n in NM) and g(d,P,'steps')==g(m,Q,'steps') and g(d,P,'oam')==g(m,Q,'oam')]
    ex=[Q for Q in c if all(g(d,P,n)==g(m,Q,n) for n in NM)]
    if not ex: print(hex(P['start']),{n:P[n][1] for n in NM},'candidates',sorted({(hex(Q['start']),tuple(n for n in NM if g(d,P,n)!=g(m,Q,n))) for Q in c}))
