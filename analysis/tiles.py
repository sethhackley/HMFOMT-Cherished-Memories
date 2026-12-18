import sys; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/analysis')
from beach6 import *
import struct
rom('b1',347,go(1,160,480,2,'Proc0C8()\n')); rom('b0',347,go(1,160,480,2))
T=R+'analysis/'
for s in (0,1,2,3): run_('b0',Y3,'F_',WALK+[day(3,s,9),H(10),'a','300',f'dumpram={T}b{s}.bin'])
run_('b1',Y3,'F_',WALK+[day(3,0,9),H(10),'a','300',f'dumpram={T}bh.bin'])
d=open(R+'roms/fomt.gba','rb').read(); r=open(T+'bh.bin','rb').read(); print(len(r))
for nm,o in (('house',0x106CEC),('summer',0x106D1C)):
    w,h=d[o],d[o+1]; print(nm,w,h)
    for k in range(3):
        p=struct.unpack_from('<I',d,o+4+4*k)[0]
        if not p: continue
        p-=0x8000000; rows=[d[p+2*w*i:p+2*w*(i+1)] for i in range(h)]
        src=r if nm=='house' else open(T+'b1.bin','rb').read()
        a=[];i=0
        while (i:=src.find(rows[3],i))>=0: a.append(i); i+=1
        b=[];i=0
        while (i:=src.find(rows[4],i))>=0: b.append(i); i+=1
        print('layer',k,[hex(x) for x in a[:6]],[hex(x) for x in b[:6]])
