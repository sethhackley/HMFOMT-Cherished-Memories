"""Special bachelors, test 4: the Gourmet's proposal at the square, 19:00 (girl, love 60000, 5 Cooking Festival wins, the feather)."""
from sb1 import *
WINS=G+romance.EXTRA_TABLE[romance.FLAG[687]-600][0]
if __name__=='__main__':
    for x in __import__('glob').glob(R+'analysis/shots/S4_*'): os.remove(x)
    r=rom('s4',{347:f'Proc03F({F[25]}, 1)\n'+warp(6,353,92,1,'Proc0C8()\n')})
    d=ram(LOAD+love(1,60000)+[f'poke={WINS:x}:05',H(19),f'poke={G+0x1C34:x}:4b01']+[f'poke={STORE(special.RECORD_AT+special.RECORD+4):x}:01']+CLOCK+['300','up:2','40','shot','b:8','60','shot']+'a 110 shot'.split()*12+'300 shot'.split()+SAVE+['dumpsav='+R+'analysis/sb4.sav'],r,'S4_',R+'analysis/sbgirl.sav')
    sheet('S4_','sb4.png',6)
    k=special.FLAGS.index
    print('gourmet love', d[STORE(special.RECORD_AT+special.RECORD)]|d[STORE(special.RECORD_AT+special.RECORD+1)]<<8, 'engaged', d[STORE(special.FIRST+k(400)//4)]>>(2*(k(400)%4))&3)
