"""Films in the basement: cellar.py NAME; from goddess_save's helpers"""
import sys; stage=sys.argv[1]; _a=sys.argv; sys.argv=['x','Rick']
from family import *
import basement as B_, basement_art as ART
SRC=A+'saves/kai_base.sav'; FLD=G+0x9DC
store=lambda i,v: f'poke={FLD+4*i+3:x}:{v:02x}'
EMPTY=[store(i,0) for i in range(1075)]+[store(1000+i,b) for i,b in enumerate(b'BASE')]
def plot(room,px,py,soil,typ,stage,age=0,dur=0):
    v=soil|typ<<2|stage<<8|age<<12; i=3*(77*room+11*py+px); return [store(i+b,v>>8*b&255) for b in range(3)]
def warp(n,x=288,y=176): return f'Proc034(2, 1)\nProc016({576+n}, {x}, {y})\nSetEntityPosition(0, {x}, {y}, 0)\nProc035(2, 1)\n'
def go(tag,script,pre,steps,src=SRC,out=None,cols=4):
    d=run(tag,src,script,pre,steps,out); sheet(tag,'kai.png',cols); return d
