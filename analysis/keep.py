from kai2 import *
for a in range(59,64):
    rom('k',{347:f'Proc049({a})\n'})
    play(R+'build/tmp-k.gba',f'K{a}_',LOAD+married('none')+CLOCK+'60 start 60 right 15 a 60 right 12 right 12 right 12 right 12 right 12 up 20 shot'.split(),FY)
sheet('K','kai.png',5)
