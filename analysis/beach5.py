import sys; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/analysis')
from beach1 import *
W35='Proc0C8()\nProc03F(569, 1)\n'
RICH='Proc0F0(200000)\nProc03F(40, 600)\n'
# Gotz's counter: forest house, hour must be 11-16: talk flow
def clock(h): return f'poke={0x4E0C+0x14:x}:{h:02x}'
if __name__=='__main__':
    rom('g',347,go(40,200,125,1,RICH)+'const_dummy' if 0 else go(40,200,125,1,RICH))
    run_('g',Y3,'ka_',WALK+['dumpram='+R+'analysis/v.bin']+'a 300 shot'.split())
    d=open(R+'analysis/v.bin','rb').read(); print('head',d[0x4E0C:0x4E0C+0x18].hex(' ',4)); import os; os.remove(R+'analysis/v.bin')
    rom('h',347,go(35,120,150,1,W35)); rom('h2',347,go(35,120,150,1,W35+'Proc03F(126, 2)\n'))
    for i,(y,s,d) in enumerate(((3,0,30),(3,0,28),(3,3,10),(3,1,9))): run_('h',Y3,f'kb{i}_',WALK+[day(y,s,d)]+'a 300 up:60 shot'.split())
