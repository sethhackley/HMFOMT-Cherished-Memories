"""After the clinic scene (5 PM, at home): is the husband there? Then outside for a while and back."""
from where_kai import *
from PIL import Image
OUT='down:60 10 left:26 10 down:40 200 left:10 down:60 250'.split(); BACK='up:60 100 a 400 up:90 10 right:40 10 up:20 60'.split()
o=Image.new('RGB',(1200,480))
for x,n in enumerate(('Kai','Rick','Cliff','Gray','Doctor')):
    if len(sys.argv)>9: break
    Z=R+'build/tmp-r2.gba'; rom('r2',{i:SLEEP for i in t}); tag=f'C{x}_'
    trace(tag,sav(n,'wed'),L+[day(1,2,16),H(20),f'poke={P+REC[n]+20:x}:ffff','left:4','10','a','700']+'b 150'.split()*30+['W','shot']+OUT+['W','shot']+BACK+['W','shot'],Z); os.remove(Z)
    for y,f in enumerate(sorted(glob.glob(A+f'shots/{tag}*'))): o.paste(Image.open(f).convert('RGB'),(x*240,y*160))
o.save(A+'shots/kai.png')
