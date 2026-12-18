from cel18 import *
from cel11 import crops,st
import glob
from PIL import Image
T=A+'saves/cellar_tmp.sav'
a=run('CV2_',SRC,warp(1),EMPTY+crops+st+[H(9)],['shot']+SAVE_,T)
# load as a player does: the plain game
import shutil; r=R+'build/tmp-CV3_.gba'; shutil.copy(R+'build/fomt-plus.gba',r)
for x in glob.glob(A+'shots/CV3_*'): os.remove(x)
f=A+'CV3.bin'; play(r,'CV3_',L+['a','300','shot',f'mem=2000000:{f}1','left:30','10','shot','down:30','10','shot',f'mem=2000000:{f}'],T)
b=open(f+'1','rb').read(); os.remove(f); os.remove(f+'1'); os.remove(r)
print('saved below: active',a[FLD+4*693+3],b[FLD+4*693+3],'differences',sum(a[FLD+i]!=b[FLD+i] for i in range(4300)))
fs=sorted(glob.glob(A+'shots/CV3*.png')); o=Image.new('RGB',(960,160*((len(fs)+3)//4)))
for i,f in enumerate(fs): o.paste(Image.open(f),(i%4*240,i//4*160))
o.save(A+'shots/kai.png')
