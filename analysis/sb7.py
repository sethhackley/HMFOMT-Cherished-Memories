"""Special bachelors, test 7: sb7.py WHO: from his wedding save (sb2/sb2g/sb2k, wedding Summer 8 Y3), love 65535, sleep into Fall 10: the pregnancy morning."""
from sb1 import *
from visitors import day
import glob
who=sys.argv[1] if len(sys.argv)>1 else 'Gourmet'
src,ks={'Won':('sb2',0),'Gourmet':('sb2g',1),'Kappa':('sb2k',2)}[who]
for x in glob.glob(R+f'analysis/shots/S7{who}_*'): os.remove(x)
SL='Proc034(2, 1)\nProc05C(50, -5)\nProc038(988)\n'
r=rom('sl7',{347:SL,350:SL})   # the calendar or the mirror, wherever the walk ends
Lw='600 start 120 start 120 a 120 a 180 a 300 down:12 left:30 left:30 left:30 up:40 up:40 up:40'.split()
d=ram(Lw+love(ks,65535)+[day(3,2,9),f'poke={G+0x12:x}:06','a','shot']+'500 shot a 100 shot'.split()*2+'a 130 shot'.split()*30+SAVE+['dumpsav='+R+f'analysis/sb7{who}.sav'],r,f'S7{who}_',R+f'analysis/{src}.sav')
sheet(f'S7{who}_',f'sb7{who}.png',8)
print('date',d[G+16:G+19].hex(),'counter',d[G+0x2144],'family',d[G+0x2114:G+0x2120].hex() if False else '')
k=special.FLAGS.index
fl=lambda m: d[STORE(special.FIRST+k(m)//4)]>>(2*(k(m)%4))&3
print('401',fl(401),'402',fl(402),'407',fl(407),'408',fl(408),'love',d[STORE(special.RECORD_AT+special.RECORD*ks)]|d[STORE(special.RECORD_AT+special.RECORD*ks+1)]<<8,'wedding',d[STORE(special.WEDDING_AT)],d[STORE(special.WEDDING_AT+1)])
