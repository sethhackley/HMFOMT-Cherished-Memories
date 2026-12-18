import sys; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/analysis')
from beach6 import rom,run_,H,go,WALK,day,Y3,R
from beach9 import MAR
import shutil
S=R+'analysis/saves/'; save='start 120 a 150 a 120 a 200 a 200'.split(); L='600 start 120 start 120 a 120 a 480'.split()
shutil.copy(R+'build/fomt-plus.gba',R+'build/tmp-real.gba')
rom('s1',347,'Proc03F(40, 600)\nProc03F(126, 2)\n'); rom('s2',347,'Proc0C8()\nProc03F(569, 1)\nProc03F(126, 2)\n')
run_('s1',Y3,'ra_',WALK+['a','120',day(3,1,2),H(11),MAR]+save+['dumpsav='+S+'beach_order_test.sav','shot'])
run_('s2',Y3,'rb_',WALK+['a','120',day(3,3,4),MAR]+save+['dumpsav='+S+'beach_winter_test.sav','shot'])
for n,t in (('beach_order_test','rc_'),('beach_winter_test','rd_')):
    run_('real',S+n+'.sav',t,L+['shot','dumpram='+R+'analysis/v.bin'])
    d=open(R+'analysis/v.bin','rb').read(); g=0x4E0C
    print(n,'owned',d[g]>>2&1,'kai',d[g+0x21B4]&3,'lumber',int.from_bytes(d[g+0x24:g+0x28],'little')&1023,'rival',int.from_bytes(d[g+0x1D82:g+0x1D84],'little')>>6&7)
import os; os.remove(R+'analysis/v.bin')
for x in (96,104,112): rom('w',347,go(1,x,124,1,'Proc0C8()\nProc03F(569, 1)\n')); run_('w',Y3,f're{x}_',WALK+[day(3,3,4),H(12)]+'a 300 up:15 a 80 shot'.split())
