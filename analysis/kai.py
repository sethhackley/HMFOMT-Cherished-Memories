from hus3 import *
OWN=f'poke={G:x}:{d0[G]|4:02x}'
t='a 50 shot '.split()
RES='Proc03F(569, 1)\nProc0C8()\n'
def go(n,l,x,y,f,pre,pokes,st): rom(n,{347:warp(l,x,y,f,pre)}); play(R+f'build/tmp-{n}.gba',f'K{n}_',LOAD+pokes+CLOCK+['200','shot']+st,FY); os.remove(R+f'build/tmp-{n}.gba')
base=married('none')+[OWN,day(3,3,4)]
go('home',35,168,122,1,RES,base+[H(6)],['up:8','10']+t*6)
go('ask',1,160,140,1,'Proc0C8()\n',married('none')+[OWN,day(3,1,6),H(11)],['shot']+t*6)
go('pop',35,72,122,1,RES,[*base,mar('Kai',0),f'poke={P+REC["Kai"]+23:x}:81',f'poke={P+REC["Kai"]+22:x}:40',H(6)],['up:8','10']+t*5)
sheet('K','kai.png',8)
