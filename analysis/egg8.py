from stew_test_saves import *
from egg1 import sheet3
import glob
x,y=T+'t1.sav',T+'t2.sav'
d=run('EI1_',BOY,warp(3,368,232),['left:8','20']+EMPTY+stands((6,5,0),(4,5,0),(5,5,0),(3,5,0))+bag([])+D,'left:34 10 up:10 10 shot a 100 shot a 120 a 120 shot'.split()+['b','60','shot']+SAVE_,x)
print('EGG picked held',d[F+0x54:F+0x58].hex(),'bag',d[F+0x60:F+0x70].hex(),stand_:=[d[FLD+4*(694+4*n)+3] for n in range(4)])
run('EI0_',BOY,at(29,264,130,1),['left:8','20']+EMPTY+stands((1,4,0),(1,4,1),(1,4,2),(1,4,3))+bag(['542d9d00'])+D,SAVE_,x)
d=run('EI2_',x,SLEEP,['left:8','20'],'a 150 900 shot a 100 shot'.split()+SAVE_,y); print('EGG stands',[d[FLD+4*(694+4*n)+3] for n in range(4)]); print('EGG morning',d[G+16:G+19].hex(),'bag',d[F+0x60:F+0x70].hex())
d=run('EI3_',y,'Proc034(2, 1)\nProc016(6, 196, 232)\nSetEntityPosition(0, 196, 232, 2)\nProc03F(420, 1)\nProc038(1217)\n',['left:8','20',H(11)],'300 shot l 60 shot right:20 20 shot a 100 shot a 100 shot a 100 shot a 100 shot a 100 shot a 100 shot 300 shot 600 shot 1200 shot 3600 shot 900 shot'.split())
for p in (x,y): os.remove(p)
fs=[f for t in ('EI0_','EI2_','EI3_') for f in sorted(glob.glob(A+f'shots/{t}*.png'))]; o=Image.new('RGB',(240*7,160*((len(fs)+6)//7)))
for i,f in enumerate(fs): o.paste(Image.open(f),(i%7*240,i//7*160))
o.save(A+'shots/kai.png')
