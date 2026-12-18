import sys; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/analysis')
from beach6 import *
for s in (34,44,55,64,78):
    rom('w',347,f'Proc034(2, 1)\nProc038({s})\n')
    run_('w',Y3,f'W{s}_',WALK+'a 700 shot a 250 shot a 150 shot a 150 shot a 150 shot a 200 shot 200 shot'.split())
