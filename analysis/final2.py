from where_kai import *
from PIL import Image
g=Image.new('RGB',(240*8,160*5))
tag='J0_'; trace(tag,R+'build/baby-test.sav','600 start 120 start 120 left 40 a 120 a 480 up:60 10 right:80 20 a 100 shot a 20'.split()+'12 shot'.split()*7)
for x,f in enumerate(sorted(glob.glob(A+f'shots/{tag}*'))[:8]): g.paste(Image.open(f).convert('RGB'),(x*240,0))
for k in range(4):
    for x,f in enumerate(sorted(glob.glob(A+f'shots/E8{k}_*'))[16:20]): g.paste(Image.open(f).convert('RGB'),(x*240,(k+1)*160))
g.save(A+'shots/births.png')
