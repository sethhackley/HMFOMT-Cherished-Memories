from st8 import *
for n in (3,4): run(f'K{n}_',SRC,at(29,264,130,1),NONE+bag(['01280000'])+[day(1,1,5),H(8)],('start 60 right 20 a 80 '+'right 15 '*n+'40 shot').split())
film(['K3_','K4_'],1)
