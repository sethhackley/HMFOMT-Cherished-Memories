"""build/fixes-test: Data 1, Fall 14 of Year 1, 9:00, the winery job heard of (talk to Carter in the Church); Data 2, the TV at 4:44 PM."""
from tv444b import *
B=A+'saves/kai_base.sav'; q=ram(L,R+'build/fomt-plus.gba','q',B); BOY=f'poke={G+0x21B3:x}:{q[G+0x21B3]&0x3f:02x}'
def make(src,body,pre,post,slot):
    rom('fx',{i:body for i in t}); f=A+f'saves/fx{slot}.sav'; tag=f'X{slot}_'
    for x in glob.glob(A+f'shots/{tag}*'): os.remove(x)
    play(R+'build/tmp-fx.gba',tag,L+pre+['down:4','10','a','300',*post,'60','shot']+'start 150 a 150 a 120'.split()+(['right','40'] if slot==2 else [])+'a 200 shot a 200 b 60 b 100 shot'.split()+['dumpsav='+f],src); return open(f,'rb').read()
a=make(B,'Proc03F(131, 2)\nProc03F(243, 2)\nProc083(22)\n',[BOY,day(1,2,14),H(9)],[],1)
b=make(B,'Proc037(1)\n',[BOY],[f'poke={G+0x12:x}:{4|(30&7)<<5:02x}',f'poke={G+0x13:x}:{0x78|30>>3:02x}'],2)
o=R+'build/fixes-test.sav'; open(o,'wb').write(b[:0x28]+a[0x28:0x4000]+b[0x4000:]); shutil.copy(R+'build/fomt-plus.gba',R+'build/fixes-test.gba')
