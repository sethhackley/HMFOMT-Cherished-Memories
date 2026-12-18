"""For each pair of matching scripts: does the translated More Friends one differ, in what way, and what is missing?"""
import sys; sys.path[:0]=['/var/home/Seth/Projects/fomt-plus/mod','/var/home/Seth/Projects/fomt-plus/analysis']
import translate as T,girl_text as g
from pool import *
from align import F as FF,M as MM
fd=open('roms/fomt.gba','rb').read(); md=open('roms/mfomt.gba','rb').read()
V2={m:f for m,f in VM.items() if f is not None}
for m in range(121,390):
    if m-8>=0 and VD['mfomt'][m][0]=='call': V2[m]=m-8
V2|={m:m-2 for m in range(66,72)}; V2|={62:60,63:61,64:62,65:63,66:64}
for a,b in {495:0,496:0,497:0,498:0}.items(): V2.pop(a,None)
V2|={502+k:451+k for k in range(5)}
# flags with the same readers, straight shift
for m,f in ((184,176),(187,179),(200,192),(203,195),(216,208),(219,211),(230,222),(261,253),(277,269),(279,271)): V2[m]=f
CH={81:77,91:86,101:96,110:104,120:112,84:83,73:72,75:81,77:89,88:91,98:93,104:99,107:108}
V2|=CH; A|={87:82,88:83}
EXT=[428,429,430,431,432,433,528,529,530,531,532,501,422,423,424,425,493,494,495,496,497,498,507,508,509,510,511,541,544,566,112,117]
V2|={m:600+k for k,m in enumerate(EXT)}
ZERO=700
for m in (378,379,389,390,400,401): V2[m]=ZERO
def code(d,tab,i): return g.chunks(d,struct.unpack_from('<I',d,tab+4*i)[0]-0x8000000)
def tr(mid):
    gaps=collections.defaultdict(set)
    maps=dict(flag=lambda v:V2.get(v),anim=lambda v:AN.get(v),article=lambda v:A.get(v),script=lambda v:SM.get(v))
    r=T.translate(code(md,0x1014BC,mid),maps,lambda k,v:gaps[k].add(v)); return r,{k:sorted(v,key=str) for k,v in gaps.items()}
if __name__=='__main__':
    w=lambda i: f"{i}"
    diff=[];same=[]
    for f,m in sorted(M_.items()):
        if not 88<=f<1328 or m>=1393: continue
        a=code(fd,0xF89D4,f); b0=code(md,0x1014BC,m)
        if b'CODE' not in dict(a) or b'CODE' not in dict(b0): continue
        b,gp=tr(m)
        # compare love/portrait entities: pushes
        def ops(c):
            c=dict(c)[b'CODE'][4:]; pc=0; o=[]
            while pc<len(c):
                op=c[pc]; s=T.SIZE.get(op,0); v=int.from_bytes(c[pc+1:pc+1+s],'little')
                if 0x18<=op<=0x1e: v=0
                o.append((0x17 if op in(0x22,0x23) else op,v)); pc+=1+s
            return o
        x,y=ops(a),ops(b)
        sa,sb=(dict(c).get(b'STR ',b'') for c in(a,b))
        if x==y: same.append((f,sa==sb)); continue
        diff.append((f,m,len(x),len(y),gp))
    print('same code',len(same),'of which same text',sum(t for _,t in same)); print('diff',len(diff))
    for d in diff: print(d[0],d[1],d[2],d[3],dict(d[4]) or '')
