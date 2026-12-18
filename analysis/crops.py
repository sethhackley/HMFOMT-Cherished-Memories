import sys; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/analysis')
from beach6 import rom,run_,go,WALK,day,H,Y3,R
S=R+'analysis/saves/'; L='600 start 120 start 120 a 120 a 480'.split()
W=lambda x,y:f'Proc034(2, 1)\nProc016(2, {x}, {y})\nSetEntityPosition(0, {x}, {y}, 0)\nProc035(2, 1)\n'
P=((228,200),(330,260),(228,330),(420,330))
import struct
from make_won_save import comp,T
def vrom(name,src,body):
    d=bytearray(open(src,'rb').read()); d+=b'\xff'*(0x1000000-len(d)); b=comp(body,347); d[0xC00000:0xC00000+len(b)]=b; struct.pack_into('<I',d,T+4*347,0x08C00000); open(R+f'build/tmp-{name}.gba','wb').write(d)
for i,p in enumerate(P):
    vrom('m',R+'build/tmp-mod.gba',W(*p)); vrom('o',R+'build/tmp-van.gba',W(*p))
    run_('m',Y3,f'ta{i}_',WALK+'a 300 shot'.split())                      # real Spring 30
    run_('m',S+'beach_order_test.sav',f'tb{i}_',L+'a 300 shot'.split())   # test save, mod
    run_('o',S+'beach_order_test.sav',f'tc{i}_',L+'a 300 shot'.split())   # test save, original game
