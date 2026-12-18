import sys; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/analysis')
from visitors import *
run_=lambda n,s,t,st: print(t, subprocess.run([sys.executable,R+'tools/emu.py',R+'build/tmp-'+n+'.gba',s,R+'analysis/shots/'+t]+st,capture_output=True,text=True,timeout=170).returncode)
rom('van',347,warp(300,248,3)); rom('ruby',347,warp(160,185,1))
run_('van',Y3,'a2_',WALK+'a 300 right:15 a 120 a 200 a 60 shot a 60 shot a 90 shot a 90 shot b 90 b 200 shot a 120 a 200 shot'.split())
run_('ruby',Y3,'b2_',WALK+[day(3,1,1)]+'a 300 up:10'.split()+['a','90','shot','a','60','shot','a','60','a','60','a','60','a','60','a','60','a','60','b','60','b','60']*12)
# leave the farmhouse on foot
go='600 start 120 start 120 a 120 a 480 shot'.split()
import shutil
shutil.copy(R+'build/fomt-plus.gba',R+'build/tmp-real.gba')
run_('real',Y3,'d1_',go+'down:60 shot down:60 shot down:60 shot down:60 shot'.split())
