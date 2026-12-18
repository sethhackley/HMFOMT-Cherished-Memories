"""The dog's record in every save slot."""
import sys; files=sys.argv[1:]
from tv444b import *
import struct
def loc(b): v=int.from_bytes(b[:6],'little'); return v&1023,v>>10&65535,v>>26&65535
for f in files:
    for s in (1,2):
        try: d=ram('600 start 120 start 120'.split()+(['left','40'] if s==1 else [])+'a 120 a 480'.split(),R+'build/fomt-plus.gba','DP',shutil.copy(f,R+'build/tmp-dp.sav'))
        except Exception as e: print('>>',f,s,e); continue
        print('>>',f.split('/')[-1],s,'date',d[G+16],d[G+17]&3,(d[G+17]>>2)+1,'hour',d[G+18]&31,'dog',loc(d[G+0x1C70:]),d[G+0x1C70:G+0x1CA0].hex(' ',4),'farmer',d[G+0x1BD8:G+0x1BF0].hex(' ',4))
