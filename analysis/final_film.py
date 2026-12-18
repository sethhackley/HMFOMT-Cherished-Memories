"""As bed_film.py, on Winter 14 and 25 (a scene follows)."""
from where_kai import *
from PIL import Image
OUT='down:60 10 left:26 10 down:40 200 left:10 down:60 250'.split(); BACK='up:60 100 a 400 up:90 10 right:40 10 up:20 60'.split()
BASE=A+'saves/kai_base.sav'; q=ram(L,R+'build/fomt-plus.gba','q',BASE); BOY=f'poke={G+0x21B3:x}:{q[G+0x21B3]&0x3f:02x}'
HM=lambda h,m:[H(h),f'poke={G+0x13:x}:{m:02x}']; WV=[('Popuri',85),('Ann',95),('Elli',111),('Karen',76),('Mary',103)]
o=Image.new('RGB',(1440,4*160))
def film(y,s,pre,h,rom_=None,bed='up:60 10 right:80 20 a 100 shot a 20'):
    tag=f'H{y}_'
    trace(tag,s,L+pre+HM(h,30)+OUT+['500','b','60']+BACK+bed.split()+'12 shot'.split()*16+'b 300 shot '.split()*14+['W'],*([rom_] if rom_ else []))
    f=[Image.open(g).convert('RGB') for g in sorted(glob.glob(A+f'shots/{tag}*'))]
    for x,i in enumerate((12,17,19,21,23,-1)): o.paste(f[i],(x*240,y*160))
film(0,sav('Kai','walk'),[day(2,0,14)],19); film(1,sav('Kai','walk'),[day(2,3,14)],19)
tag='J0_'; trace(tag,R+'build/baby-test.sav','600 start 120 start 120 left 40 a 120 a 480 up:60 10 right:80 20 a 100 shot a 120 shot a 60 shot'.split())
for x,g in enumerate(sorted(glob.glob(A+f'shots/{tag}*'))): o.paste(Image.open(g).convert('RGB'),(x*240,320))
for k,s in enumerate((659,660,662,663)):
    tag=f'E8{k}_'; run(tag,A+'saves/boy_Mary_preg.sav',f'Proc034(1, 1)\nProc038({s})\n',[],('a 65 shot '*36).split())
    for f in sorted(glob.glob(A+f'shots/{tag}*')):
        i=Image.open(f).convert('RGB'); i.save(f)
    print('>>',tag,len(glob.glob(A+f'shots/{tag}*')))
o.save(A+'shots/kai.png')
