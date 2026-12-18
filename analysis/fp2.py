# which articles the farmer will not throw into the pond
from fp1 import *
import io,contextlib,sys
ROM=os.environ.get('ROM'); n=int(os.environ.get('N',106))
steps=[]
for i in range(n): steps+=[f'poke={F+0x54:x}:0100{i:02x}00','12','a','60',f'mem=2000000:{A}q{i}',f'poke={F+0x54:x}:0500ffff','12']
d=run('FQ_',SAV,at(2,196,330,3),NONE+[day(1,1,5),H(10)],steps)
kept=[]
for i in range(n):
    r=open(A+f'q{i}','rb').read(); os.remove(A+f'q{i}')
    if r[F+0x54]!=5: kept.append((i,r[F+0x54:F+0x58].hex()))
print('EGG kept',kept)
