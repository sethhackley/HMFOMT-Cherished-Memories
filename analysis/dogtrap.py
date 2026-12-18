"""Where the dog can get to from a spot, for each house level: the dog's place after some minutes outside."""
from tv444b import *
from PIL import Image
import struct,random
def loc(b): v=int.from_bytes(b[:6],'little'); return v&1023,v>>10&65535,v>>26&65535
def put(x,y,face=0):
    b=bytearray(q[G+0x1C70:G+0x1C78]); v=int.from_bytes(b,'little')&~((1<<42)-1)|2|x<<10|y<<26; return f'poke={G+0x1C70:x}:'+v.to_bytes(8,'little').hex()
src=R+'build/fixes-test.sav'; LD='600 start 120 start 120 a 120 a 480'.split(); out='right:22 10 down:60 10 left:18 10 down:60 250'.split()
q=ram(LD,R+'build/fomt-plus.gba','q',shutil.copy(src,R+'build/tmp-q.sav')); H0=G+0x1F4
if __name__=='__main__':
    print('>> house',q[H0:H0+16].hex(),'dog',loc(q[G+0x1C70:]))
    old=q[G+0x1C70:G+0x1C76]
    d=ram(LD+out+['down:200','shot'],R+'build/fomt-plus.gba','DT',src); 
    want=struct.pack('<HH',94,75); import re
    print('>> places with (94,75):',[hex(m.start()) for m in re.finditer(re.escape(want),d)][:8],'record bytes',[hex(m.start()) for m in re.finditer(re.escape(bytes(old)),d)][:8],'farmer',[loc(d[G+0x1BD8+i:]) for i in (0,8,0x10,0x18)], d[G+0x1BD8:G+0x1C70].hex())
    for n in (600,1800,3600): 
        d=ram(LD+out+['down:200',str(n),'shot'],R+'build/fomt-plus.gba','DT',src); print('>>',n,loc(d[G+0x1C70:]))
