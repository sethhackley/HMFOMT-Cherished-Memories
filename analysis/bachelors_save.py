"""Test save: a girl with the Blue Feather and five bachelors who would all say yes. Summer 8, Year 1, 8 AM, at home."""
import sys; sys.argv=['x','Rick']
from gotz4 import *
from make_won_save import ORIG
import importlib, flow as W, her
g=W.G; S=R+'analysis/saves/bachelors_test.sav'; F=W.F
clear=[q for q in (79,80,89,90,99,100,108,109,118,119,124,125,126,127,133,134,141,142,149,150,157,158) if q in F]
s=''.join(f'Proc03F({F[q]}, 0)\n' for q in clear)
for n,(_,ev) in W.N.items(): s+=''.join(f'Proc03F({F[m]}, 2)\n' for m in list(ev)[:-2] if m in F)
s+=''.join(f'Proc083({i})\n' for i in (2,26,23,7,20))
s+=f'Proc03F({F[25]}, 1)\n'
W.rom('e',{322:s+go(29,300,120,0)})
L='600 start 120 start 120 a 120 a 480'.split(); SAVE='start 120 a 150 a 120 a 200 a 200'.split()
run_('e',ORIG,'X1_',L+[f'poke={g+0x1f4:x}:02','a','300','dumpram='+R+'analysis/q.bin'])
q=open(R+'analysis/q.bin','rb').read(); b=q[0x6FBF]
p=[f'poke=6fbf:{(b&0x3f)|0x40:02x}',W.day(1,1,8),f'poke={g+0x12:x}:08',f'poke={g+0x1f5:x}:90',f'poke={g+0x1C34:x}:4b01']+[f'poke={W.P+o+20:x}:60ea' for o in W.REC.values()]
run_('e',ORIG,'X1_',L+[f'poke={g+0x1f4:x}:02','a','300',*p,'30','shot']+SAVE+['dumpsav='+S])
import shutil; shutil.copy(R+'build/fomt-plus.gba',R+'build/tmp-real.gba')
run_('real',S,'X2_',L+'shot start 100 shot right 60 shot right 60 shot right 60 shot b 60 b 100 shot'.split()+['mem=2000000:'+R+'analysis/ew.bin'])
d=open(R+'analysis/ew.bin','rb').read(); print('>>',d[g+16:g+19].hex(),'girl',d[g+0x21B3]>>6,{n:(int.from_bytes(d[W.P+o+20:W.P+o+22],'little'),d[W.P+o+22]&7) for n,o in W.REC.items()},d[g+0x1C34:g+0x1C36].hex())
