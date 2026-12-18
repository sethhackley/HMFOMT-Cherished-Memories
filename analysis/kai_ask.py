"""Does Kai ask to live in the beach house? The girl with him single, then married to Popuri; the boy with him single."""
import sys; sys.argv=['x','Rick']
from flow import *
import glob
for x in glob.glob(R+'analysis/shots/K*'): os.remove(x)
clear=''.join(f'Proc03F({F[m]}, 0)\n' for m in range(81,91) if m in F)
T=[('girl single',True,0),('girl, Kai+Popuri',True,2),('boy single',False,0)]
for i,(nm,girl,w) in enumerate(T):
    s=clear+(f'Proc03F(126, {w})\nProc03F(127, {w})\n' if w else '')+'Proc083(26)\n'+warp(*AT['Kai'],'Proc0C8()\n')
    rom('ka',{347:s}); m=married('none'); m=m if girl else m[1:]
    play(R+'build/tmp-ka.gba',f'K{i}_',LOAD+m+[f'poke={G+0x1C34:x}:0000',day(*DAY['Kai']),H(10)]+CLOCK+'200 shot up:8 10 a 130 shot a 130 shot a 130 shot a 130 shot a 130 shot a 130 shot a 130 shot'.split(),FY)
sheet('K','kai.png',8)
