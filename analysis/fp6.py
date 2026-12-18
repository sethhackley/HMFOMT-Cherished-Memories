"""Last checks of the pond, then build/fishpond-test.sav: Data 1 the girl beside the pond with fish in her bag; Data 2 the boy at
home in the evening, ten of each size in the pond, so that a night or two shows them multiply."""
from fp3 import *
from st10 import *
import shutil
W=at(2,196,330,3); T='down=l 10 a 40'
T_=R+'build/tmp-'; a,b=T_+'s1.sav',T_+'s2.sav'; NAME=R+'build/fishpond-test.sav'
BOYP=['left:8','20']
if __name__=='__main__':
    d=run('QA_',SAV,W,NONE+bag(['00a00000']*2)+[day(1,3,5),H(10)]+fish(3,0,1),f'{T} shot a 12 shot 60 a 60 shot a 60 shot'.split()); print('EGG winter',pond(d)[0],held(d))
    d=run('QB_',BOY,W,BOYP+NONE+bag(['00a20000']*2)+[H(10)]+fish(0,0,0),f'{T} shot a 12 shot 60 a 60 shot a 60 shot'.split()); print('EGG boy',pond(d)[0],held(d))
    d=run('QC_',SAV,W,NONE+bag([])+[day(1,1,5),H(10)]+fish(1,1,1)+[f'poke={F+0x54:x}:0001a0ff'],'20 shot a 12 shot 60 shot'.split()); print('EGG wrapped',pond(d)[0],held(d))
    d=run('QD_',SAV,at(2,204,378,1),NONE+[day(1,3,5),H(10)]+fish(1,1,1),'a 60 shot'.split())
    assert not os.path.exists(NAME)
    run('QE_',SAV,W,NONE+bag(['00a00000']*2+['00a10000']*2+['00a20000']*2+['00000000','01310000'])+[day(1,1,5),H(8)]+fish(0,0,0),['shot']+SAVE_+['shot'],a)
    run('QF_',BOY,at(29,200,130,3),BOYP+NONE+[H(19)]+fish(10,10,10),['shot']+SAVE2,b)
    x,y=open(a,'rb').read(),open(b,'rb').read(); open(NAME,'wb').write(y[:0x28]+x[0x28:0x4000]+y[0x4000:]); os.remove(a); os.remove(b)
    for k,keys,more in (('1','left:3 40 a 120','down=l 10 a 40 shot a 90 shot a 60 shot'),('2','a 120 right:3 40','60 shot')):
        shutil.copy(NAME,A+'c.sav')
        play(R+'build/fomt-plus.gba',f'QG{k}_',f'600 start 120 start 120 {keys} a 480 mem=2000000:{A}z1 shot {more}'.split(),A+'c.sav')
        d=open(A+'z1','rb').read(); print('EGG',k,'date',d[G+16:G+19].hex(),pond(d),'gold',int.from_bytes(d[G+0x1AA8:G+0x1AAC],'little'),'bag',d[F+0x54:F+0x84].hex())
    os.remove(A+'c.sav'); film(('QA_','QB_','QC_','QD_','QE_','QF_','QG1_','QG2_'),5)
