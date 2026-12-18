import sys; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/analysis')
from visitors import *
import shutil
run_=lambda n,s,t,st: print(t, subprocess.run([sys.executable,R+'tools/emu.py',R+'build/tmp-'+n+'.gba',s,R+'analysis/shots/'+t]+st,capture_output=True,text=True,timeout=170).returncode)
shutil.copy(R+'build/fomt-plus.gba',R+'build/tmp-real.gba')
go='600 start 120 start 120 a 120 a 480'.split()
def body(p):
    t=open(p,encoding='latin-1').read(); return t[t.index('{')+1:t.rindex('}')]
for sid,p,w,d,tag in((813,'analysis/scripts/fomt/0813.mary',warp(300,248,3),9,'g1_'),(814,'mod/gen/0814_ruby_intro.mary',warp(160,185,1),10,'g2_')):
    b=body(R+p); i=b.rindex('exit'); rom('i%d'%sid,sid,b[:i]+w+b[i:])
    run_('i%d'%sid,Y3,tag,go+[day(3,0,d)]+'down:60 240'.split()+'a 80'.split()*9+'shot'.split()+'a 80'.split()*4+'500 shot'.split())
run_('real',Y3,'g3_',go+[day(3,0,10)]+'down:60 240'.split()+'a 80'.split()*8+'shot a 80 shot a 80 shot a 80 500 shot'.split())
run_('real',Y3,'g4_',go+[day(1,0,11)]+'down:60 300 shot'.split())
run_('real',Y3,'g5_',go+[day(1,0,12)]+'down:60 300 shot'.split())
