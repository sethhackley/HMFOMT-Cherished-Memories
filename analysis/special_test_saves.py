"""build/special-test.sav (and .gba): the girl and More Friends' special bachelors.
Data 1: single, Spring 9 Year 5, 9:00 at home, 900,000 G, the Blue Feather in her hand, everything all three ask for:
  Won (love 60000, his events seen), the Gourmet (love 60000, five Cooking Festival wins), the Kappa (Year 5, love 60000, his list).
Data 2: married to the Kappa (wedding Summer 8 Year 3), Fall 7 Year 3 at 19:00, love 65535: he goes to bed at 20:00, and the
  next morning is the pregnancy (More Friends 902)."""
from sb1 import *
from visitors import day
import glob, shutil
SAVE2='b 150 start 150 a 150 a 120 right:3 60 shot a 200 shot a 200 shot b 60 b 100 shot'.split()
T=R+'build/tmp-'; a,b=T+'sp1.sav',T+'sp2.sav'; NAME=R+'build/special-test.sav'
rich=[f'poke={G+0x1AA8:x}:{(900000).to_bytes(4,"little").hex()}']
WINS=G+romance.EXTRA_TABLE[romance.FLAG[687]-600][0]
met=lambda k:[f'poke={STORE(special.RECORD_AT+special.RECORD*k+4):x}:01']
KAPPA={671:1,332:5,340:2,365:2,372:2,376:2,377:2,166:2,25:1}
if __name__=='__main__':
    assert not os.path.exists(NAME) or 'again' in os.environ
    for x in glob.glob(R+'analysis/shots/SP*_*'): os.remove(x)
    r=rom('sp1',{347:''.join(f'Proc03F({F[m]}, {v})\n' for m,v in KAPPA.items())})
    play(r,'SP1_',LOAD+love(0,60000)+love(1,60000)+love(2,60000)+met(0)+met(1)+met(2)+flags(f703=1,f706=1)+[f'poke={WINS:x}:05']+rich+[day(5,0,9),H(9),f'poke={G+0x1C34:x}:4b01']+CLOCK+['200','shot']+SAVE+['shot','dumpsav='+a],R+'analysis/sbgirl.sav')
    play(R+'build/fomt-plus.gba','SP2_',LOAD+love(2,65535)+rich+[day(3,2,7),H(19),'60','shot']+SAVE2+['dumpsav='+b],R+'analysis/sb2k.sav')
    x,y=open(a,'rb').read(),open(b,'rb').read(); open(NAME,'wb').write(y[:0x28]+x[0x28:0x4000]+y[0x4000:]); os.remove(a); os.remove(b)
    shutil.copy(R+'build/fomt-plus.gba',R+'build/special-test.gba')
    # check: each slot loads, as Seth will
    shutil.copy(NAME,R+'analysis/c.sav'); k=special.FLAGS.index
    for n,keys in (('1','left:3 40 a 120'),('2','a 120 right:3 40')):
        d=ram(f'600 start 120 start 120 {keys} a 480 shot'.split(),R+'build/special-test.gba',f'SPC{n}_',R+'analysis/c.sav')
        fl=lambda m: d[STORE(special.FIRST+k(m)//4)]>>(2*(k(m)%4))&3
        print('Data',n,'date',d[G+16:G+19].hex(),'girl',d[G+0x21B3]>>6,'love',[d[STORE(special.RECORD_AT+special.RECORD*j)]|d[STORE(special.RECORD_AT+special.RECORD*j+1)]<<8 for j in range(3)],
              'married K',fl(379),'703/706',fl(703),fl(706),'wins',d[WINS],'held',d[G+0x1C34:G+0x1C36].hex(),'money',int.from_bytes(d[G+0x1AA8:G+0x1AAC],'little'))
    os.remove(R+'analysis/c.sav')
    sheet('SP','special_saves.png',6)
