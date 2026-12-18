import sys; sys.argv=['x','x']
from cel14 import EMPTY as E14
from st10 import *
import family
T='down=l 10 a 40'
UPB='up:20 20'
d=run('SB0_',SRC,at(576,300,200,0),NONE+E14+bag(['01280000']*3)+[day(1,1,5),H(8)],stones(10)+f'shot {T} down:4 10 a 60 shot right:20 20 {T} down:4 10 a 60 shot mem=2000000:{A}z0 up:30 20 left:110 60 shot'.split())
e=open(A+'z0','rb').read(); print('EGG bed',{i:P(e,i) for r in range(7) for i in range(43*r,43*r+11) if P(e,i)['st']},'loc',e[F:F+8].hex(),'after',d[F:F+8].hex(),'magic',bytes(d[FLD+4*(1000+i)+3] for i in range(8)),count(d))
film(['SB0_'],5)

# Gotz finishes the first level with 300 stones in the shed
d=run('SB1_',SRC,family.SLEEP,NONE+[day(1,1,11),H(20),f'poke={G+0x1F78:x}:1f01'],stones(300)+'600 b 100 b 100 600 shot'.split())
print('EGG finished',bytes(d[FLD+4*(1000+i)+3] for i in range(4)),'missing',d[FLD+4*710+3],count(d))
