from st3 import *
def P(d,i): v=struct.unpack_from('<I',d,FLD+4*i)[0]&0xFFFFFF; return dict(t=hex(v>>2&63),st=v>>8&15,age=v>>12&31,hp=v>>17&7)
def diff(a,b): return {i:(P(a,i),P(b,i)) for i in range(43*25) if a[FLD+4*i:FLD+4*i+3]!=b[FLD+4*i:FLD+4*i+3]}
if __name__=='__main__':
    run('ST0_',SRC,at(2,700,190,0),NONE+bag(['01310000']*4)+[day(1,1,5),H(8)],stones(10)+f'shot mem=2000000:{A}z0 down=l 10 a 40 a 60 shot right:20 20 down=l 10 a 40 down:4 10 a 60 shot right:30 10 down=l 10 a 40 down:4 10 a 60 shot right:20 10 down=l 10 a 40 down:4 10 a 60 shot mem=2000000:{A}z1'.split())
    a,b=open(A+'z0','rb').read(),open(A+'z1','rb').read(); print('EGG',diff(a,b),count(b),b[F+0x54:F+0x80].hex())
    film(('ST0_',),5)
