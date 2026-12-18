from gotz4 import *
import shutil,os
S=R+'analysis/saves/gotz_build_test.sav'
rom('s1',347,'Proc03F(40, 600)\n'); L='600 start 120 start 120 a 120 a 480'.split()
run_('s1',Y3,'e0_',WALK+['a','120',day(3,0,10),H(11)]+'start 120 a 150 a 120 a 200 a 200'.split()+['dumpsav='+S,'shot'])
shutil.copy(R+'build/fomt-plus.gba',R+'build/tmp-real.gba')
print(state(L,'e1_',S,'real'))
b='be00'
for n in range(5):
    s=state(WALK+[day(3,0,10+n),f'poke={B:x}:{b}']+'a 2600'.split(),f'e{n+2}_'); b=open(R+'analysis/v.bin','rb').read()[B:B+2].hex(); print(s)
    if s['owned']: break
