"""The boy's five wives: at 5 PM after the Clinic, old build and new; then the next day at noon (usual routine), and who she is."""
from where_kai import *
from PIL import Image
OUT='down:60 10 left:26 10 down:40 200 left:10 down:60 250'.split()
BACK='up:60 100 a 400 up:90 10 right:40 10 up:20 60'.split()
WV=[('Popuri',85,195,654,3),('Ann',95,196,655,25),('Elli',111,197,656,21),('Karen',76,198,657,19),('Mary',103,199,658,12)]
o=Image.new('RGB',(1200,480)); OLD='/home/Seth/.claude/jobs/5486d2fe/tmp/old.gba'
import her,shutil as sh
BASE=A+'saves/kai_base.sav'; q=ram(L,R+'build/fomt-plus.gba','q',BASE); BOY=f'poke={G+0x21B3:x}:{q[G+0x21B3]&0x3f:02x}'
new=R+'build/fomt-plus.gba'; keep=open(new,'rb').read()
def one(x,w,rom_bytes,tag,extra):
    n,fl,pf,sc,who=w
    open(new,'wb').write(rom_bytes)
    try: rom('cb',{i:f'if Func03E({pf}) != 2\n{{\nProc03F({fl}, 2)\nProc034(1, 1)\nProc038({sc})\n}}\nelse\n{{\n{SLEEP}}}\n' for i in t})
    finally: open(new,'wb').write(keep)
    Z=R+'build/tmp-cb.gba'
    trace(tag,BASE,L+[BOY,day(1,2,15),H(20),'down:4','10','a','400']+'b 150'.split()*26+['W','shot']+extra,Z); os.remove(Z)
    return [Image.open(f).convert('RGB') for f in sorted(glob.glob(A+f'shots/{tag}*'))]
for x,w in enumerate(WV):
    o.paste(one(x,w,open(OLD,'rb').read(),f'D{x}_',[])[0],(x*240,0))
    s=one(x,w,keep,f'E{x}_',['b','200','left:4','10','a','900','b','150','b','150','b','150']+OUT+['1000','b']*9+BACK+['W','shot']); o.paste(s[0],(x*240,160)); o.paste(s[-1],(x*240,320))
o.save(A+'shots/kai.png')
