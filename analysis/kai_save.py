"""Two-slot test save for Kai's heart events, standing in Rose Square by the beach steps.
Event flags only ever go up, so this starts from kai_base.sav (kai_base.py), where none has happened.
Data 1: Summer 11 (Fri) noon, no events yet. Data 2: Summer 11 (Fri) 2 PM, first two done, tired."""
import sys; sys.argv=['x','Rick']
from flow import *
import glob,shutil
A=R+'analysis/'; B=A+'saves/kai_base.sav'; S=A+'saves/kai_events_test.sav'; L='600 start 120 start 120 a 120 a 480'.split()
t=[int(p[-9:-5]) for p in glob.glob(A+'scripts/fomt/*.mary') if '"Table' in open(p,encoding='latin-1').read()]
for x in glob.glob(A+'shots/K*'): os.remove(x)
menu=[]
def make(src,two,d,h,tired,slot,k):
    s=''
    for n,(_,ev) in N.items(): s+=''.join(f'Proc03F({F[m]}, 0)\n' for m in ev if m in F)
    s+=''.join(f'Proc03F({F[m]}, 2)\n' for m in two)+''.join(f'Proc03F({f}, 2)\n' for f in (231,))+warp(1,40,280,2,'Proc0C8()\n')
    rom('ks',{i:s for i in t})
    w=int.from_bytes(q[G+0x1C1C:G+0x1C1E],'little'); w=(w&0x807f)|20<<7
    p=[f'poke={P+o+20:x}:'+('60ea' if n=='Kai' else '0000') for n,o in REC.items()]+[f'poke={G+0x1C34:x}:0000',f'poke={G+0x13:x}:00',f'poke={G+0x1C38:x}:08']+([f'poke={G+0x1C1C:x}:{w&255:02x}{w>>8:02x}'] if tired else [])
    play(R+'build/tmp-ks.gba',f'K{k}_',L+[day(1,1,d),H(h),'a','200','left:60','120',*p,'shot']+['start','120','a','150','shot','a','120','shot']+slot+'a 200 shot a 200 shot b 60 b 60 shot'.split()+['dumpsav='+S+'.new'],src); shutil.move(S+'.new',S+str(k))
q=ram(L,R+'build/fomt-plus.gba','q',B)
make(B,[],11,12,False,[],0)
make(B,[82,83],11,14,True,['right','30','shot'],1)
b,x,y=(bytearray(open(f,'rb').read()) for f in (B,S+'0',S+'1'))
ch=lambda a: [i for i in range(len(b)) if a[i]!=b[i]]
c0,c1=ch(x),ch(y); blocks=lambda c: sorted({i>>8 for i in c}); print('>>',[hex(i<<8) for i in blocks(c0)][:4],[hex(i<<8) for i in blocks(c0)][-3:],[hex(i<<8) for i in blocks(c1)][:4],[hex(i<<8) for i in blocks(c1)][-3:],'both',[hex(i) for i in set(c0)&set(c1)][:20])
for i in c1: x[i]=y[i]
open(S,'wb').write(x)
