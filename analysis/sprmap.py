import sys; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/analysis')
from sprites import *
import hashlib
F=parse(d,0x58ba28); M=parse(m,0x522c48)
SH={(0,0):(1,1),(0,1):(2,2),(0,2):(4,4),(0,3):(8,8),(1,0):(2,1),(1,1):(4,1),(1,2):(4,2),(1,3):(8,4),(2,0):(1,2),(2,1):(1,4),(2,2):(2,4),(2,3):(4,8)}
def frame(r,P,i):
    no,so,nt,st,np,sp,na,sa=struct.unpack_from('<8H',r,P['frames'][0]+16*i)
    oam=r[P['oam'][0]+8*so:P['oam'][0]+8*(so+no)]
    return oam, r[P['tiles'][0]+32*st:P['tiles'][0]+32*(st+nt)], r[P['pals'][0]+32*sp:P['pals'][0]+32*(sp+np)]
def steps(r,P,a):
    n,s=struct.unpack_from('<HH',r,P['anims'][0]+4*a)
    return [struct.unpack_from('<HH',r,P['steps'][0]+4*(s+k)) for k in range(n)]
def sig(r,P,a,pal=True):
    h=hashlib.md5()
    for f,t in steps(r,P,a):
        o,g,p=frame(r,P,f); h.update(struct.pack('<H',t)+o+g+(p if pal else b''))
    return h.hexdigest()
def cell(r,P,i,W=64,H=64,ox=32,oy=48):
    o,g,p=frame(r,P,i); px=[None]*(W*H)
    for k in range(len(o)//8-1,-1,-1):
        a0,a1,a2,_=struct.unpack_from('<4H',o,8*k); w,h=SH[(a0>>14,a1>>14)]; y=a0&255; x=a1&511
        y-=256*(y>127); x-=512*(x>255); t=a2&1023; pb=a2>>12
        for ty in range(h):
            for tx in range(w):
                T=t+ty*w+tx
                for j in range(64):
                    if 32*T+j//2>=len(g): continue
                    v=g[32*T+j//2]>>(4*(j&1))&15
                    if not v: continue
                    X=tx*8+j%8; Y=ty*8+j//8
                    if a1&0x1000: X=w*8-1-X
                    if a1&0x2000: Y=h*8-1-Y
                    X+=x+ox; Y+=y+oy
                    if 0<=X<W and 0<=Y<H and 32*pb+2*v+2<=len(p):
                        c=struct.unpack_from('<H',p,32*pb+2*v)[0]; px[Y*W+X]=((c&31)*8,(c>>5&31)*8,(c>>10&31)*8)
    return px
if __name__=='__main__':
    sf=[sig(d,F,a) for a in range(F['anims'][1])]; sm=[sig(m,M,a) for a in range(M['anims'][1])]
    import difflib
    for op in difflib.SequenceMatcher(None,sf,sm,autojunk=False).get_opcodes():
        if op[2]-op[1]>3 or op[4]-op[3]>3 : print(op)
