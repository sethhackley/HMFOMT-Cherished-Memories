from cel11 import *
fld=[]
for py in range(12):
    for px in range(20):
        v=(2|(5+px%5)<<2|2<<8|5<<12) if py%3!=2 else (1|0x18<<2|8<<8|px%5<<17)
        fld+= [f'poke={FLD+4*(43*py+px)+b:x}:{v>>8*b&255:02x}' for b in range(3)]
home=warp(0).replace('Proc016(576, 288, 176)','Proc016(29, 264, 130)').replace('288, 176','264, 130')
N='a 150 900 shot'.split()
key=lambda v: (v&3,v>>2&31,v>>8&15,v>>12&31) if (v>>2&31)<0x15 and 1<=(v>>8&15)<=7 else None
a=run('CL_',SRC,SLEEP,fld+pre,N)
b=run('CL_',SRC,warp(0)+warp(1)+home+SLEEP,EMPTY+crops+st+fld+pre,N)
c=run('CL_',SRC,warp(0)+warp(1)+SLEEP,EMPTY+crops+st+fld+pre,N)
for n,x in (('home first',b),('asleep in the basement',c)):
    R0,R1=real(a),real(x)
    print(n,'date',x[G+16:G+19].hex(),a[G+16:G+19].hex(),'crops',sum(key(v) is not None for v in R0),'lost or different',sum(key(u)!=key(v) for u,v in zip(R0,R1)),'logs',sum(v>>2&31==0x18 for v in R0),sum(v>>2&31==0x18 for v in R1),'active',x[FLD+4*693+3])
