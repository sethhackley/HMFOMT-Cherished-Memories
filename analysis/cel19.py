from cel18 import *
import glob
from PIL import Image
job='bf00'
for n in range(0):
    tag=f'CT{n}_'
    d=run(tag,SRC,SLEEP,NONE+[day(1,1,8+n),H(20),f'poke={GO:x}:{job}'],'600 b 100 b 100 1200 shot 2400 shot'.split()); print(n,info(d)); job=d[GO:GO+2].hex()
    if d[FLD+4*1000+3]: break
# him at work: the second day, indoors
home=at(29,200,130,0)
d=run('CT8_',SRC,home,NONE+[day(1,1,9),H(9),f'poke={GO:x}:3f01'],'left:90 10 shot 400 shot 600 shot 900 shot'.split()); print('work',info(d))
fs=sorted(glob.glob(A+'shots/CT*.png')); o=Image.new('RGB',(960,160*((len(fs)+3)//4)))
for i,f in enumerate(fs): o.paste(Image.open(f),(i%4*240,i//4*160))
o.save(A+'shots/kai.png')
