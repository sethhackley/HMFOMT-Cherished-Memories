import sys; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/analysis')
from visitors import *
run_=lambda n,s,t,st: print(t, subprocess.run([sys.executable,R+'tools/emu.py',R+'build/tmp-'+n+'.gba',s,R+'analysis/shots/'+t]+st,capture_output=True,text=True,timeout=110).returncode)
loc='const M = "Van \\xFF& \\x05"\nconst N = "Ruby \\xFF& \\x05"\n'; 
q='TalkOpen()\nProc039(1, GetEntityLocation(33))\nTalkMessage(M)\nProc039(1, GetEntityLocation(34))\nTalkMessage(N)\nTalkClose()\n'
rom('van',347,warp(320,248,3)); rom('ruby',347,warp(160,185,1)); rom('loc',347,loc+warp(320,248,3)+q)
G=WALK+[f'poke={0x4E0C+0x0:x}:00']
run_('van',Y3,'a1_',WALK+'a 300 right:20 a 120 shot a 90 shot a 120 shot down 20 down 20 down 20 down 20 shot'.split())
run_('ruby',Y3,'b1_',WALK+[day(3,1,1)]+'a 300 shot up:10 a 120 shot'.split())
# controls: (year, season, day)  Y1 Wed, Y2 Wed, Y2 Thu, Y3 Thu, Y3 Sun
def wd(y,s,d): return ((y+6)*120+(d-1)+30*s)%7
for y,w in((1,3),(1,4),(2,3),(2,4),(3,0),(3,5)):
    d=next(d for d in range(1,31) if wd(y,0,d)==w and d not in(1,14,18,22)); t=f'c_y{y}w{w}_'
    run_('loc',Y3,t,WALK+[day(y,0,d)]+'a 360 shot a 60 shot'.split())
