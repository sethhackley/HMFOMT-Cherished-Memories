"""The boy married to Mary: boy_save.py wed|preg|final. From kai_base.sav (nothing has happened yet), farmer set to a boy."""
import sys; stage=sys.argv[1]; sys.argv=['x','Rick']
from family import *
B=A+'saves/kai_base.sav'; s=lambda k:A+f'saves/boy_Mary_{k}.sav'; M=P+0x154
tag='B'+stage+'_'
if stage=='wed':
    q=ram(L,R+'build/fomt-plus.gba','q',B); g=q[G+0x21B3]&0x3f; c=q[M+22]&0xf8|5
    print('>> base',q[M:M+0x1c].hex(),'flags',q[G+0x2140:G+0x2170].hex())
    d=run(tag,B,'if Func03E(103) != 2\n{\nProc03F(102, 2)\nProc034(1, 1)\nProc038(64)\n}\n',[f'poke={G+0x21B3:x}:{g:02x}',day(1,1,12),H(9),f'poke={M+20:x}:ffff',f'poke={M+22:x}:{c:02x}',wdate(1,1,12),f'poke={G+0x1C34:x}:0000'],('a 160 '*6+'shot ').split()*7+[wdate(1,1,12)]+'a 200 shot a 200 shot a 200 shot a 200 shot a 300 shot a 300 shot a 300 shot a 600 shot a 200 shot'.split()+SAVE_+['shot'],s('wed'))
if stage=='preg':
    d=run(tag,s('wed'),SLEEP,[day(1,2,15),H(20),f'poke={M+20:x}:ffff','left:4','10'],['300']+'a 150 shot'.split()*22+['300']+SAVE_+['shot'],s('preg'))
if stage=='final':     # the evening before the birth, and one more save the evening before Mary's news
    from baby_save import make
    import baby_save
    love=f'poke={M+20:x}:ffff'
    a=open(make(s('wed'),[day(1,2,15),love],1,'boy'),'rb').read(); b=open(make(s('preg'),[day(2,0,15),f'poke={G+0x2144:x}:3b'],2,'boy'),'rb').read()
    open(R+'build/boy-baby-test.sav','wb').write(b[:0x28]+a[0x28:0x4000]+b[0x4000:]); shutil.copy(R+'build/fomt-plus.gba',R+'build/boy-baby-test.gba'); sys.exit()
print('>>',stage,'girl' if d[G+0x21B3]>>6==1 else 'boy','date',d[G+16:G+19].hex(),'Mary',d[M:M+0x1c].hex(),'counter',d[G+0x2144],'family',d[P:P+0x30].hex())
sheet(tag,'kai.png',8)
