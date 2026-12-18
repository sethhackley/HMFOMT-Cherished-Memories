"""Close-ups of the title screen at the frames given: title_close.py FRAME..."""
import sys; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/analysis')
from newgame import *
import glob,os
A=R+'analysis/'; F=list(map(int,sys.argv[1:]))
for q in glob.glob(A+'shots/TC*'): os.remove(q)
st=[]; at=0
for f in F: st+=[str(f-at),'shot']; at=f
play(R+'build/fomt-plus.gba','TC_',st)
from PIL import Image
I=[Image.open(q).convert('RGB') for q in sorted(glob.glob(A+'shots/TC*'))]
o=Image.new('RGB',(720*3,480*((len(I)+2)//3)))
for i,m in enumerate(I): o.paste(m.resize((720,480),0),(i%3*720,i//3*480))
o.save(A+'shots/kai.png')
