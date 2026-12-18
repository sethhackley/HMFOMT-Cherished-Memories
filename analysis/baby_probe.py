import sys; sys.argv=['x','Kai']
from flow import *
g0=LOAD+married('Kai')+[day(3,1,12),H(9)]+CLOCK+['300']
def go(s,tag='q'): rom('bp',{347:s}); return ram(g0,R+'build/tmp-bp.gba',tag)
a=go('Proc037(1)\n'); b=go('Proc12A()\n'); c=go('Proc12A()\nProc03F(50, 33)\n')
d=lambda p,q:[(hex(i-G),p[i],q[i]) for i in range(G,G+0x2400) if p[i]!=q[i]]
print('>> preg',d(a,b)); print('>> var50',d(b,c))
print('>> wed',[(n,a[G+n]) for n in (0x1CD4,0x1CD5,0x1CD6,0x1CD7)],a[P:P+0xA0].hex())
