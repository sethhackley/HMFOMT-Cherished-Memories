from st8 import *
T='down=l 10 a 40'
day5=[day(1,1,5),H(8)]
run('IA_',SRC,at(29,264,130,1),NONE+bag(['01280000'])+day5,'start 60 right 20 a 80 right 15 right 15 right 15 right 15 right 15 right 15 shot'.split())
for k,(l,x,y) in enumerate(((2,856,170),(29,264,130))):
    for it in ('01280000','01310000'):
        d=run(f'I{k}{it[3]}_',SRC,at(l,x,y,0),NONE+bag([it]*2)+day5,f'{T} shot a 60 shot'.split()); print('EGG',l,it,d[F+0x54:F+0x58].hex())
film(['IA_','I08_','I01_','I18_','I11_'],3)
