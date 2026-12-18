"""Plays the four test saves as they are: load, walk to the bed, sleep."""
import sys; sys.argv=['x','Rick']
from family import *
from PIL import Image
LD='600 start 120 start 120'.split(); rows=[]
for k,(f,slot) in enumerate((('baby',2),('baby',2),('child',2))):
    tag=f'U{k}_'
    for x in glob.glob(A+f'shots/{tag}*'): os.remove(x)
    tmp=R+'build/tmp-play.sav'; shutil.copy(R+f'build/{f}-test.sav',tmp)
    play(R+f'build/{f}-test.gba',tag,LD+(['left','40'] if slot==1 else [])+('shot a 120 a 480 shot '+('right:20 10 ' if slot==2 else '')+'up:34 10 right:80 20 shot a 100 shot a 100 shot a 400 shot').split()+('a 130 '*(0 if k==1 else 0)).split()+'a 130 shot'.split()*15+('a 130 shot a 130 shot a 130 shot a 130 shot a 130 shot a 130 shot a 130 shot a 130 shot start 60 a 200 shot a 200 shot a 200 shot a 200 shot a 600 shot'.split() if k==1 else [])+'a 150 shot'.split()*4,tmp); os.remove(tmp)
    r0=[Image.open(x).convert('RGB') for x in sorted(glob.glob(A+f'shots/{tag}*'))]; rows.append(r0[-40:] if k==1 else r0[:20])
o=Image.new('RGB',(1680,4*2*110+20),(255,0,0))
for y,r in enumerate(rows):
    for x,i in enumerate(r): o.paste(i.resize((165,110)),(x%10*168,(y*2+x//10)*110+y*5))
o.save(A+'shots/kai.png')
