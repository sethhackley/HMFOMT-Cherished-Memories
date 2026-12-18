import sys; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/analysis')
from beach1 import *
rom('c1',347,go(35,120,208,1,'Proc0C8()\nProc03F(569, 1)\n'))
run_('c1',Y3,'jc_',WALK+['a','300','dumpram='+R+'analysis/v1.bin']+'shot up:60 shot left:60 shot up:60 shot right:120 shot'.split())
rom('c0',347,go(35,120,208,1,'Proc0C8()\n'))
run_('c0',Y3,'jd_',WALK+['a','300','dumpram='+R+'analysis/v0.bin'])
a,b=(open(R+f'analysis/v{i}.bin','rb').read() for i in(0,1)); print([(hex(i),hex(i-0x4E0C),a[i],b[i]) for i in range(0x4E0C,0x8000) if a[i]!=b[i]][:12])
import os; os.remove(R+'analysis/v0.bin'); os.remove(R+'analysis/v1.bin')
