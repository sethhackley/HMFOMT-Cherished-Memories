"""Kai and Popuri on their walks, always on screen (off screen the game just places them by the clock, which hides a stuck walk)."""
import sys; sys.argv=['x','Rick']
from flow import *
import glob
for x in glob.glob(R+'analysis/shots/K*'): os.remove(x)
o=P+REC['Kai']+22; v=int.from_bytes(d0[o:o+2],'little')&~0x1c7|5<<6
def film(i,d,h,m,rain=0,n=12,w=50,at=(180,520)):
    rom('do',{347:'Proc03F(569, 1)\nProc03F(126, 2)\n'+warp(1,*at,0,'Proc0C8()\n')})
    play(R+'build/tmp-do.gba',f'K{i}_',LOAD+married('none')+[f'poke={o:x}:{v&255:02x}{v>>8:02x}',day(3,1,d),f'poke={G+8:x}:{rain:02x}',f'poke={G+0x12:x}:{h|(m&7)<<5:02x}{m>>3:02x}']+CLOCK+['60']+['shot',str(w)]*n,FY)
film(0,5,8,35); film(1,5,8,46); film(2,5,9,59,1); film(3,4,13,34)                       # leaving: Kai, Popuri, her in the rain, his Sunday
film(4,5,8,48,n=12,w=55,at=(150,400)); film(5,5,9,0,n=12,w=80,at=(190,210))              # past the towels, arriving
film(6,5,18,59,n=12,at=(120,220)); film(7,5,19,10,n=12,w=70); film(8,4,15,59,n=12,w=50,at=(190,330)); film(9,5,20,4,n=12,w=60)   # home again
sheet('K','kai.png',12); os.remove(R+'build/tmp-do.gba')
