"""Ring scenes: rt2.py b|g"""
from rt1 import *
import sys,os
def own(d): return bin(d[SV(1018)]|256)[3:],d[SV(1019)],[d[SV(1020+k)] for k in range(6)]
def scene(tag,src,n,b=0,pre=[],steps='a 110 shot '*14,s=None):
    d=run(tag,src,s or f'Proc034(2, 1)\nProc038({n})\n',(['left:8','20'] if 'boy' in src else [])+pre+bag([])+NONE+rings(b),steps.split()); print('EGG',tag,n,*own(d),'held',d[F+0x54:F+0x58].hex()); return d
def loves(n,v=60000): return []
if __name__=='__main__':
    w=os.environ['WHICH']
    if w=='dates':
        for k,n in enumerate((1301,1302,1303,1304,1305)): scene(f'T{k}_',BOY,n,0,[day(1,3,24),H(18)])
        film([f'T{k}_' for k in range(5)],14)
    if w=='home':
        scene('T0_',BOY,1306,0x77^0x20,[day(1,3,24),H(18)],'a 110 shot '*20); scene('T1_',BOY,825,0x7d,[H(10)],'200 shot '+'a 110 shot '*12); film(['T0_','T1_'],14)
