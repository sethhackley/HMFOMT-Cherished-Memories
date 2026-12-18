"""Corrected lines in the game: the Doctor's invitation (Winter 23), Rick's pet name 'Honey', Mary's and Gray's lines."""
from tv444b import *
import sys; sys.path.insert(0,R+'mod'); import romance
from PIL import Image
G2=A+'saves/kai_base.sav'; o=Image.new('RGB',(1440,640)); BM=A+'saves/boy_Mary_wed.sav'; D=P+REC['Doctor']
def row(tag,y):
    for x,f in enumerate(sorted(glob.glob(A+f'shots/{tag}*'))[:6]): o.paste(Image.open(f).convert('RGB'),(x*240,y*160))
def clean(tag):
    for x in glob.glob(A+f'shots/{tag}*'): os.remove(x)
clean('W'); 
for y,(src,s,pre,steps) in enumerate((
  (G2,f'Proc038({romance.SCRIPT[1067]})\n',[day(1,3,23),H(9),f'poke={D+20:x}:ffff','down:4','10'],'a 200 shot a 200 shot a 200 shot a 200 shot a 200 shot a 200 shot'),
  (G2,f'Proc038({romance.SCRIPT[31]})\n',[H(9),'down:4','10'],'200 shot a 200 shot a 200 down 20 down 20 shot a 200 shot a 200 shot a 200 shot'),
  (BM,'TalkOpen()\nProc030(104)\nProc032(12)\nProc03F(199, 2)\nProc038(1014)\n',[H(9),f'poke={P+0x154+9:x}:00','left:4','10'],'200 shot a 200 shot a 200 shot'),
  (sav('Gray','wed'),f'Proc038({romance.SCRIPT[31]})\n',[H(9),'left:4','10'],'200 shot a 200 shot')) ):
    run(f'W{y}_',src,s,pre,steps.split()); row(f'W{y}_',y)
o.save(A+'shots/kai.png')
