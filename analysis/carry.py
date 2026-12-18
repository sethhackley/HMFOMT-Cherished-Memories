import sys; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/analysis')
from beach6 import *
import struct
from make_won_save import comp,T
def vrom(name,body):
    d=bytearray(open(R+'roms/fomt.gba','rb').read()); d+=b'\xff'*(0x1000000-len(d)); b=comp(body,347); d[0xC00000:0xC00000+len(b)]=b; struct.pack_into('<I',d,T+4*347,0x08C00000); open(R+f'build/tmp-{name}.gba','wb').write(d)
vrom('o',go(1,160,450,1))
for s in range(4): run_('o',Y3,f'M{s}_',WALK+[day(3,s,11),H(10)]+'a 300 shot'.split())
# base + facing, as the engine does it; facing 0 down 1 up 2 left 3 right
for b in (2519,2531):
    for f in range(4):
        rom('a',347,f'Proc034(2, 1)\nProc016(1, 140, 480)\nSetEntityPosition(0, 140, 480, {f})\nSetEntityAnim(0, {b})\nProc035(2, 1)\nProc037(300)\n')
        run_('a',Y3,f'N{b}{f}_',WALK+[day(3,0,9),H(10)]+'a 170 shot 8 shot 8 shot 8 shot'.split())
