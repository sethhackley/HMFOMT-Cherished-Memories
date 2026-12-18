from hus1 import *
H=lambda h,m=0: f'poke={G+0x12:x}:{h:02x}'
def warp(l,x,y,f,pre=''): return f'Proc034(2, 1)\n{pre}Proc016({l}, {x}, {y})\nSetEntityPosition(0, {x}, {y}, {f})\nProc035(2, 1)\n'
def married(n): return [GIRL,*[mar(k,6 if k==n else 0) for k in REC]]
if __name__=='__main__':
    for l,x,y,tag in ((29,256,185,'K'),(29,400,-20,'B')): rom('w'+tag,{347:warp(l,x,y,1,'Proc0C8()\n')})
    for n in REC:
        play(R+'build/tmp-wK.gba',f'P{n}_a',LOAD+married(n)+[H(7)]+CLOCK+'300 shot 300 shot'.split(),FY)
        play(R+'build/tmp-wB.gba',f'P{n}_b',LOAD+married(n)+[H(23)]+CLOCK+'300 shot 300 shot 300 shot'.split(),FY)
    sheet('P','hus3.png',5)
