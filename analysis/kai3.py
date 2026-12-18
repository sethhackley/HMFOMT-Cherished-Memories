from kai2 import *
NO=f'poke={G:x}:{d0[G]&~4:02x}'
go('a',1,160,140,1,'Proc0C8()\n',married('none')+[NO,day(3,1,9),H(11)],t*5)
n='b'
D={'Kai':1025,'Rick':992,'Cliff':None}
def hus(n,sid,h=7,dd=(3,1,9)):
    rom(n,{347:f'Proc034(2, 1)\nProc0C8()\nProc016(29, 256, 185)\nSetEntityPosition(0, 256, 185, 1)\nProc035(2, 1)\nProc037(20)\nProc038({sid})\n'})
    play(R+f'build/tmp-{n}.gba',f'K{n}_',LOAD+married({'b':'Kai','c':'Rick','d':'Cliff','e':'Gray','f':'Doctor'}[n])+[NO,day(*dd),H(h)]+CLOCK+['200','shot']+t*5,FY); os.remove(R+f'build/tmp-{n}.gba')
hus('b',1025); hus('c',992)
sheet('K','kai.png',6)
