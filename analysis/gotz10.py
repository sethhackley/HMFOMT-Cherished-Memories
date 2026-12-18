import sys; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/analysis')
from gotz4 import *
P=lambda b: f'poke={B:x}:{b}'
rom('v',347,go(1,176,500,1)); rom('t',347,go(1,136,445,1)); rom('q',347,go(1,200,200,1,'Proc0C8()\n'))
S='shot 120 '
run_('v',Y3,'J0_',WALK+[day(3,1,12),H(10),P('2e01'),'a','260']+(S*8).split())
run_('t',Y3,'J1_',WALK+[day(3,0,11),H(10),P('3e01')]+'a 265 up:4 5 a 90 shot a 120 shot 60 shot 120 shot 120 shot 120 shot'.split())
