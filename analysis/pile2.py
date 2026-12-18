import sys; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/analysis')
from beach6 import *
rom('p',347,go(1,190,520,3)); rom('q',347,go(1,190,520,3,'Proc0C8()\n')); rom('r',347,go(1,256,500,0))
i=0
for n,d,h in (('p',(3,0,30),6),('p',(3,0,9),6),('p',(3,1,5),6),('r',(3,0,30),6),('r',(3,0,30),10),('r',(3,0,9),10),('r',(3,1,5),10),('r',(3,3,5),10)):
    run_(n,Y3,f'A{i}_',WALK+[day(*d),H(h)]+'a 300 shot'.split()); i+=1
