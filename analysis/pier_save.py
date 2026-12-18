"""Test save for Kai's pier scene: Summer 12 (Sat) 9 AM in Rose Square, his first three events done (from kai_base.sav)."""
import sys; sys.argv=['x','Rick']
from flow import *
import glob,shutil
A=R+'analysis/'; B=A+'saves/kai_base.sav'; S=A+'saves/kai_pier_test.sav'; L='600 start 120 start 120 a 120 a 480'.split()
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
make(B,[82,83,85],12,9,False,[],0)
shutil.move(S+'0',S); sheet('K','kai.png',8)
