from stew_test_saves import *
from mapdata import *
base=open(R+'fomt/baserom.gba','rb').read()
for n,(tag,src,d) in enumerate((('SS0_',SRC,(1,0,5)),('SS1_',BOY,(1,3,5)),('SS2_',BOY,(1,2,5)))):
    run(tag,src,at(2,800,160,0),['left:8','20'] if src==BOY else [],[]) if 0 else None
    run(tag,src,at(2,800,160,0),(['left:8','20'] if src==BOY else [])+[day(*d),H(12)],['200','shot',f'mem=6000000:{A}v',f'mem=5000000:{A}p'])
    v=open(A+'v','rb').read(); m=Map(base,1 if d[1]==3 else 0)
    best=max(range(0,0x10000,0x4000),key=lambda o:sum(v[o+32*t:o+32*t+32]==m.img[32*t:32*t+32] for t in range(0x2fe)))
    print('EGG',d,hex(best),'tiles that differ',[t for t in range(0x2fe) if v[best+32*t:best+32*t+32]!=m.img[32*t:32*t+32]])
    p=struct.unpack('<256H',open(A+'p','rb').read()[:512]); print('EGG pal10',[tuple(c>>k&31 for k in (0,5,10)) for c in p[160:168]])
