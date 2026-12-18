import sys; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/analysis')
from gotz4 import *
from make_won_save import ORIG
import shutil
load='600 start 120 start 120 a 120 a 480'.split(); S=R+'analysis/saves/wedding_test.sav'
rom('e',322,'Proc080(3, 255)\nProc03F(84, 2)\n'+go(29,300,120,0))
run_('e',ORIG,'X1_',load+[f'poke={g+0x1f4:x}:02','a','300',day(1,0,9),'shot']+'start 120 a 150 a 120 a 200 a 200'.split()+['dumpsav='+S])
shutil.copy(R+'build/fomt-plus.gba',R+'build/tmp-real.gba')
print(state(load+['shot'],'X2_',S,'real'))
K='right:60 20 shot up:30 20 shot right:20 20 a 60 shot'.split()
run_('real',S,'X4_',load+K)
