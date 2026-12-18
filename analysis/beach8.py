import sys; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/analysis')
from beach6 import rom,run_,G,H,g,go,WALK,day,Y3,R
import subprocess
wd=lambda y,s,d:((y+6)*120+d-1+30*s)%7
sun=next(d for d in range(2,30) if wd(3,1,d)==0 and d not in(7,24)); print('summer sunday',sun)
for tag,pre in (('ne_','Proc0C8()\n'),('nf_','Proc0C8()\nProc03F(126, 2)\n')):
    rom('k',347,go(1,256,282,1,pre))
    run_('k',Y3,tag,WALK+[day(3,1,sun),H(14)]+['a','300','a','80','shot']+['a','80','shot']*(8 if tag=='ne_' else 4)+(['down','10','a','80','shot','a','80','shot'] if tag=='nf_' else []))
