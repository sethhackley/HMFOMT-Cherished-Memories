"""Each husband (and Mary) late in the evening, the clock run outside; columns: people, rows: 20:30, 21:30, 22:30, 23:50."""
from where_kai import *
from PIL import Image
OUT='down:60 10 left:26 10 down:40 200 left:10 down:60 250'.split(); BACK='up:60 100 a 400 up:90 10 right:40 10 up:20 60'.split()
o=Image.new('RGB',(1440,640))
for x,(n,s) in enumerate([(n,sav(n,'preg')) for n in ('Kai','Rick','Cliff','Gray','Doctor')]+[('Mary',A+'saves/boy_Mary_preg.sav')]):
    for y,(h,m) in enumerate(((20,20),(21,20),(22,20),(23,40))):
        tag=f'G{x}{y}_'
        trace(tag,s,L+[H(19),f'poke={G+0x13:x}:1e']+OUT+['600',H(h),f'poke={G+0x13:x}:{m:02x}','500','b','60']+BACK+['W','shot'])
        o.paste(Image.open(sorted(glob.glob(A+f'shots/{tag}*'))[-1]).convert('RGB'),(x*240,y*160))
o.save(A+'shots/kai.png')
