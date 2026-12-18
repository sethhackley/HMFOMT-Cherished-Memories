"""build/rings-test.sav: Data 1 the girl, married to Rick, Winter 24 at noon by the mailbox with four rings, the fifth in the box,
a few steps short of ten million, dinner at home on entering the house before 18:00. Data 2 the boy with Mary, Winter 14 in the evening: to bed."""
from rt3 import *
import shutil
T=R+'build/tmp-'; a,b=T+'s1.sav',T+'s2.sav'; NAME=R+'build/rings-test.sav'
rich=[f'poke={G+0x1AA8:x}:{(900000).to_bytes(4,"little").hex()}']
ped=[f'poke={F+0x5C:x}:4c01']
def steps(n): return [f'poke={F+0x47:x}:{(n&1)<<7:02x}',f'poke={F+0x48:x}:{(n>>1).to_bytes(4,"little").hex()}']
MAIL='var var_0\nfor var_0 = 77; var_0 <= 133; ++var_0\n{\nProc0FB(var_0)\n}\nProc0FB(135)\n'+fl(romance.RINGS+14,1)
snow=[f'poke={FLD+4*i:x}:030000' for i in range(43*25)]
if __name__=='__main__':
    assert not os.path.exists(NAME) or 'again' in os.environ
    run('TA1_',A+'saves/fam_Rick_wed.sav',MAIL+at(2,280,84,1),NONE+rich+bag([])+ped+rings(0x4d)+[day(1,3,24),H(12)]+snow+steps(9999985),['a','60','b','300','a','500','shot']+SAVE_+['shot'],a)
    run('TA2_',BOY,at(29,350,80,3),['left:8','20']+NONE+rich+bag([])+rings(8)+snow+[day(1,3,14),H(19)],['shot']+SAVE2,b)
    x,y=open(a,'rb').read(),open(b,'rb').read(); open(NAME,'wb').write(y[:0x28]+x[0x28:0x4000]+y[0x4000:]); os.remove(a); os.remove(b)
    for k,keys in (('1','left:3 40 a 120'),('2','a 120 right:3 40')):
        shutil.copy(NAME,A+'c.sav')
        more='a 60 shot a 100 shot a 100 shot a 100 shot down:30 40 right:200 210 left:170 180 shot '+'a 120 shot '*7+'left:78 90 up:40 200 shot '+'a 130 shot '*12 if k=='1' else 'right:60 70 shot a 60 shot a 200 shot '+'a 120 shot '*9
        play(R+'build/fomt-plus.gba',f'TB{k}_',f'600 start 120 start 120 {keys} a 480 shot {more} mem=2000000:{A}z1'.split(),A+'c.sav')
        d=open(A+'z1','rb').read(); print('EGG',k,'date',d[G+16:G+19].hex(),own(d))
    os.remove(A+'c.sav'); film(('TB1_',),8)
