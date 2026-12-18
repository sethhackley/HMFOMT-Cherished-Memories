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
T='down=l 10 a 40'
items={'stone':'01310000','branch':'01320000','lumber':'01590000','golden':'015a0000','fine':'01280000','turnip':'00000000'}
tags=[]
for m in 'M':
    for j,(l,x,y,f) in enumerate(((2,700,130,3),(29,200,130,3),(4,300,200,0))):
        for n,(name,it) in enumerate(items.items()):
            if m=='V' and name=='fine': continue
            tag=f'D{m}{j}{n}_'; d=run(tag,SAV,at(l,x,y,f),NONE+bag([it]*2)+[day(1,1,5),H(10)],f'{T} shot a 12 shot 60 shot'.split()); tags.append(tag)
            print('EGG',m,(l,x,y),name,'held after:',d[F+0x54:F+0x58].hex())
film(tags[:1]+tags[4:5]+tags[6:7]+tags[12:13],3)
