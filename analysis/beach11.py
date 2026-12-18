import sys; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/analysis')
from beach6 import rom,run_,H,go,WALK,day,Y3,R
ON='Proc0C8()\nProc03F(569, 1)\n'
L='600 start 120 start 120 a 120 a 480'.split(); tmp=R+'analysis/saves/tmp_beach.sav'
import shutil,os; shutil.copy(R+'build/fomt-plus.gba',R+'build/tmp-real.gba')
run_('real',tmp,'qz_',L+['dumpram='+R+'analysis/v.bin']); d=open(R+'analysis/v.bin','rb').read(); os.remove(R+'analysis/v.bin'); os.remove(tmp)
print('after reload: owned',d[0x4E0C]>>2&1,'resident',d[0x4E0C+0x21B4]&3)
for s,t in ((798,'qa_'),(797,'qb_')):
    rom('f',347,ON+f'Proc034(2, 1)\nProc016(2, 228, 120)\nSetEntityPosition(0, 228, 120, 0)\nProc038({s})\n')
    run_('f',Y3,t,WALK+[day(3,2,1)]+'a 300 shot a 80 shot a 250 shot a 300 shot'.split())
rom('l',347,go(36,110,124,1,ON)); run_('l',Y3,'qc_',WALK+[day(3,3,4),H(12)]+'a 300 up:20 a 70 shot a 60 a 250 shot'.split())
rom('w',347,go(1,120,124,1,ON)); run_('w',Y3,'qd_',WALK+[day(3,3,4),H(12)]+'a 300 up:15 a 80 shot'.split())
