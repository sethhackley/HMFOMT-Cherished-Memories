# the finished buildings in the mod and in the original game, pixel by pixel
from st10 import *
import her, family
from PIL import Image
_rom=family.rom
src={'M':R+'build/fomt-plus.gba','V':R+'fomt/baserom.gba'}
def bits(level): return [f'poke={G+0x1F4:x}:{level}', f'poke={G+0x410:x}:%s', f'poke={G+0x5F0:x}:%s']
import struct, romance
def rom(name,patch):
    d=bytearray(open(src[name[1]],'rb').read()); T=0xF89D4 if name[1]=='V' else 0xBF0000; at=0xD00000
    if len(d)<0x1000000: d+=b'\xff'*(0x1000000-len(d))
    for sid,x in patch.items():
        b=romance.compile_text(her.HEAD%sid+x+'}\n'); d[at:at+len(b)]=b; struct.pack_into('<I',d,T+4*sid,0x08000000+at); at=(at+len(b)+3)&~3
    p=R+f'build/tmp-{name}.gba'; open(p,'wb').write(d); return p
family.rom=rom; run.__globals__['rom']=rom
SAV=A+'saves/kai_base.sav'
g=run('GM0_',SAV,at(2,300,200,0),[],['shot']); h=g[G+0x1F4:G+0x1FA]; c,b=g[G+0x410],g[G+0x5F0]
print('EGG house',h.hex(),'coop',c,'barn',b)
up=[f'poke={G+0x1F4:x}:{h[0]&0xFC|2:02x}{h[1]|SHOWER:02x}' if 0 else f'poke={G+0x1F4:x}:{h[0]&0xFC|2:02x}',f'poke={G+0x410:x}:{c|1:02x}',f'poke={G+0x5F0:x}:{b|1:02x}']
BATH=f'poke={G+0x1F5:x}:{h[1]|1:02x}'
spots=[('0',30,120,60),('1',30,240,60),('2',29,120,90),('3',29,40,100),('4',2,240,540),('5',2,130,420),('6',2,460,130)]
for m in 'MV':
    for k,l,x,y in spots: run(f'G{m}{k}_',SAV,at(l,x,y,0),up+[BATH,day(1,1,5),H(10)],['shot'])
film([f'G{m}{k}_' for m in 'MV' for k,*_ in spots],7)
from glob import glob
import subprocess
a=Image.open(R+'analysis/shots/kai.png').convert('RGB'); n=240
for k in range(7):
    u,v=[a.crop((240*k,160*r,240*k+240,160*r+160)) for r in (0,1)]
    print('EGG',spots[k],'different pixels',sum(x!=y for x,y in zip(u.getdata(),v.getdata())))
