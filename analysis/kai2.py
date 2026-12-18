from hus3 import *
t='a 50 shot '.split()
def go(n,l,x,y,f,pre,pokes,st): rom(n,{347:warp(l,x,y,f,pre)}); play(R+f'build/tmp-{n}.gba',f'K{n}_',LOAD+pokes+CLOCK+['200','shot']+st,FY); os.remove(R+f'build/tmp-{n}.gba')
if __name__=='__main__':
    go('a',1,160,140,1,'Proc0C8()\n',married('none')+[day(3,1,6),H(11)],t*5)
    go('b',29,256,172,1,'Proc0C8()\n',married('Kai')+[day(3,1,6),H(7)],['up:10','10']+t*5)
    go('c',29,256,172,1,'Proc0C8()\n',married('Rick')+[day(3,1,6),H(7)],['up:10','10']+t*5)
    sheet('K','kai.png',6)
