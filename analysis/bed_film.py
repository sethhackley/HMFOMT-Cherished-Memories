"""Going to bed at 19:30 while the spouse is up: film it, and the morning after."""
from where_kai import *
from PIL import Image
OUT='down:60 10 left:26 10 down:40 200 left:10 down:60 250'.split(); BACK='up:60 100 a 400 up:90 10 right:40 10 up:20 60'.split()
BASE=A+'saves/kai_base.sav'; q=ram(L,R+'build/fomt-plus.gba','q',BASE); BOY=f'poke={G+0x21B3:x}:{q[G+0x21B3]&0x3f:02x}'
HM=lambda h,m:[H(h),f'poke={G+0x13:x}:{m:02x}']; WV=[('Popuri',85),('Ann',95),('Elli',111),('Karen',76),('Mary',103)]
o=Image.new('RGB',(1440,8*160))
def film(y,s,pre,h,rom_=None,bed='up:60 10 right:80 20 a 100 shot a 20'):
    tag=f'H{y}_'
    trace(tag,s,L+pre+HM(h,30)+OUT+['500','b','60']+BACK+bed.split()+'12 shot'.split()*26+'b 900 shot W'.split(),*([rom_] if rom_ else []))
    f=[Image.open(g).convert('RGB') for g in sorted(glob.glob(A+f'shots/{tag}*'))]
    for x,i in enumerate((0,3,6,9,12,-1)): o.paste(f[i],(x*240,y*160))
for y,n in enumerate(('Kai','Rick','Cliff','Gray','Doctor')): film(y,sav(n,'preg'),[],19 if n!='Cliff' else 20)
film(5,A+'saves/boy_Mary_preg.sav',[],18); film(6,sav('Kai','birth'),[],19); film(7,sav('Rick','birth'),[],20)
o.save(A+'shots/kai.png')
