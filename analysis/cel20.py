from cel18 import *
from cel11 import crops,st
import glob
from PIL import Image
home=at(29,40,110,0)
T=A+'saves/cellar_tmp.sav'
run('CU0_',SRC,home,NONE+[day(1,1,12),H(9)],'shot'.split())                       # not built: no stairs
run('CU1_',SRC,SLEEP,NONE+[day(1,1,11),H(20),f'poke={GO:x}:1f01'],'600 b 100 left:70 10 down:70 10 left:40 10 left:60 10 shot'.split())
# a save made in the house, rooms full; reload; compare
a=run('CU2_',SRC,warp(0)+warp(1)+home,EMPTY+crops+st+[H(9)],['shot']+SAVE_,T)
b=run('CU3_',T,warp(2),[],['shot'])
same=lambda i: a[FLD+4*i+3]==b[FLD+4*i+3]
print('saved and reloaded: date differing bytes',[i for i in range(1075) if not same(i) and i<693 and i//231!=2][:5],[i for i in range(694,1004) if not same(i)],'active',a[FLD+4*693+3],b[FLD+4*693+3])
fs=sorted(glob.glob(A+'shots/CU*.png')); o=Image.new('RGB',(960,160*((len(fs)+3)//4)))
for i,f in enumerate(fs): o.paste(Image.open(f),(i%4*240,i//4*160))
o.save(A+'shots/kai.png')
