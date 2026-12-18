"""Side scenes of her family life, one row each."""
import sys; sys.argv=['x','Rick']
from family import *
import her
from PIL import Image
real=open; rows=[]
def row(tag,src,s,pre,steps,old=False):
    for x in glob.glob(A+f'shots/{tag}*'): os.remove(x)
    her.open=lambda p,*a,**k: real(R+'build/kai-house-test.gba' if old and str(p).endswith('build/fomt-plus.gba') else p,*a,**k)
    rom(tag,{i:s for i in t}); r=R+f'build/tmp-{tag}.gba'; play(r,tag,L+pre+['a']+steps,src); os.remove(r); out=[];last=None
    for f in sorted(glob.glob(A+f'shots/{tag}*')):
        i=Image.open(f).convert('RGB'); c=i.getcolors(1<<16)
        if len(c)==1 or i.tobytes()==last: continue
        last=i.tobytes(); out.append(i)
    rows.append(out[-8:] if tag in () else out[:8]); print(tag,len(out))
age=lambda a:f'poke={P+0x29:x}:{a:02x}'
w=lambda k:('300 '+'a 150 shot '*k).split()

once=lambda x:f'if Func03E(524) == 0\n{{\nProc03F(524, 1)\n{x}}}\n'
def film(steps): return steps
santa='Proc034(1, 1)\nProc038(1307)\n'



door='b 100 b 100 down:60 10 left:26 10 down:40 200 left:10 down:60 250 up:60 100 a 400 shot up:62 10 right:40 10 up:30 10 left:20 10 a 100 shot a 100 shot a 100 shot a 100 shot a 100 shot a 100 shot'.split()
row('Y0_',sav('Kai','crawl'),'Proc037(1)\n',[day(3,0,19),H(19)],door)
row('Y5_',sav('Kai','birth'),SLEEP,[day(2,2,17),H(20),age(59)],['300']+'a 150'.split()*8+'a 140 down:4 20 shot'.split()*14)
shop='Proc016(10, 120, 120)\nSetEntityPosition(0, 120, 130, 1)\nSetEntityPosition(1, 120, 110, 0)\nProc083(1)\nProc035(1, 1)\nProc038(994)\nProc038(994)\n'
o=Image.new('RGB',(1920,165*len(rows)),(255,0,0))
for y,r in enumerate(rows):
    for x,i in enumerate(r): o.paste(i,(x*240,y*165))
o.save(A+'shots/kai.png')
