from st8 import *
T='down=l 10 a 40'
day5=[day(1,1,5),H(8)]
for i,it in enumerate(('01280000','015a0000','01310000')):
    run(f'FP{i}_',SRC,at(2,700,230,0),NONE+bag([it]*4)+day5+clear,stones(10)+f'{T} shot right:14 10 a 60 shot'.split())
film(['FP0_','FP1_','FP2_'],2)
