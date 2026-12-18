from cel11 import *
import glob
from PIL import Image
D=crops+st
BOY=A+'saves/boy_Mary_wed.sav'
for k,(src,s,p) in list(enumerate(((SRC,warp(0),[H(22)]),(SRC,warp(1),[day(1,3,8),H(19),f'poke={G+8:x}:03']),(SRC,warp(0)+warp(1)+warp(2),[H(10),f'poke={G+8:x}:01']),(BOY,warp(1),[H(10)]),(BOY,warp(3),[H(23)]))))[3:]:
    d=run(f'CX{k}_',src,s,EMPTY+D+p,['30','shot','down:50','10','shot']); print(k,'loc',d[G+16:G+19].hex(),'weather',d[G+8])
fs=sorted(glob.glob(A+'shots/CX*.png')); o=Image.new('RGB',(960,160*((len(fs)+3)//4)))
for i,f in enumerate(fs): o.paste(Image.open(f),(i%4*240,i//4*160))
o.save(A+'shots/kai.png')
