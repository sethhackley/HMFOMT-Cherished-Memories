import sys; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/analysis')
from newgame import *
from sprmap import d,F,parse
import struct
T='a 170'.split(); A=R+'analysis/'
base=NEW+NAME+'a 200 a 200 a 90 a 110 a 60 a 60'.split()+T*12
st=base[:]; names=[]
for i in range(44):
    st+=T+['shot',f'mem=2000000:{A}w{i}.bin']
play(R+'build/fomt-plus.gba','KB_',st)
s0,n=F['steps']; a0=F['anims'][0]
owner={}
for a in range(F['anims'][1]):
    c,f=struct.unpack_from('<HH',d,a0+4*a)
    owner.setdefault(0x8000000+s0+4*f,[]).append((a,c))
for i in range(44):
    e=open(f'{A}w{i}.bin','rb').read(); out=set()
    for o in range(0,len(e)-8,4):
        v=struct.unpack_from('<I',e,o)[0]
        if v in owner and any(struct.unpack_from('<H',e,o+4)[0]==c for a,c in owner[v]): out.add(tuple(a for a,c in owner[v])[:3])
    print(i,sorted(out))
