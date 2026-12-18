"""The baby's place through the day, girl's game; and Elli at the birth."""
import sys; sys.argv=['x','Rick']
from family import *
from PIL import Image
rows=[]
for k,(n,pre) in enumerate((('Kai',[]),('Gray',[]))):
    r=[]
    for h in (6,8,12,18,21):
        tag=f'T{k}{h:02}_'
        for x in glob.glob(A+f'shots/{tag}*'): os.remove(x)
        rom('bb',{}); play(R+'build/tmp-bb.gba',tag,L+[H(h),*pre]+'60 down:60 10 left:26 10 down:40 200 left:10 down:60 250 up:60 100 a 400 up:90 10 right:40 10 up:20 60 shot'.split(),sav(n,'birth')); r+=sorted(glob.glob(A+f'shots/{tag}*'))
    rows.append(r)
o=Image.new('RGB',(1300,2*175))
for y,r in enumerate(rows):
    for x,f in enumerate(r): o.paste(Image.open(f).convert('RGB'),(x*260,y*175))
o.save(A+'shots/kai.png')
