"""Bed and diary in the beach house: before Kai moves in, with Kai and Popuri, with Kai alone (boy). Bed, then diary."""
import sys; sys.argv=['x','Rick']
from flow import *
import glob
for x in glob.glob(R+'analysis/shots/K*'): os.remove(x)
i=0
for girl,res,w in ((1,0,0),(1,1,1),(0,0,0),(0,1,1),(0,1,0)):
    s=('Proc03F(569, 1)\n' if res else '')+('Proc03F(126, 2)\nProc03F(127, 2)\n' if w else ''); m=married('none')
    for x,y,f,k in ((188,76,3,'right:4'),(190,70,1,'up:30')):
        rom('hb',{347:s+warp(35,x,y,f,'Proc0C8()\n')})
        play(R+'build/tmp-hb.gba',f'K{i:02d}_',LOAD+(m if girl else m[1:])+[day(3,1,9),H(10)]+CLOCK+f'200 {k} 10 a 110 shot a 140 shot'.split(),FY); i+=1
sheet('K','kai.png',4)
