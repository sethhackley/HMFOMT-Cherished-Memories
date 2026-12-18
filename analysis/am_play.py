"""fixes-test Data 2 as Seth plays it: out of the door at 4:30 AM, in again when the clock shows 4:40, TV; then bed, and the dog."""
from dogtrap import *
N=R+'build/fixes-test.gba'
for x in glob.glob(A+'shots/AM*'): os.remove(x)
BACK='up:60 100 a 400 shot'.split()
ONWARD='up:36 10 right:40 10 up:110 10 left:24 10 up:30 10 shot a 60 a 180 shot a 150 a 150 a 150 a 150 shot'.split()
play(N,'AM_',LD+['shot']+out+['shot','20','shot']+BACK+ONWARD,shutil.copy(src,R+'build/tmp-q.sav'))
for n in (0,60,120): 
    d=ram(LD+out+[str(n)],N,'q',shutil.copy(src,R+'build/tmp-q.sav')); v=d[G+18]|d[G+19]<<8; print('>> clock after door +',n,v&31,v>>5&63,'dog',loc(d[G+0x1C70:]))
sheet('AM_','kai.png',5)
