import sys; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/analysis')
from gotz4 import *
rom('v',347,go(1,160,450,1)); rom('w',347,go(1,160,450,1,'Proc0C8()\n')); rom('u',347,go(1,170,480,3))
P=lambda b: f'poke={B:x}:{b}'
i=0
for n,d,b in (('v',(3,0,11),'0000'),('v',(3,0,11),'be00'),('v',(3,0,11),'3e00'),('v',(3,0,11),'3e01'),('w',(3,0,11),'0000'),('v',(3,2,11),'2e00'),('v',(3,3,11),'0000'),('v',(3,3,11),'2e01'),('v',(3,1,12),'2e01'),('v',(3,0,11),'3501')):
    run_(n,Y3,f'H{i}_',WALK+[day(*d),H(10),P(b)]+'a 280 shot'.split()); i+=1
run_('u',Y3,'I_',WALK+[day(3,0,11),H(10),P('3e01'),'a','260']+'shot 60 shot 60 shot 60 shot 60 shot 60 shot 60 shot 60 shot 60 shot 60 shot 60 shot 60 shot 60 shot 60 shot 60 shot 60 shot 60 shot 60 shot 60 shot 60 shot'.split())
