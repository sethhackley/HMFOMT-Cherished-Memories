"""A wedding in the boy's game: her lines."""
from where_kai import *
BASE=A+'saves/kai_base.sav'; q=ram(L,R+'build/fomt-plus.gba','q',BASE)
tag='M0_'; run(tag,BASE,'Proc034(1, 1)\nProc038(34)\n',[f'poke={G+0x21B3:x}:{q[G+0x21B3]&0x3f:02x}',day(1,1,12),H(9)],'300 shot a 160 shot a 160 shot a 160 shot a 160 shot a 160 shot a 160 shot a 160 shot a 160 shot a 160 shot a 160 shot a 160 shot'.split())
sheet(tag,'kai.png',4)
