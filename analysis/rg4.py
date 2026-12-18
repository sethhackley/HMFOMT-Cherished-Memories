import os; from st10 import *
T=os.environ['T']; SAV=A+'saves/kai_base.sav'
D=lambda n:[f'mem=6000000:{T}/{n}.vram',f'mem=5000000:{T}/{n}.pal',f'mem=7000000:{T}/{n}.oam','shot']
run('RD_',SAV,at(2,196,330,3),[H(10)],'start 100 right 30 right 30 right 30 right 30 a 100'.split()+D('e0')+'down=down 130'.split()+D('e1')+'b 100 right 30 a 100'.split()+D('e2')+'left 100'.split()+D('e3')+'down=down 200'.split()+D('e4'))
film(['RD_'],5)
