from tv444b import *
from PIL import Image
import struct
def loc(b): v=int.from_bytes(b[:6],'little'); return v&1023,v>>10&65535,v>>26&65535
o=Image.new('RGB',(1440,480))
src=R+'build/fixes-test.sav'; LD='600 start 120 start 120 a 120 a 480'.split()
out='right:22 10 down:60 10 left:18 10 down:60 250'.split()
trace('DS_',src,LD+out+'shot left:60 shot left:60 shot left:60 shot left:60 shot up:60 shot 300 shot 600 shot 600 shot up:60 shot right:60 shot'.split(),R+'build/fomt-plus.gba')
for x,f in enumerate(sorted(glob.glob(A+'shots/DS_*'))[:18]): o.paste(Image.open(f).convert('RGB'),(x%6*240,x//6*160))
o.save(A+'shots/kai.png')
q=ram(LD,R+'build/fomt-plus.gba','q',shutil.copy(src,R+'build/tmp-q.sav'))
