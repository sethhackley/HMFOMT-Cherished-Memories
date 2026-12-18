"""Special bachelors, test 2: sb2.py [Won|Gourmet|Kappa]: from sb1/sb4/sb5.sav (engaged, Spring 30 Y3): sleep into Summer 8 (7 is a festival), the wedding (flow2.py's way)."""
from sb1 import *
from visitors import day
import glob
who=sys.argv[1] if len(sys.argv)>1 else 'Won'
src,out,mf={'Won':('sb1','sb2',390),'Gourmet':('sb4','sb2g',401),'Kappa':('sb5','sb2k',379)}[who]
for x in glob.glob(R+'analysis/shots/S2_*'): os.remove(x)
r=rom('sl2',{347:'Proc034(2, 1)\nProc05C(50, -5)\nProc038(988)\n'})
Lw='600 start 120 start 120 a 120 a 180 a 300 down:12 left:30 left:30 left:30 up:40 up:40 up:40'.split()
d=ram(Lw+[day(3,1,7),f'poke={G+0x12:x}:06','a','shot']+'500 shot a 100 shot'.split()*3+'a 130 shot'.split()*25+'a 300 shot'.split()*8+'a 100 shot'.split()*6+['600','shot']*3+['a','300','shot']*6+['b','100','b','100','shot']+[x for s in SAVE for x in ((s,'shot') if s=='a' else (s,))]+['shot','dumpsav='+R+f'analysis/{out}.sav'],r,'S2_',R+f'analysis/{src}.sav')
sheet('S2_',f'{out}.png',10)
k=special.FLAGS.index
print('wedding',d[STORE(special.WEDDING_AT)],d[STORE(special.WEDDING_AT+1)],'date',d[G+16:G+19].hex(),'married',who, d[STORE(special.FIRST+k(mf)//4)]>>(2*(k(mf)%4))&3)
