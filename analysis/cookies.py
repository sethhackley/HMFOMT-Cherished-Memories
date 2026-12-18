from where_kai import *
from PIL import Image
OUT='down:60 10 left:26 10 down:40 200 left:10 down:60 250'.split(); BACK='up:60 100 a 400 up:90 10 right:40 10 up:20 60'.split()
tag='Q0_'
trace(tag,sav('Kai','walk'),L+[day(2,0,14),H(19),f'poke={G+0x13:x}:1e']+OUT+['500','b','60']+BACK+'up:60 10 right:80 20 W a 100 a 200'.split()+'b 300'.split()*14+'start 100 right 60 a 200 shot down 60 shot down 60 shot down 60 shot right 60 shot right 60 shot'.split())
sheet(tag,'kai.png',3)
