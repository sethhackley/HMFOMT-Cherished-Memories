import sys; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/analysis')
from beach6 import *
def a(t,k,f,d=(3,0,9),x=160,y=480):
    rom('a',347,f'Proc034(2, 1)\nProc016(1, {x}, {y})\nSetEntityPosition(0, {x}, {y}, {f})\nSetEntityAnim(0, {k})\nProc035(2, 1)\nProc037(300)\n')
    run_('a',Y3,t,WALK+[day(*d),H(10)]+'a 170 shot 10 shot 10 shot 10 shot'.split())
for k in range(2512,2533): a(f'C{k}_',k,2)
for k in (2524,2528): a(f'D{k}a_',k,3); a(f'D{k}b_',k,0)
i=0
for y in (60,200,340,420):
    for x in (100,200,300): a(f'E{i:02}_',2512,0,x=x,y=y); i+=1
