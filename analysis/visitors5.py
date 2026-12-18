import sys; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/analysis')
from visitors import *
import shutil
run_=lambda n,s,t,st: print(t, subprocess.run([sys.executable,R+'tools/emu.py',R+'build/tmp-'+n+'.gba',s,R+'analysis/shots/'+t]+st,capture_output=True,text=True,timeout=170).returncode)
shutil.copy(R+'build/fomt-plus.gba',R+'build/tmp-real.gba')
go='600 start 120 start 120 a 120 a 480'.split(); talk='a 50 shot '.split()
run_('real',Y3,'e1_',go+[day(3,0,9)]+'down:60 240 shot'.split()+talk*4+'300 shot'.split())
run_('real',Y3,'e2_',go+[day(3,0,10)]+'down:60 240 shot'.split()+talk*4+'300 shot'.split())
run_('real',Y3,'e3_',go+[day(1,0,4)]+'down:60 240 shot'.split())
rom('r9',347,'Proc03F(508, 9)\n'+warp(160,185,1))
run_('r9',Y3,'f1_',WALK+[day(3,0,10)]+'a 300 up:10 a 60 shot a 60 shot a 60 shot a 60 shot a 60 shot'.split())
