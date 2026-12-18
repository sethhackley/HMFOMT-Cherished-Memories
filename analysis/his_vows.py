"""The five grooms' lines at the altar."""
from where_kai import *
from PIL import Image
o=Image.new('RGB',(1440,800))
for y,n in enumerate(('Rick','Kai','Cliff','Gray','Doctor')):
    tag=f'M{y}_'; run(tag,A+'saves/kai_base.sav',f'Proc034(1, 1)\nProc038({romance.SCRIPT[W[n]]})\n',[day(1,1,12),H(9)],('300 shot '+'a 160 shot '*9).split())
    s=[]
    for f in sorted(glob.glob(A+f'shots/{tag}*')):
        i=Image.open(f).convert('RGB')
        if not s or i.tobytes()!=s[-1].tobytes(): s.append(i)
    for x,i in enumerate(s[:6]): o.paste(i,(x*240,y*160))
o.save(A+'shots/kai.png')
