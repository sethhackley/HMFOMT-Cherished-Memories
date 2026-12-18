import sys; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/analysis')
from beach6 import *
rom('g1',347,G('Proc03F(40, 600)\n'))
g=WALK+[day(3,1,2),H(12),'a','300','a','60','a','100','shot']
if __name__=='__main__':
    run_('g1',Y3,'va_',g+'down 10 shot down 10 shot down 10 shot down 10 shot down 10 shot down 10 shot down 10 shot'.split())
    run_('g1',Y3,'vb_',WALK+[day(2,1,2),H(12)]+'a 300 a 60 a 100 shot down 10 down 10 shot'.split())
