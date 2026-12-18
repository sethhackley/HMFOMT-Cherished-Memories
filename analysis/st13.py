from st8 import *
M=G+0x2e58
def rocks(d): return sum(d[M+4+2*i]&15==4 for i in range(28*20))
for k,(l,x,y,s) in enumerate(((54,120,130,'Proc138(0, 2)'),(309,120,130,'Proc138(1, 1)'))):
    tag=f'SI{k}_'
    d=run(tag,SRC,s+'\n'+at(l,x,y,0),NONE+bag([])+[day(1,1,5),H(8)]+[f'poke={F+0x5C:x}:1d01'],stones(10)+f'shot mem=2000000:{A}z0 up:20 20 b:150 120 shot b:150 120 shot b:150 120 b:150 120 b 120 b 120 left:40 20 b:150 120 shot right:70 20 b:150 120 shot'.split())
    e=open(A+'z0','rb').read(); print('EGG fresh struck',[(sum(q[M+4+2*i]&31==4 for i in range(28*20)),sum(q[M+4+2*i]&31==20 for i in range(28*20))) for q in (e,d)],tag,l,count(d),'rocks before',rocks(e),'after',rocks(d),'bag',d[F+0x60:F+0x80].hex(),'held',d[F+0x54:F+0x58].hex())
film(('SI0_','SI1_'),5)
import struct
print('EGG GAME ptr vs G', hex(G))
for y in range(12): print('EGG',y,' '.join('%02x%02x'%(d[M+4+56*y+2*x],d[M+5+56*y+2*x]) for x in range(28)))
