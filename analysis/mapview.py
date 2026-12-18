import sys; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/mod')
from mapdata import *
R='/var/home/Seth/Projects/fomt-plus/'; rom=open(R+'fomt/baserom.gba','rb').read()
if __name__=='__main__':
    for n in map(int,sys.argv[1:]):
        m=Map(rom,n); print(n,m.w,m.h,len(m.img),len(m.pal),[len(l) for l in m.layers],[sorted({e>>12 for e in l}) for l in m.layers])
        draw(m.img,m.pal,m.layers,m.w,m.h).save(R+f'analysis/shots/map{n}.png')
