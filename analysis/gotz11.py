import sys; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/analysis')
from gotz4 import *
P=lambda b: f'poke={B:x}:{b}'
rom('t',347,go(1,112,424,3))
run_('t',Y3,'J1_',WALK+[day(3,0,11),H(10),P('3e01')]+'a 265 right:6 5 shot a 90 shot a 30 shot 60 shot 120 shot 120 shot 120 shot 120 shot'.split())
