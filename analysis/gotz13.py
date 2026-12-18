import sys; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/analysis')
from gotz4 import *
rom('v',347,go(1,130,500,3))
for k,s in enumerate((0,1,3)):
    run_('v',Y3,f'P{k}_',WALK+[day(3,s,12),H(10),f'poke={B:x}:2e01','a','260']+('shot 75 '*12 if s==0 else 'shot 200 '*4).split())
print(state(WALK+[day(3,0,13),f'poke={B:x}:1e01']+'a 2600'.split(),'Q_'))
