"""Carter on Fall 14, Year 1 after hearing of the winery job: both answers, boy and girl. And the TV at 16:44."""
from tv444b import *
from PIL import Image
B=A+'saves/kai_base.sav'; q=ram(L,R+'build/fomt-plus.gba','q',B); BOY=f'poke={G+0x21B3:x}:{q[G+0x21B3]&0x3f:02x}'
o=Image.new('RGB',(1440,5*160)); y=0
def put(tag):
    global y
    for x,f in enumerate(sorted(glob.glob(A+f'shots/{tag}*'))[:6]): o.paste(Image.open(f).convert('RGB'),(x*240,y*160))
    y+=1
s='Proc03F(131, 2)\nProc03F(243, 2)\nProc038(1024)\n'
for k,(pre,ans) in enumerate((([BOY],[]),([BOY],['down','30']),([],[]))):
    d=run(f'R{k}_',B,s,pre+[day(1,2,14),H(9),'down:4','10'],'200 shot a 200 shot a 200 shot'.split()+ans+'shot a 200 shot a 200 shot'.split()); put(f'R{k}_')
for k,(src,pre) in enumerate(((sav('Kai','preg'),[]),(A+'saves/boy_Mary_wed.sav',[]))):
    tag=f'R{k+5}_'
    trace(tag,src,['600','start','120','start','120','a','120','a','480',f'poke={G+0x12:x}:{16|(44&7)<<5:02x}',f'poke={G+0x13:x}:{0x78|44>>3:02x}','30']+'up:60 10 a 120 shot a 120 shot a 120 a 120 shot a 150 shot down:30 left:40 30 shot'.split(),R+'build/fomt-plus.gba'); put(tag)
o.save(A+'shots/kai.png')
