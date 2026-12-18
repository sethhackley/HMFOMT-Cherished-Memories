import sys; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/analysis')
from gotz4 import *
S=R+'analysis/saves/wedding_test.sav'
rom('c',322,'const M = "\\xFF& \\x05"\nTalkOpen()\n'+''.join(f'Proc039(1, Func03E({v}))\nTalkMessage(M)\n' for v in (84,85,51,52))+'TalkClose()\n')
run_('c',S,'Y_','600 start 120 start 120 a 120 a 480 a 60 shot a 60 shot a 60 shot a 60 shot'.split())
