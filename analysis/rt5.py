"""The steps (just before ten million; long past it), an old save with rubbish in the bytes"""
from rt3 import *
def steps(n,hi=b'\0'): return [f'poke={F+0x47:x}:{(n&1)<<7:02x}',f'poke={F+0x48:x}:{(n>>1).to_bytes(4,"little").hex()}']
def count_(d): return (int.from_bytes(d[F+0x48:F+0x4c],'little')&0x1FFFFFFF)<<1|d[F+0x47]>>7
W='down=left 40 shot down=right 40 shot '+'a 120 shot '*9+'down=left 40 down=right 40 shot'
for tag,n,x in (('U0_',9999990,''),('U1_',12345678,'Proc03F(348, 2)\n')):
    d=run(tag,SRC,x+at(2,196,330,3),bag([])+[H(10)]+rings(0)+[f'poke={F+0x5C:x}:4c01']+steps(n),W.split()); print('EGG',own(d),count_(d))
d=run('U2_',SRC,at(2,196,330,3),bag([])+[H(10)]+[f'poke={SV(i):x}:ff' for i in range(1018,1030)],['200','shot']); print('EGG',own(d),[d[SV(i)] for i in range(1018,1030)])
film(['U0_','U1_'],12)
