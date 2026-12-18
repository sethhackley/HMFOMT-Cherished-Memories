"""MFoMT -> FoMT animation numbers, by comparing the art itself. Writes anims.json {M: F or null}."""
import sys,struct,json,hashlib; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus')
R='/var/home/Seth/Projects/fomt-plus/'
src=open(R+'mod/build.py').read(); ns={'struct':struct}; exec(src[src.index('def read_pack'):src.index('def write_pack')],ns)
A=ns['read_pack'](open(R+'roms/fomt.gba','rb').read(),0x58BA28); B=ns['read_pack'](open(R+'roms/mfomt.gba','rb').read(),0x522C48)
def sig(P,a):
    n,s=struct.unpack('<HH',P[0][a]); o=[]
    for k in range(n):
        st=P[6][s+k]; f=struct.unpack('<HH',st)[0]; no,ob,nt,t,np,p,na,af=struct.unpack('<8H',P[1][f]); o.append((st[2:],b''.join(P[2][ob:ob+no]),b''.join(P[3][t:t+nt]),b''.join(P[4][p:p+np])))
    return hashlib.md5(repr(o).encode()).hexdigest()
sa=[sig(A,a) for a in range(len(A[0]))]; sb=[sig(B,a) for a in range(len(B[0]))]
import difflib
m={}
for t,i,j,k,l in difflib.SequenceMatcher(None,sb,sa,autojunk=False).get_opcodes():
    if t=='equal': m.update({i+x:k+x for x in range(j-i)})
    else: print(t,'M',i,j,'F',k,l)
    if t=='replace' and j-i==l-k: m.update({i+x:k+x for x in range(j-i)})
print(len(A[0]),len(B[0]),len(m)); json.dump({str(a):m.get(a) for a in range(len(sb))},open(R+'analysis/anims.json','w'))
