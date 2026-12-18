# every byte that could be a leftover: the whole memory holds marks; is the new game's farm clean?
from newgame import *
import struct
A=R+'analysis/'; OFF=0x9DC
JUNK=['120']+[f'poke={0x25d8+OFF+4*i+3:x}:{(b"BASESTON"+bytes([44,1]))[i-1000] if 1000<=i<1010 else 2:02x}' for i in range(1075)]
import sys
ROM=sys.argv[1]
play(ROM,'NG_',['600']+JUNK+NEW+NAME+'a 200 a 200 a 90 a 60 down 20 a 60 a 60 a 60 down 20 a 60 a 60 a 60 a 90 a 60 a 60'.split()+'a 200 '.split()*60+['shot']+'a 200 '.split()*60+['600','shot',f'dumpram={A}z1',f'mem=3000000:{A}z2'])
d=open(A+'z1','rb').read(); w=open(A+'z2','rb').read(); g=struct.unpack_from('<I',w,0xCE0)[0]; print('EGG GAME',hex(g))
g-=0x2000000
print('EGG date',d[g+16:g+19].hex(),'store',{i:d[g+OFF+4*i+3] for i in range(1075) if d[g+OFF+4*i+3]})
