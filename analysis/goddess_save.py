"""The boy married to the Harvest Goddess: goddess_save.py wed|preg|birth|crawl|walk. As boy_save.py, from kai_base.sav."""
import sys; stage=sys.argv[1]; CH=int(sys.argv[2]) if len(sys.argv)>2 else 2; sys.argv=['x','Rick']
from family import *
B=A+'saves/kai_base.sav'; s=lambda k:A+f'saves/boy_Goddess_{k}.sav'; M=P+0x2E4
tag='G'+stage+'_'; love=f'poke={M+20:x}:ffff'
if __name__=='__main__':
    if stage=='wed':
        q=ram(L,R+'build/fomt-plus.gba','q',B); g=q[G+0x21B3]&0x3f; c=q[M+22]&0xf8|5
        pick={1:[],2:['down','30'],3:['right','30'],4:['right','30','down','30']}[CH]+[wdate(1,1,12)]
        d=run(tag,B,'if Func03E(371) != 2\n{\nProc03F(370, 2)\nProc034(1, 1)\nProc038(848)\n}\n',[f'poke={G+0x21B3:x}:{g:02x}',day(1,1,12),H(9),love,f'poke={M+22:x}:{c:02x}',wdate(1,1,12),f'poke={G+0x1C34:x}:0000'],['900']+'a 160 '.split()*4+'1500 '.split()*7+['shot']+'a 250 shot'.split()*2+pick+'shot a 200 shot a 200 shot a 250 shot a 250 shot a 250 shot a 250 shot a 250 shot a 250 shot a 600 shot a 600 shot'.split()+SAVE_+['shot'],s('wed'))
    if stage=='preg': d=run(tag,s('wed'),SLEEP,[day(1,2,15),H(20),love,'left:4','10'],['300']+'a 150 shot'.split()*18+['300']+SAVE_+['shot'],s('preg'))
    if stage=='birth': d=run(tag,s('preg'),SLEEP,[day(2,0,16),H(20),f'poke={G+0x2144:x}:3a'],['300']+'a 150 '.split()*6+'a 150 shot'.split()*26+'start 60 a 200 shot'.split()+'a 200 shot'.split()*6+'b 900 shot b 200 shot b 200 shot'.split()+SAVE_+['shot'],s('birth'))
    if stage=='crawl': d=run(tag,s('birth'),SLEEP,[day(2,2,17),H(20),f'poke={P+0x29:x}:3b'],['300']+'a 150 shot'.split()*28+['300']+SAVE_+['shot'],s('crawl'))
    if stage=='walk': d=run(tag,s('crawl'),SLEEP,[day(3,0,18),H(20),f'poke={P+0x29:x}:77'],['300']+'a 150 shot'.split()*28+['300']+SAVE_+['shot'],s('walk'))
    print('>>',stage,'girl' if d[G+0x21B3]>>6==1 else 'boy','date',d[G+16:G+19].hex(),'her',d[M:M+0x1c].hex(),'counter',d[G+0x2144],'family',d[P:P+0x30].hex(),'named',d[G+0x21C6]>>7)
    sheet(tag,'kai.png',8)
