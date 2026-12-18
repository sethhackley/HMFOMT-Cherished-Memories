"""Data 1 of baby-test and boy-baby-test: the clinic day at 17:00 (shot), then the next day at noon in the house (shot) and where the spouse is."""
from where_kai import *
from PIL import Image
OUT='down:60 10 left:26 10 down:40 200 left:10 down:60 250'.split(); BACK='up:60 100 a 400 up:90 10 right:40 10 up:20 60'.split(); BED='up:60 10 right:80 20 a 100 a 100 a 400'.split()
o=Image.new('RGB',(720,320))
for y,f in enumerate(('baby','boy-baby')):
    tag=f'N{y}_'
    trace(tag,R+f'build/{f}-test.sav','600 start 120 start 120 left 40 a 120 a 480'.split()+BED+'b 150'.split()*30+['W','shot']+BED+'b 150'.split()*6+['W','shot']+OUT+['1000','b']*12+['W']+BACK+['W','shot'],R+f'build/{f}-test.gba')
    for x,g in enumerate(sorted(glob.glob(A+f'shots/{tag}*'))): o.paste(Image.open(g).convert('RGB'),(x*240,y*160))
o.save(A+'shots/kai.png')
