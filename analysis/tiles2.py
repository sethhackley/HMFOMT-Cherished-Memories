import sys; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/analysis')
from beach6 import *
import struct
T=R+'analysis/'
rom('b1',347,go(1,160,480,2,'Proc0C8()\n')); rom('b0',347,go(1,160,480,2))
CMD=sys.argv[1]
for s in (0,1,2,3): run_('b0',Y3,'F_',WALK+[day(3,s,9),H(10),'a','300',f'{CMD}2000000:{T}b{s}.bin','shot'])
run_('b1',Y3,'F_',WALK+[day(3,0,9),H(10),'a','300',f'{CMD}2000000:{T}bh.bin'])
d=open(R+'roms/fomt.gba','rb').read()
for nm,o,f in (('house',0x106CEC,'bh'),('summer',0x106D1C,'b1')):
    w,h=d[o],d[o+1]; src=open(f'{T}{f}.bin','rb').read(); print(nm,w,h,len(src))
    for k in range(3):
        p=struct.unpack_from('<I',d,o+4+4*k)[0]
        if not p: continue
        p-=0x8000000; rows=[d[p+2*w*i:p+2*w*(i+1)] for i in range(h)]
        for q in (3,4,10):
            a=[];i=0
            while (i:=src.find(rows[q],i))>=0: a.append(hex(i)); i+=1
            print('layer',k,'row',q,a[:5])
