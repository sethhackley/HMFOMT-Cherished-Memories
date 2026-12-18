import sys; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/analysis')
from make_won_save import *
def ram(tag,body):
    rom('fp',322,body); f=R+'analysis/fp_'+tag
    run('fp',ORIG,'fp_',load+['a','60','mem=3000000:'+f+'.iw','mem=2000000:'+f+'.ew','shot'])
    return open(f+'.iw','rb').read(),open(f+'.ew','rb').read()
a=ram('a','Proc037(1)\n')
for fid,v in ((571,1),(571,2),(571,7),(570,1),(535,255)):
    b=ram('b',f'Proc03F({fid}, {v})\nProc037(1)\n'); n=ram('n',f'Proc03F({fid}, 0)\nProc037(1)\n')
    print(fid,v,'iwram',[(hex(i),n[0][i],b[0][i]) for i in range(0x4e0c,0x7400) if n[0][i]!=b[0][i]][:6],'ewram',[(hex(i),n[1][i],b[1][i]) for i in range(len(n[1])) if n[1][i]!=b[1][i]][:6])
