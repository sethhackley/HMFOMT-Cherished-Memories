"""build/goddess-test.sav: Data 1 the eve of the wedding, Data 2 married, a toddler, the eve of the anniversary, no nickname asked."""
import sys; sys.argv=['x','wed']
from goddess_save import *
T=R+'build/tmp-'; a,b=T+'g1.sav',T+'g2.sav'
q=ram(L,R+'build/fomt-plus.gba','q',B); g=q[G+0x21B3]&0x3f; c=q[M+22]&0xf8|5
pre=[f'poke={G+0x21B3:x}:{g:02x}',day(1,1,11),H(18),love,f'poke={M+22:x}:{c:02x}',wdate(1,1,12),f'poke={G+0x1C34:x}:0000']
d=run('GT1_',B,'Proc03F(370, 2)\nProc034(1, 1)\nProc016(29, 160, 112)\nSetEntityPosition(0, 160, 112, 0)\nProc035(1, 1)\n',pre,['300',day(1,1,17),'200','shot']+SAVE_+['shot'],a); print('1',d[G+16:G+19].hex())
w=s('walk'); q=ram(L,R+'build/fomt-plus.gba','q',w); n=q[G+0x21C6]&0x7f
d=run('GT2_',w,'Proc034(1, 1)\nProc035(1, 1)\n',[day(3,1,11),H(9),f'poke={G+0x21C6:x}:{n:02x}',f'poke={P+0x18:x}:'+b'Leo\0\0\0\0\0\0\0\0\0'.hex()],['300','shot']+'b 150 start 150 a 150 a 120 right:3 60 shot a 200 shot a 200 shot b 60 b 100 shot'.split(),b); print('2',d[G+16:G+19].hex(),d[P:P+0x30].hex())
x,y=open(a,'rb').read(),open(b,'rb').read(); open(R+'build/goddess-test.sav','wb').write(y[:0x28]+x[0x28:0x4000]+y[0x4000:])
os.remove(a); os.remove(b)
# load each slot of the finished pair as a player does
for tag,k in (('GT3_',''),('GT4_','right:3 40')):
    rom(tag,{}); play(R+f'build/tmp-{tag}.gba',tag,('600 start 120 start 120 a 120 shot '+k+' a 480 shot').split(),R+'build/goddess-test.sav'); os.remove(R+f'build/tmp-{tag}.gba')
sheet('GT','kai.png',8)
