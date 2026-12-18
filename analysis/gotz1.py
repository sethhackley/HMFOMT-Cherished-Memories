import sys; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/analysis')
from beach1 import *
rom('b0',347,go(1,256,500,0)); rom('b1',347,go(1,256,500,0,'Proc0C8()\n'))
for n in('b0','b1'): run_(n,Y3,f'u{n}_',WALK+'a 300 shot left:40 20 shot down:40 20 shot right:90 20 shot'.split())
