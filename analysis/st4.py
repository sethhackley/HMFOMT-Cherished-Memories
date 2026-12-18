from st3 import *
day5=[day(1,0,5),H(12)]
d=run('ST0_',SRC,at(2,856,124,1),NONE+bag([])+day5,stones(257)+'a 60 shot a 60 shot'.split()+stones(0)+'a 100 shot a 100 shot'.split())
print('EGG put back, empty',d[F+0x54:F+0x58].hex(),count(d))
d=run('ST1_',SRC,at(2,824,124,1),NONE+bag([])+day5,stones(257)+'a 160 shot a 100 shot'.split()); print('EGG sign',count(d))
d=run('ST2_',SRC,at(2,856,124,1),NONE+bag(['01310000'])+day5,stones(999)+'down=l 10 a 40 a 100 shot a 60 shot'.split()); print('EGG full',d[F+0x54:F+0x58].hex(),count(d))
film(('ST0_','ST1_','ST2_'),4)
