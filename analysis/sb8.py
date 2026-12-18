"""Special bachelors, test 8: sb8.py WHO: from the pregnancy save (sb7WHO.sav), the counter at 59: sleep twice: the birth, the baby in bed."""
from sb1 import *
from visitors import day
import glob
who=sys.argv[1] if len(sys.argv)>1 else 'Gourmet'
for x in glob.glob(R+f'analysis/shots/S8{who}_*'): os.remove(x)
SL='Proc034(2, 1)\nProc05C(50, -5)\nProc038(988)\n'
r=rom('sl8',{347:SL,350:SL})
Lw='600 start 120 start 120 a 120 a 180 a 300 down:12 left:30 left:30 left:30 up:40 up:40 up:40'.split()
d=ram(Lw+[f'poke={G+0x2144:x}:3b','a','shot']+'500 shot a 100 shot'.split()*2+'a 130 shot'.split()*40+'600 shot'.split()+SAVE+['dumpsav='+R+f'analysis/sb8{who}.sav'],r,f'S8{who}_',R+f'analysis/sb7{who}.sav')
sheet(f'S8{who}_',f'sb8{who}.png',8)
print('date',d[G+16:G+19].hex(),'counter',d[G+0x2144],'child',d[P+3]&2,'stage',d[P+0x28],'age',d[P+0x29],'name',d[P+0x18:P+0x20])
