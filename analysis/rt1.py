"""The rings on the property page and the Farm Degree in the memo: rt1.py"""
from st10 import *
SV=lambda i:FLD+4*i+3
def rings(b): return ['poke=%x:%s'%(SV(1026+i),'%02x'%c) for i,c in enumerate(b'RING')]+[f'poke={SV(1018):x}:{b:02x}']+[f'poke={SV(1019+k):x}:00' for k in range(7)]
def menus(tag,src,b,pre=[]):
    return run(tag,src,at(2,196,330,3),pre+[H(10)]+(rings(b) if b is not None else []),'start 100 right 30 right 30 right 30 right 30 a 100 shot b 100 right 30 a 100 shot down=down 150 shot right 100 shot left 100 shot left 100 shot right 100 right 100 right 100 shot'.split())
if __name__=='__main__':
    menus('RA_',SRC,0x7f); menus('RB_',BOY,0x25,['left:8','20']); menus('RC_',SRC,None)
    film(['RA_','RB_','RC_'],4)
