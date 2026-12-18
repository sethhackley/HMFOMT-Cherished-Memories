"""Two-slot test save for Kai's question about the beach house, standing next to him on the beach, Summer 10 (Thu) 10 AM, beach house built.
Data 1: he is married to Popuri (all their events, rival count 5). Data 2: he is single."""
import sys; sys.argv=['x','Rick']
from flow import *
import glob,shutil
A=R+'analysis/'; B=A+'saves/kai_base.sav'; S=A+'saves/kai_house_test.sav'; L='600 start 120 start 120 a 120 a 480'.split()
t=[int(p[-9:-5]) for p in glob.glob(A+'scripts/fomt/*.mary') if '"Table' in open(p,encoding='latin-1').read()]
for x in glob.glob(A+'shots/K*'): os.remove(x)
menu=[]
def make(src,wed,slot,k):
    s=''
    if wed: s+=''.join(f'Proc03F({f}, 2)\n' for f in (122,123,124,125,126,127))
    s+='Proc083(26)\nProc083(3)\n'+warp(*AT['Kai'],'Proc0C8()\n'); rom('kh',{i:s for i in t})
    o=P+REC['Kai']; v=int.from_bytes(q[o+22:o+24],'little')&~0x1c7|(5<<6 if wed else 0)
    p=[f'poke={P+x+20:x}:0000' for x in REC.values()]+[f'poke={o+22:x}:{v&255:02x}{v>>8:02x}',f'poke={G+0x1C34:x}:0000',f'poke={G+0x13:x}:00']
    play(R+'build/tmp-kh.gba',f'K{k}_',L+[day(1,1,10),H(10),'a','200',*p,'30','shot']+['start','120','a','150','a','120']+slot+'a 200 shot a 200 b 60 b 60 shot'.split()+['dumpsav='+S+'.new'],src); shutil.move(S+'.new',S+str(k))
q=ram(L,R+'build/fomt-plus.gba','q',B)
make(B,True,[],0)
make(B,False,['right','30'],1)
b,x,y=(bytearray(open(f,'rb').read()) for f in (B,S+'0',S+'1'))
ch=lambda a: [i for i in range(len(b)) if a[i]!=b[i]]
c0,c1=ch(x),ch(y); blocks=lambda c: sorted({i>>8 for i in c}); print('>>',[hex(i<<8) for i in blocks(c0)][:4],[hex(i<<8) for i in blocks(c0)][-3:],[hex(i<<8) for i in blocks(c1)][:4],[hex(i<<8) for i in blocks(c1)][-3:],'both',[hex(i) for i in set(c0)&set(c1)][:20])
for i in c1: x[i]=y[i]
open(S,'wb').write(x)
for k,c in ((2,['left','30']),(3,[])):      # both slots in the finished game
    play(R+'build/fomt-plus.gba',f'K{k}_','600 start 120 start 120'.split()+c+'a 120 a 480 shot'.split()+'a 140 shot'.split()*7,S)
d=ram('600 start 120 start 120 left 30 a 120 a 480'.split(),R+'build/fomt-plus.gba','q',S); o=P+REC['Kai']+22; print('>> rival count',int.from_bytes(d[o:o+2],'little')>>6&7,'her own',d[o]&7,'girl',d[G+0x21B3]>>6)
sheet('K','kai.png',8); os.remove(S+'0'); os.remove(S+'1')
