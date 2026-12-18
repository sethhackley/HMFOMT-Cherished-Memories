from st10 import *
from cellar import warp as cel
full=EMPTY if 'EMPTY' in globals() else []
T='down=l 10 a 40'
# a bed: place two, leave for the farm, come back
d=run('SB0_',SRC,cel(0),full+NONE+bag(['01310000']*3)+[day(1,1,5),H(8)],stones(10)+f'shot {T} a 60 shot right:20 20 {T} down:3 10 a 60 shot down:40 20 shot mem=2000000:{A}z0 up:20 20 left:110 20 shot'.split())
e=open(A+'z0','rb').read(); print('EGG bed',{i:P(e,i) for r in range(7) for i in range(43*r,43*r+11) if P(e,i)['st']},'loc',e[F:F+8].hex(),'after',d[F:F+8].hex(),'store',[i for i in range(693) if d[FLD+4*i+3]][:12])
U='a 60 a 100 '+'down 10 '*8
gotz('GH_',999,999,U+'a 60 '+'down 10 '*2+'a 100 a 100 shot down 20 shot a 100 shot',BOY)
film(['SB0_','GH_'],6)
