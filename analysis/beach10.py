import sys; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/analysis')
from beach6 import rom,run_,H,go,WALK,day,Y3,R
import subprocess
from beach9 import MAR
ON='Proc0C8()\nProc03F(569, 1)\n'
rom('l',347,go(1,84,122,1,ON)); run_('l',Y3,'pa_',WALK+[day(3,3,4),H(12)]+'a 300 shot up:15 a 250 shot up:70 a 60 shot a 60 a 200 shot'.split())
rom('d',347,go(1,256,500,1,ON)); run_('d',Y3,'pb_',WALK+[day(3,3,4)]+'a 300 shot up:40 a 250 shot'.split())
rom('p',347,go(35,72,124,1,ON+'Proc03F(126, 2)\n')); run_('p',Y3,'pc_',WALK+[day(3,3,4),MAR]+'a 300 a 80 shot a 60 a 80 shot a 60 a 60'.split())
rom('q',347,go(1,256,282,1,'Proc0C8()\n')); run_('q',Y3,'pd_',WALK+[day(3,1,4),H(14)]+'a 300 a 80 a 80 a 80 a 80 down 10 a 80 shot a 80 a 80 shot'.split())
rom('s',347,ON); tmp=R+'analysis/saves/tmp_beach.sav'
run_('s',Y3,'pe_',WALK+['a','120',day(3,2,1)]+'start 120 a 150 a 120 a 200 a 200'.split()+['dumpsav='+tmp])
L='600 start 120 start 120 a 120 a 480'.split()
run_('s',tmp,'pf_',L+'down:60 300 shot a 80 shot a 80 shot a 80 a 250 shot'.split())
