import sys; sys.argv=['x','Rick']
from flow import *
# who, place outside the door, day, hour, love, flags set to 2 / cleared
T=[('Cliff',5,1232,176,(1,1,D),15,[92],[93]) for D in (2,4,9)]
for i,(n,l,x,y,dd,h,two,no) in enumerate(T):
    clear=[q for q in (79,80,89,90,99,100,108,109,118,119,124,125,126,127,133,134,141,142,149,150,157,158) if q in F]+[q for q in no if q in F]
    rom('dr',{347:''.join(f'Proc03F({F[q]}, 0)\n' for q in clear)+''.join(f'Proc03F({F[q]}, 2)\n' for q in two)+warp(l,x,y,1,'Proc0C8()\n')})
    play(R+'build/tmp-dr.gba',f'K{i}_',LOAD+married('none')+[f'poke={G+0x2181:x}:00',f'poke={G+0x2175:x}:{d0[G+0x2175]&~16:02x}',f'poke={G+0x2176:x}:{d0[G+0x2176]&~4:02x}',f'poke={P+REC[n]+20:x}:204e',f'poke={G+0x1C34:x}:0000',day(*dd),H(h),f'poke={G+0x13:x}:1e']+CLOCK+'200 shot up:40 200 shot 100 shot a 100 shot a 100 shot a 100 shot a 100 shot a 100 shot'.split(),FY)
sheet('K','kai.png',8)
