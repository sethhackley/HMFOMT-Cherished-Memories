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
for y,m in enumerate((31,48,59)):
    run(f'W{y}_',G2,f'Proc038({romance.SCRIPT[m]})\n',[H(9),'down:4','10'],({31:'200 a 200 a 200 ',48:'200 a 200 a 200 ',59:'200 a 200 '}[m]+'shot right 30 shot a 200 shot a 200 shot a 200 shot').split()); row(f'W{y}_',y)
o.save(A+'shots/kai.png')
