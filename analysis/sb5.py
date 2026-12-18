"""Special bachelors, test 5: the Kappa's proposal at the lake (girl, year 5, love 60000, his long list, the feather)."""
from sb1 import *
from visitors import day
NEED={671:1,332:5,340:2,365:2,372:2,376:2,377:2,166:2,25:1}
if __name__=='__main__':
    x,y,f=(int(a) for a in sys.argv[1:4]) if len(sys.argv)>3 else (310,370,0)
    for g in __import__('glob').glob(R+'analysis/shots/S5_*'): os.remove(g)
    pre=''.join(f'Proc03F({F[m]}, {v})\n' for m,v in NEED.items())
    r=rom('s5',{347:pre+warp(0,x,y,f)})
    d=ram(LOAD+love(2,60000)+[day(5,1,10),H(10),f'poke={G+0x1C34:x}:4b01']+CLOCK+['300','shot','b:8','60','shot']+'a 110 shot'.split()*8+'300 shot'.split()+SAVE+['dumpsav='+R+'analysis/sb5.sav'],r,'S5_',R+'analysis/sbgirl.sav')
    sheet('S5_','sb5.png',6)
    k=special.FLAGS.index
    print('kappa love', d[STORE(special.RECORD_AT+2*special.RECORD)]|d[STORE(special.RECORD_AT+2*special.RECORD+1)]<<8, 'engaged', d[STORE(special.FIRST+k(378)//4)]>>(2*(k(378)%4))&3)
