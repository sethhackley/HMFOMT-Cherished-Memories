"""Walking off the beach: Kai's events for the girl; nothing of Elli's. And the boy still gets Elli's."""
import sys; sys.argv=['x','Rick']
from flow import *
import glob
for x in glob.glob(R+'analysis/shots/K*'): os.remove(x)
clear=[q for q in (79,80,89,90,99,100,108,109,118,119,124,125,126,127,133,134,141,142,149,150,157,158) if q in F]
EV=[q for q in range(81,91) if q in F]; EL=[111,113,114,116]
T=[('first',[],EV,0,(3,1,D),12) for D in (5,9)]+[('second',[82,83],[85,87],20000,(3,1,D),14) for D in (6,9)]+[('elli',[82,83,85,87]+EL,[118],60000,(3,0,D),h) for D,h in ((2,10),(4,10),(7,14))]
for i,(nm,two,no,love,dd,h) in enumerate(T):
    s=''.join(f'Proc03F({F[q]}, 0)\n' for q in clear+no)+''.join(f'Proc03F({F[q]}, 2)\n' for q in two)+'Proc083(26)\n'+('Proc03F(10, 20)\nProc03F(44, 2)\nProc03F(22, 1)\n' if nm=='second' else '')
    v=(int.from_bytes(d0[G+0x1C1C:G+0x1C1E],'little')&0x807f)|20<<7; tired=[f'poke={G+0x1C1C:x}:{v&255:02x}{v>>8:02x}'] if nm=='second' else []
    rom('be',{347:s+warp(1,40,280,2,'Proc0C8()\n')})
    play(R+'build/tmp-be.gba',f'K{i}_',LOAD+married('none')+[f'poke={P+o+20:x}:{love&255:02x}{love>>8:02x}' for o in REC.values()]+[f'poke={G+0x1C34:x}:0000',day(*dd),H(h)]+tired+CLOCK+'200 shot left:60 90 right:60 100 shot a 120 shot a 120 shot a 120 shot a 120 shot'.split(),FY)
print('>> stamina word',hex(v))
sheet('K','kai.png',6)
