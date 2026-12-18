import sys; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/analysis')
from beach6 import rom,run_,G,H,g,go,WALK,day,Y3
V='const M = "\\xFF& \\x05"\nTalkOpen()\nProc039(1, Func0EF())\nTalkMessage(M)\nProc039(1, Func03E(40))\nTalkMessage(M)\nProc039(1, Func03E(19))\nTalkMessage(M)\nTalkClose()\n'
o=['a','60','a','40','down','10','a','60','shot','a','50','a','60','shot']
run_('g2',Y3,'mb_',g+o); run_('g3',Y3,'mc_',g+o)
# amounts: run the order's own lines, then print
rom('v',347,'Proc03F(40, 600)\nProc0F1(100000)\nProc03F(40, Func03E(40) - 500)\nProc0C8()\n'.join(('',''))+V.replace('const M','const M') if 0 else V.split('\n')[0]+'\nProc03F(40, 600)\nProc0F1(100000)\nProc03F(40, Func03E(40) - 500)\nProc0C8()\n'+'\n'.join(V.split('\n')[1:]))
run_('v',Y3,'md_',WALK+'a 60 shot a 50 shot a 50 shot'.split())
# Kai in summer, at the Inn, house owned
for tag,pre in (('me_','Proc0C8()\n'),('mf_','Proc0C8()\nProc03F(126, 2)\n')):
    rom('k',347,go(23,208,100,1,pre))
    run_('k',Y3,tag,WALK+[day(3,1,9)]+['a','300','a','70','shot']+['a','70','shot']*6)
