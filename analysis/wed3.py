import sys; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/analysis')
from gotz4 import *
from make_won_save import ORIG
import shutil
load='600 start 120 start 120 a 120 a 480'.split(); S=R+'analysis/saves/wedding_test.sav'
print(state(load,'X0_',ORIG,'real')); d=open(R+'analysis/v.bin','rb').read(); dt=(d[g+16],d[g+17]&3,(d[g+17]>>2)+1)
rom('e',322,f'Proc080(3, 255)\nProc03F(84, 2)\nProc03F(51, {dt[1]})\nProc03F(52, {dt[2]+1})\n')
run_('e',ORIG,'X1_',load+[f'poke={g+0x1f4:x}:02']+'a 120 shot start 120 a 150 a 120 a 200 a 200'.split()+['dumpsav='+S])
print(state(load,'X2_',S,'real'))
# go to bed through a script, then follow the next morning
rom('z2',322,SL)
run_('z2',S,'X3_',load+'a 1500 shot 400 shot 300 shot a 250 shot a 150 shot a 150 shot a 150 shot a 400 shot 700 shot a 200 shot a 200 shot a 200 shot a 300 shot a 400 shot a 400 shot a 600 shot'.split())
