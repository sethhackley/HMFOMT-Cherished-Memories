# tools at the pond, with the pond's script and with the original water: watering cans and rods fill and fish alike
from fp3 import *
import family
_r=family.rom; PLAIN=[0]
def rom(name,patch):
    p=_r(name,patch)
    if PLAIN[0]:
        d=bytearray(open(p,'rb').read()); import basement,romance
        code=struct.pack('<I',(romance.SCRIPT[0] if 0 else NUM)<<17|2); assert d.count(code)==2,d.count(code)
        open(p,'wb').write(d.replace(code,struct.pack('<I',2)))
    return p
family.rom=rom; run.__globals__['rom']=rom
_d=open(R+'build/fomt-plus.gba','rb').read()
import romance
NUM=next(n for n in range(1327,1500) if _d[struct.unpack_from('<I',_d,0xBF0000+4*n)[0]-0x8000000:][:6000].split(b'RIFF')[1].find(b'Which fish?')>=0)
print('EGG script',NUM)
tags=[]; res={}
for tool in (0x20,0x23,0x28,0x2B):
    for v in (0,1):
        PLAIN[0]=v; tag=f'PW{tool:x}{v}_'
        d=run(tag,SAV,W,PRE([])+[f'poke={F+0x5C:x}:{tool:02x}01',f'mem=2000000:{A}z0']+fish(2,2,2),'b 30 shot 60 shot 200 shot b 60 shot 200 shot'.split()); tags.append(tag)
        a=open(A+'z0','rb').read(); g=lambda m:m[G+0x1A00:G+0x1F00]
        res[tool,v]=[(hex(i+0x1A00),x,y) for i,(x,y) in enumerate(zip(g(a),g(d))) if x!=y]
        print('EGG',hex(tool),'plain' if v else 'script',res[tool,v],pond(d)[0])
os.remove(A+'z0'); film(tags,5)
