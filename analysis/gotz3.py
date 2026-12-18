import sys; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/analysis')
from beach6 import *
A=lambda l,d=(3,1,2): WALK+[day(*d),H(12),'a','300','a','60','a','100']
pick='down 10 down 10 a 60 shot a 60 shot a 60 shot a 60 shot'.split()
rom('g2',347,G('Proc03F(40, 499)\n')); rom('g3',347,G('Proc03F(40, 600)\nProc0F1(Func0EF() - 99999)\n'))
run_('g1',Y3,'wa_',A(0)+pick+'a 60 shot a 60 shot down 10 a 60 shot'.split()+['dumpram='+R+'analysis/v.bin'])
d=open(R+'analysis/v.bin','rb').read(); g=0x4E0C
print('gotz byte',hex(d[g+0x1F64+0x14]),'gold',int.from_bytes(d[g+0x1AA8:g+0x1AAC],'little'),'owned',d[g]>>2&1)
run_('g2',Y3,'wb_',A(0)+pick[:6]+['shot']); run_('g3',Y3,'wc_',A(0)+pick[:6]+['shot'])
