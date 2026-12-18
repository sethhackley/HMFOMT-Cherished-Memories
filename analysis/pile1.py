import sys; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/analysis')
from beach6 import *
rom('p',347,go(1,190,520,3)); rom('q',347,go(1,190,520,3,'Proc0C8()\n'))
i=0
for d in ((3,0,9),(3,0,30),(3,0,29),(3,1,5),(3,1,1),(3,2,9),(3,3,9),(1,0,9),(2,0,30),(3,0,8)):
    run_('p',Y3,f'A{i}_',WALK+[day(*d),H(10)]+'a 300 shot'.split()); i+=1
run_('q',Y3,f'A{i}_',WALK+[day(3,0,30),H(10)]+'a 300 shot'.split())
