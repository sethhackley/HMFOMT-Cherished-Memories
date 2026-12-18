"""How long one game minute lasts outdoors, from 4:30 AM, and what hour/minute the save gives."""
from tv444b import *
src=A+'saves/boy_Mary_wed.sav'; base='600 start 120 start 120 a 120 a 480'.split()+[f'poke={G+0x12:x}:{4|(30&7)<<5:02x}',f'poke={G+0x13:x}:{0x78|30>>3:02x}']+'down:60 10 left:26 10 down:40 200 left:10 down:60 250'.split()
for n in (0,60,120,180,240,600,1200):
    d=ram(base+[str(n),'shot'],R+'build/fomt-plus.gba','CK',src); v=d[G+0x12]|d[G+0x13]<<8
    print(n,f'{v&31}:{v>>5&63:02}')
