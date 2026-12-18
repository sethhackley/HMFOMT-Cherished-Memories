import sys; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/analysis')
from gotz4 import *
import shutil
load='600 start 120 start 120 a 120 a 480'.split(); S1=R+'analysis/saves/my_year1_progress.sav'
shutil.copy(R+'build/fomt-plus.gba',R+'build/tmp-real.gba')
print(state(load,'X0_',S1,'real')); d=open(R+'analysis/v.bin','rb').read(); print('house',d[g+0x1f4:g+0x1fc].hex())
