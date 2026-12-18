"""As bed_film.py, on Winter 14 and 25 (a scene follows)."""
from where_kai import *
from PIL import Image
OUT='down:60 10 left:26 10 down:40 200 left:10 down:60 250'.split(); BACK='up:60 100 a 400 up:90 10 right:40 10 up:20 60'.split()
BASE=A+'saves/kai_base.sav'; q=ram(L,R+'build/fomt-plus.gba','q',BASE); BOY=f'poke={G+0x21B3:x}:{q[G+0x21B3]&0x3f:02x}'
HM=lambda h,m:[H(h),f'poke={G+0x13:x}:{m:02x}']; WV=[('Popuri',85),('Ann',95),('Elli',111),('Karen',76),('Mary',103)]
o=Image.new('RGB',(1440,7*160))
def film(y,s,pre,h,rom_=None,bed='up:60 10 right:80 20 a 100 shot a 20'):
    tag=f'H{y}_'
    trace(tag,s,L+pre+HM(h,30)+OUT+['500','b','60']+BACK+bed.split()+'12 shot'.split()*16+'b 300 shot '.split()*14+['W'],*([rom_] if rom_ else []))
    f=[Image.open(g).convert('RGB') for g in sorted(glob.glob(A+f'shots/{tag}*'))]
    for x,i in enumerate((12,17,19,21,23,-1)): o.paste(f[i],(x*240,y*160))
for y,n in enumerate(('Rick','Kai','Cliff','Gray','Doctor')): film(y,sav(n,'walk'),[day(2,0,14)],19)
film(5,sav('Kai','walk'),[day(2,3,14)],19); film(6,A+'saves/boy_Mary_preg.sav',[day(2,3,14)],18)
o.save(A+'shots/kai.png')
