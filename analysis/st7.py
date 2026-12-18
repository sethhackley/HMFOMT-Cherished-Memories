from st6 import *
clear=[f'poke={FLD+4*i:x}:000000' for r in range(6) for i in range(43*r,43*r+43)]
T='down=l 10 a 40'
run('ST0_',SRC,at(2,700,230,0),NONE+bag(['01310000']*5)+[day(1,1,5),H(8)]+clear,stones(10)+f'shot mem=2000000:{A}z0 {T} shot a 30 shot right:14 20 {T} shot down:3 10 a 60 shot right:14 10 {T} down:3 10 a 60 shot right:14 10 {T} down:3 10 a 60 shot mem=2000000:{A}z1'.split())
a,b=open(A+'z0','rb').read(),open(A+'z1','rb').read(); print('EGG',diff(a,b),count(b),b[F+0x54:F+0x80].hex())
film(('ST0_',),4)
