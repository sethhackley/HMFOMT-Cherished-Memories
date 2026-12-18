from stew_test_saves import *
import glob
x,y=T+'t1.sav',T+'t2.sav'; BAG=bag(['542d9d00'])
run('EJ2_',BOY,at(29,264,130,1),['left:8','20']+EMPTY+stands((1,4,0),(1,4,1),(1,4,2),(1,4,3))+BAG+D,['shot']+SAVE_,y)
out='down:6 20 down=l a 60 down=l a 60 shot'.split()
d=run('EJ3_',y,'Proc034(2, 1)\nProc016(6, 198, 260)\nSetEntityPosition(0, 198, 260, 0)\nProc03F(420, 1)\nProc038(1217)\n',['right:8','20',H(11)],['300','shot']+out+'left:8 10 up:20 20 right:20 20 shot a 100 shot a 100 shot a 100 shot a 100 shot a 100 shot a 60 shot 60 shot 60 shot 60 shot 300 shot 600 shot 1200 shot 3600 shot 900 shot'.split())
os.remove(y)
fs=[f for t in ('EJ2_','EJ3_') for f in sorted(glob.glob(A+f'shots/{t}*.png'))]; o=Image.new('RGB',(240*7,160*((len(fs)+6)//7)))
for i,f in enumerate(fs): o.paste(Image.open(f),(i%7*240,i//7*160))
o.save(A+'shots/kai.png')
