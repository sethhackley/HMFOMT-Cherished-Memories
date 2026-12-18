import sys; sys.argv=['x','Cliff']
from flow import *
import glob
from PIL import Image
s=open(R+'analysis/flow2.py').read(); s=s.replace("+['mem=2000000:'","+'a 300 shot 600 shot 600 shot 600 shot a 300 shot start 300 shot start 300 shot a 300 shot a 300 shot up:40 shot'.split()+['mem=2000000:'")
exec(compile(s.replace("from flow import *",""),'f2','exec'))
o=Image.new('RGB',(1800,620)); g=sorted(glob.glob(R+'analysis/shots/K0_*'))
for j,f in enumerate(g[:20]): o.paste(Image.open(f).convert('RGB').crop((0,104,60,124)).resize((180,60)),(j%4*200,j//4*70))
i=Image.open(R+'analysis/shots/flow2Cliff.png'); o.paste(i.crop((0,640,2400,960)).resize((1800,240)),(0,360)); o.save(R+'analysis/shots/kai.png')
