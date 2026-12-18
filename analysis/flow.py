"""The whole way: propose to a man, sleep until the wedding, the morning after. flow.py NAME"""
from hus3 import *
F=romance.FLAG
N={'Rick':(992,range(72,81)),'Kai':(1025,range(81,91)),'Cliff':(996,range(91,101)),'Gray':(1026,range(101,110)),'Doctor':(998,range(111,120))}
SAVE='start 120 a 150 a 120 a 200 a 200'.split(); L='600 start 120 start 120 a 120 a 480'.split()
T1=R+f'analysis/flow1{sys.argv[1]}.sav'; T2=R+f'analysis/flow2{sys.argv[1]}.sav'; T3=R+'analysis/flow3.sav'
# a festival day: everyone is at home all day (where, and below or beside him)
AT={'Rick':(11,72,96,1),'Cliff':(23,272,88,1),'Gray':(23,208,160,0),'Doctor':(20,192,224,1),'Kai':(1,160,140,1)}; DAY={'Rick':(3,1,1),'Cliff':(3,1,1),'Gray':(3,1,1),'Doctor':(3,1,1),'Kai':(3,1,9),'Boy':(3,1,1)}
def stage1(n):
    sid,ev=N[n]; ev=list(ev)
    clear=[F[m] for m in (79,80,89,90,99,100,108,109,118,119,124,125,126,127,133,134,378,379,389,390,400,401,132,141,142,149,150,157,158) if m in F and F[m]<600]
    s=''.join(f'Proc03F({f}, 0)\n' for f in clear)+''.join(f'Proc03F({F[m]}, 2)\n' for m in ev[:-2] if m in F)
    s+=f'Proc03F({F[25]}, 1)\n '+warp(*AT[n],'Proc0C8()\n')
    rom('fl',{347:s}); love=f'poke={P+REC[n]+20:x}:60ea'
    play(R+'build/tmp-fl.gba','F1_',LOAD+married('none')+[love,f'poke={G+0x1C34:x}:4b01',day(*DAY[n]),H(10)]+CLOCK+['200','shot']+{'Doctor':['700','left:4','40']}.get(n,[])+['b:8','60','shot']+'a 110 shot'.split()*16+SAVE+['dumpsav='+T1],FY); sheet('F1_',f'flow1{n}.png',8)
if __name__=='__main__':
    n=sys.argv[1]
    for x in __import__('glob').glob(R+'analysis/shots/F[123]_*'): os.remove(x)
    stage1(n); d=ram(L,R+'build/fomt-plus.gba','q',T1); print('date',d[G+16:G+19].hex(),'count',d[P+REC[n]+22]&7,'flags',d[G+0x2140:G+0x2160].hex())
