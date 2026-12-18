"""build/basement-test.sav: Data 1 the girl at Gotz's, nothing built, Data 2 the boy with all of the basement.
build/basement-order-test.sav: both at Gotz's, Data 1 the girl with nothing built, Data 2 the boy with level 1. Everyone has money and lumber."""
import sys; sys.argv=['x','x']
from cel16 import *
import os
from cel14 import S as stands
import glob
from PIL import Image
F=G+0x1BD8; BOY=A+'saves/boy_Mary_wed.sav'; T=R+'build/tmp-'; a,b=T+'c1.sav',T+'c2.sav'
bag=lambda tools,items: [f'poke={F+0x60:x}:08000000'+''.join('%02x%02x0000'%i for i in items+[(0,171)]*(8-len(items))),f'poke={F+0x84:x}:08000000'+''.join('%02x%02x'%t for t in tools+[(0x51,0)]*(8-len(tools))),f'poke={F+0x5C:x}:5100']
TOOLS=[(8,1),(32,1),(0,1),(50,3),(55,3),(60,3)]
money=[f'poke={G+0x1AA8:x}:{(80000).to_bytes(4,"little").hex()}']
crops=[]
for r,ks in enumerate(((0,1,2,3,4),(5,6,7,8,9),(0xa,0xb,0xc,0xd,0xe))):
    for px,k in enumerate(ks): crops+=plot(r,px,0,1,k,5,9)+plot(r,px,1,1,k,2,3)
lot=[f'poke={G+0x1AA8:x}:{(200000).to_bytes(4,"little").hex()}']; WOOD='Proc03F(40, 999)\n'
SAVE2='b 150 start 150 a 150 a 120 right:3 60 shot a 200 shot a 200 shot b 60 b 100 shot'.split()
girl=lambda out: run('CY1_',SRC,WOOD+at(40,200,125,1),NONE+lot+bag(TOOLS,[(1,89)])+[H(12)],['shot']+SAVE_+['shot'],out)
full=EMPTY+crops+stands((0,0,0),(1,0,0),(1,2,0),(3,5,0))
def pair(name):
    x,y=open(a,'rb').read(),open(b,'rb').read(); open(R+f'build/{name}.sav','wb').write(y[:0x28]+x[0x28:0x4000]+y[0x4000:]); os.remove(b)
girl(a)
run('CY2_',BOY,WOOD+at(29,40,110,0),['left:8','20']+full+lot+bag(TOOLS,[(1,89),(1,89)])+[H(22)],['shot',H(9),'30']+SAVE2,b); pair('basement-test')
run('CY2_',BOY,WOOD+at(40,200,125,1),['left:8','20']+EMPTY+[store(710,3)]+lot+bag(TOOLS,[(1,89)])+[H(12)],['shot']+SAVE2,b); pair('basement-order-test')
os.remove(a)
ORDER='shot a 60 a 100 '+'down 10 '*6+'shot a 60 a 60 a 100 shot b 100 b 100'
tags=[]
for name in ('basement-order-test','basement-test'):
    for k,keys in (('1','left:3 40 a 120'),('2','a 120 right:3 40')):
        tag=f'CY{"or"[name=="basement-test"]}{k}_'; tags.append(tag)
        for q in glob.glob(A+f'shots/{tag}*'): os.remove(q)
        import shutil; shutil.copy(R+f'build/{name}.sav',A+'c.sav'); rom(tag,{}); r=R+f'build/tmp-{tag}.gba'
        play(r,tag,f'600 start 120 start 120 {keys} a 480 mem=2000000:{A}z1 {ORDER} mem=2000000:{A}z2'.split(),A+'c.sav'); os.remove(r)
        for z in ('z1','z2'):
            d=open(A+z,'rb').read(); os.remove(A+z); print('SLOT',name,k,'date',d[G+16:G+19].hex(),'gold',int.from_bytes(d[G+0x1AA8:G+0x1AAC],'little'),'lumber',int.from_bytes(d[G+0x24:G+0x26],'little')&0x3FF,'job',d[GO:GO+2].hex(),'built',bytes(d[FLD+4*1000+3:FLD+4*1004:4]),'missing',d[FLD+4*710+3])
os.remove(A+'c.sav')
fs=[f for t_ in tags for f in sorted(glob.glob(A+f'shots/{t_}*.png'))]; o=Image.new('RGB',(960,160*((len(fs)+3)//4)))
for i,f in enumerate(fs): o.paste(Image.open(f),(i%4*240,i//4*160))
o.save(A+'shots/kai.png')
