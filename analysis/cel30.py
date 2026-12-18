from cellar import *
from cel14 import S
from cel16 import at
import glob
from PIL import Image
run('DE0_',SRC,at(29,40,100,0),EMPTY+[H(10)],'shot left:20 10 down:24 10 shot'.split())
run('DE1_',SRC,at(29,40,100,0),EMPTY+[H(10)],'left:16 10 down:50 90 shot up:40 90 shot'.split())
run('DE2_',SRC,warp(3,340,232),EMPTY+S((0,0,0),(1,0,0),(2,3,0),(3,5,0))+[H(10)],['shot'])
fs=sorted(glob.glob(A+'shots/DE*.png')); o=Image.new('RGB',(1440,320*((len(fs)+1)//2)))
for i,f in enumerate(fs): im=Image.open(f); o.paste(im.resize((720,480),0).crop((0,0,720,480)) if 0 else im.resize((720,480),0),(i%2*720,i//2*480)) if i//2*480+480<=o.height else None
o=Image.new('RGB',(1440,480*((len(fs)+1)//2)))
for i,f in enumerate(fs): o.paste(Image.open(f).resize((720,480),0),(i%2*720,i//2*480))
o.save(A+'shots/kai.png')
