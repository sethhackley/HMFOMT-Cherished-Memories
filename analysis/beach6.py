import sys; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/analysis')
from beach1 import *
H=lambda h: f'poke={0x4E0C+0x12:x}:{h:02x}'
G=lambda pre: go(40,200,125,1,pre)
def talk(n): return ['a','45','shot']*n
rom('g1',347,G('Proc03F(40, 600)\n')); rom('g2',347,G('Proc03F(40, 499)\n')); rom('g3',347,G('Proc03F(40, 600)\nProc0F1(Func0EF() - 99999)\n'))
g=WALK+[H(12),'a','300']
if __name__=="__main__":
    # success, then look at the numbers
    run_('g1',Y3,'la_',g+['a','60','shot','a','40','down','10','shot','a','60','a','60','shot','a','60','shot','a','60','shot','a','400','shot','a','60','a','60','shot','a','60','a','60'])
    order=['a','60','a','40','down','10','a','60','a','60','a','60','a','60']
    run_('g2',Y3,'lb_',g+order+['shot']); run_('g3',Y3,'lc_',g+order+['shot'])
    run_('g1',Y3,'ld_',WALK+[day(2,0,9),H(12)]+'a 300 a 60 shot a 100 shot'.split())
