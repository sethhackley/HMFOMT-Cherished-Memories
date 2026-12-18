from st8 import *
import struct
rr=open(R+'fomt/baserom.gba','rb').read()
for i in range(116):
    k,l,x,y=struct.unpack_from('<IIhh',rr,0x1043bc+12*i)
    if k in (19,20): 
        done=set()
        if k in globals().setdefault('seen',{}): continue
        seen[k]=1
        tag=f'SM{k}_'
        d=run(tag,SRC,at(l,x,y-18,0),NONE+bag([])+[day(1,1,5),H(8)]+[f'poke={F+0x5C:x}:1d01'],stones(10)+'shot down:4 20 b:150 120 shot b:150 120 shot b:150 120 shot b:150 120 shot b:150 120 shot'.split())
        print('EGG',tag,i,l,x,y,count(d))
film(('SM19_','SM20_'),6)
