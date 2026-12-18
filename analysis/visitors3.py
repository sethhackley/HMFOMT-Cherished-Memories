import sys; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/analysis')
from visitors import *
run_=lambda n,s,t,st: print(t, subprocess.run([sys.executable,R+'tools/emu.py',R+'build/tmp-'+n+'.gba',s,R+'analysis/shots/'+t]+st,capture_output=True,text=True,timeout=110).returncode)
rom('van',347,warp(300,248,3)); rom('ruby',347,warp(160,185,1))
run_('van',Y3,'a1_',WALK+['a','300','shot','right:15','a','120','shot','a','200']+['shot','down','30']*16)
