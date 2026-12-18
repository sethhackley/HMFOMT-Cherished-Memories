from st8 import *
T='down=l 10 a 40'
h=lambda d:d[F+0x54:F+0x58].hex()
day5=[day(1,1,5),H(8)]
d=run('FA_',SRC,at(2,856,124,1),NONE+bag([])+day5,stones(50)+'a 60 shot a 60 shot a 60'.split()+['shot']); print('EGG out, in, out',h(d),count(d))
d=run('FB_',SRC,at(2,856,124,1),NONE+bag(['01310000'])+day5,stones(50)+f'{T} shot a 60 shot'.split()); print('EGG raw stone into the shed',h(d),count(d))
d=run('FC_',SRC,at(2,824,124,1),NONE+bag([])+day5,stones(257)+'a 160 shot'.split())
d=run('FD_',SRC,at(2,700,230,0),NONE+bag(['01280000']*3+['01310000'])+day5+clear,stones(10)+f'{T} shot a 60 shot right:20 20 {T} down:4 10 a 60 right:20 20 {T} down:4 10 a 60 right:20 20 {T} down:4 10 a 60 shot mem=2000000:{A}z0 a 60 shot'.split())
e=open(A+'z0','rb').read(); print('EGG placed',{i:P(e,i) for i in range(150,260) if P(e,i)['st']},'picked up',h(d))
d=run('FE_',SRC,at(2,700,230,0),NONE+bag([])+day5+clear+[obj(198,0x16,1,31)],stones(10)+'a 60 shot'.split()); print('EGG post picked up',h(d),P(d,198))
d=run('FF_',SRC,at(2,700,230,0),NONE+bag([])+day5+clear+[obj(198,0x16,1,31),f'poke={F+0x5C:x}:1d01'],stones(10)+'b 90 shot'.split()); print('EGG post hammered',h(d),count(d))
d=run('FG_',SRC,at(29,264,130,1),NONE+bag(['01280000'])+day5,'start 60 shot right 40 shot right 40 shot a 60 shot'.split())
film([f'F{c}_' for c in 'ABCDEFG'],6)
