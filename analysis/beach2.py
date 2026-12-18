import sys; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/analysis')
from beach1 import *
rom('b0',347,go(1,200,470,0)); rom('b1',347,go(1,200,470,0,'Proc0C8()\n'))
for n in('b0','b1'):
    for i,k in enumerate(('left:1','up:60','left:60','right:60')): run_(n,Y3,f'j{n}{i}_',WALK+['a','300',k,'20','shot'])
