from st8 import *
day5=[day(1,1,5),H(8)]
run('JA_',SRC,at(29,264,130,1),NONE+bag(['01280000'])+day5,'start 60 right 20 a 80 right 15 right 15 right 15 right 15 right 15 shot'.split())
row=[obj(155+k,0x16,1,31) for k in range(3)]+[obj(160+k,0x18) for k in range(2)]+[obj(163,0x1A),obj(152,0x16)]
run('JB_',SRC,at(2,700,230,0),NONE+bag(['01280000'])+day5+clear+row,'20 down=l 10 a 40 shot'.split())
film(['JA_','JB_'],2)
from PIL import Image
im=Image.open(R+'analysis/shots/kai.png'); im.resize((im.width*3,im.height*3),0).save(R+'analysis/shots/kai.png')
