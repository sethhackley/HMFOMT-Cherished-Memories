import sys; sys.argv=[sys.argv[0]]+sys.argv[1:]
from make_won_save import *
rom('warp',322,'Proc049(90)\nProc034(2, 1)\nProc016(13, 120, 208)\nSetEntityPosition(0, 120, 208, 1)\nProc035(2, 1)\n')
run('warp',R+'analysis/saves/won_test.sav','h_',load+'a 300 shot'.split()+sys.argv[1:])
