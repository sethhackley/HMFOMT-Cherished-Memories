import sys; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/analysis')
from beach6 import *
C='const K = "X \\xFF&  \\x05"\n'
rom('r',347,C+go(1,256,500,0)+'TalkOpen()\nProc039(1, GetEntityX(0))\nTalkMessage(K)\nProc039(1, GetEntityY(0))\nTalkMessage(K)\nTalkClose()\n')
run_('r',Y3,'B_',WALK+[day(3,0,9),H(10)]+'a 360 shot a 80 shot'.split())
for k in range(2504,2548,2):
    b=go(1,160,480,2)
    b+='Proc016(1, 160, 480)\n' if 0 else ''
    rom('a',347,f'Proc034(2, 1)\nProc016(1, 160, 480)\nSetEntityPosition(0, 160, 480, 2)\nSetEntityAnim(0, {k})\nProc035(2, 1)\nProc037(40)\nSetEntityAnim(0, {k+1})\nProc037(200)\n')
    run_('a',Y3,f'C{k}_',WALK+[day(3,0,9),H(10)]+'a 170 shot 14 shot 100 shot 14 shot'.split())
