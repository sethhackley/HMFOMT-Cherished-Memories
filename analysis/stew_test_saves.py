"""build/stew-test.sav: the evening before the Harvest Festival. Data 1 the girl at home, the Lv99 mushroom and an ordinary one in her bag;
Data 2 the boy in the mushroom cellar, with a Lv99, an ordinary poisonous, a truffle and a plain log ready."""
import sys; sys.argv=['x','x']
from cel16 import *
from cel14 import S as stands
from visitors import day
import os
from PIL import Image
F=G+0x1BD8; BOY=A+'saves/boy_Mary_wed.sav'; T=R+'build/tmp-'; a,b=T+'s1.sav',T+'s2.sav'
def bag(items): return [f'poke={F+0x60:x}:08000000'+''.join((items+['00ab0000']*8)[:8]),f'poke={F+0x84:x}:08000000'+'08012001'+'5100'*6,f'poke={F+0x5C:x}:5100']
SAVE2='b 150 start 150 a 150 a 120 right:3 60 shot a 200 shot a 200 shot b 60 b 100 shot'.split()
D=[day(1,2,8),H(20)]
if __name__=='__main__':
    run('SA1_',SRC,at(29,264,130,1),NONE+bag(['002d9d00','002d0000'])+D,['shot']+SAVE_+['shot'],a)
    run('SA2_',BOY,warp(3,368,232),['left:8','20']+EMPTY+stands((6,5,0),(4,5,0),(5,5,0),(3,5,0))+bag([])+D,['shot']+SAVE2,b)
    x,y=open(a,'rb').read(),open(b,'rb').read(); assert not os.path.exists(R+'build/stew-test.sav') or 'again' in os.environ
    open(R+'build/stew-test.sav','wb').write(y[:0x28]+x[0x28:0x4000]+y[0x4000:]); os.remove(a); os.remove(b)
    from PIL import Image; import glob,shutil
    for k,keys in (('1','left:3 40 a 120'),('2','a 120 right:3 40')):
        shutil.copy(R+'build/stew-test.sav',A+'c.sav')
        play(R+'build/fomt-plus.gba',f'SB{k}_',f'600 start 120 start 120 {keys} a 480 shot up 10 a 60 shot a 100 shot a 100 shot mem=2000000:{A}z1'.split(),A+'c.sav')
        d=open(A+'z1','rb').read(); print('EGG',k,'date',d[G+16:G+19].hex(),'bag',d[F+0x60:F+0x70].hex(),'held',d[F+0x54:F+0x58].hex(),[d[FLD+4*(694+4*n)+3] for n in range(4)])
    os.remove(A+'c.sav'); os.remove(A+'z1')
    fs=[f for t in ('SA1_','SA2_','SB1_','SB2_') for f in sorted(glob.glob(A+f'shots/{t}*.png'))]; o=Image.new('RGB',(240*6,160*((len(fs)+5)//6)))
    for i,f in enumerate(fs): o.paste(Image.open(f),(i%6*240,i//6*160))
    o.save(A+'shots/kai.png')
