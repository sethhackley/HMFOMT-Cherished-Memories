"""build/finestone-test.sav: Data 1 the girl in front of the stone shed in summer, rocks on the field below, short on lumber;
Data 2 the boy at Gotz's on Fall 30 (in winter every plot is soil 3, snow; forcing the date skips that and the field is black) with lumber and stones for everything."""
from st10 import *
import shutil
T=R+'build/tmp-'; a,b=T+'s1.sav',T+'s2.sav'; NAME=R+'build/finestone-test.sav'
rich=[f'poke={G+0x1AA8:x}:{(900000).to_bytes(4,"little").hex()}']
def tools(): return [f'poke={F+0x84:x}:08000000'+'1501'+'0d01'+'5100'*6,f'poke={F+0x5C:x}:1d01']
plots=[obj(43*r+c,0) if 0 else f'poke={FLD+4*(43*r+c):x}:000000' for r in range(9) for c in range(26,43)]
rocks=[obj(43*2+c,0x16) for c in (30,31,32)]+big(43*2+34,0x1F,3)+big(43*2+38,0x23,6)
if __name__=='__main__':
    assert not os.path.exists(NAME) or 'again' in os.environ
    run('TA1_',SRC,'Proc03F(40, 100)\n'+at(2,856,124,1),NONE+rich+bag(['01280000']*3+['01310000'])+tools()+[day(1,1,5),H(8)]+plots+rocks,stones(300)+['shot']+SAVE_+['shot'],a)
    run('TA2_',BOY,'Proc03F(40, 999)\n'+at(40,200,125,1),['left:8','20']+NONE+rich+bag(['01280000']*2)+tools()+[day(1,2,30),H(12)],stones(999)+['shot']+SAVE2,b)
    x,y=open(a,'rb').read(),open(b,'rb').read(); open(NAME,'wb').write(y[:0x28]+x[0x28:0x4000]+y[0x4000:]); os.remove(a); os.remove(b)
    for k,keys in (('1','left:3 40 a 120'),('2','a 120 right:3 40')):
        shutil.copy(NAME,A+'c.sav')
        more='a 60 shot down:60 20 shot left:40 20 shot' if k=='1' else 'a 60 a 100 shot a 100 shot'
        play(R+'build/fomt-plus.gba',f'TB{k}_',f'600 start 120 start 120 {keys} a 480 mem=2000000:{A}z1 shot {more}'.split(),A+'c.sav')
        d=open(A+'z1','rb').read(); print('EGG',k,'date',d[G+16:G+19].hex(),count(d),'lumber',int.from_bytes(d[G+0x24:G+0x26],'little')&0x3FF,'gold',int.from_bytes(d[G+0x1AA8:G+0x1AAC],'little'),'bag',d[F+0x54:F+0x98].hex())
    os.remove(A+'c.sav'); film(('TA1_','TA2_','TB1_','TB2_'),6)
