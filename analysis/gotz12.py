import sys; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/analysis')
from gotz4 import *
import shutil
b='be00'
for n in range(4):
    s=state(WALK+[day(3,0,10+n),f'poke={B:x}:{b}']+'a 2600'.split(),f'K{n}_'); b=open(R+'analysis/v.bin','rb').read()[B:B+2].hex(); print(s)
S=R+'analysis/saves/gotz_working_test.sav'
rom('s1',347,'Proc03F(40, 100)\n'); L='600 start 120 start 120 a 120 a 480'.split()
run_('s1',Y3,'K8_',WALK+['a','120',day(3,0,11),H(9),f'poke={B:x}:3e01']+'start 120 a 150 a 120 a 200 a 200'.split()+['dumpsav='+S])
shutil.copy(R+'build/fomt-plus.gba',R+'build/tmp-real.gba'); print(state(L,'K9_',S,'real'))
rom('v',347,go(1,160,450,1)); print(state(WALK+'a 300'.split(),'L_',S,'v'))
