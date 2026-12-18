"""Where Popuri goes while she lives in the beach house: noon, at her family's."""
import sys; sys.argv=['x','Rick']
from flow import *
import glob
for x in glob.glob(R+'analysis/shots/K*'): os.remove(x)
o=P+REC['Kai']+22; v=int.from_bytes(d0[o:o+2],'little')&~0x1c7|5<<6
for i,(l,x,y,h) in enumerate(((10,150,130,12),(7,560,250,12),(35,120,130,7),(35,120,130,20))):
    rom('rd',{347:'Proc03F(569, 1)\nProc03F(126, 2)\n'+warp(l,x,y,1,'Proc0C8()\n')})
    play(R+'build/tmp-rd.gba',f'K{i}_',LOAD+married('none')+[f'poke={o:x}:{v&255:02x}{v>>8:02x}',day(3,3,4),H(h)]+CLOCK+'200 shot 200 shot'.split(),FY)
sheet('K','kai.png',4); os.remove(R+'build/tmp-rd.gba')
