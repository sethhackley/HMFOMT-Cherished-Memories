"""Pairs functions of More Friends with this game's: same code with the calls and the pool values masked."""
import sys,struct,re,bisect; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/analysis'); import vars as v
R='/var/home/Seth/Projects/fomt-plus/roms/'
M=open(R+'mfomt.gba','rb').read(); F=open(R+'fomt.gba','rb').read(); END=0xE8000
def sig(d,a,n=60):
    """halfwords from a up to a return; pool-relative loads, calls masked -> (tuple, literals, calls)"""
    out=[];lit=[];call=[];o=a;far=a
    while len(out)<400:
        h=v.u16(d,o)
        if h>>11==0x1E and v.bl(d,o) is not None: out.append('bl');call.append(v.bl(d,o));o+=4;continue
        if h>>11==9: p=((o+4)&~3)+(h&255)*4; lit.append(v.u32(d,p)); out.append(('ldr',(h>>8)&7))
        else: out.append(h)
        if h>>12==0xD and (h>>8&15)<14: t=o+4+((h&255)-((h&128)<<1))*2; far=max(far,t)
        if h>>11==0x1C: t=o+4+((h&0x7ff)-((h&0x400)<<1))*2; far=max(far,t)
        o+=2
        if (h&0xFF00)==0x4700 or (h&0xFF00)==0xBD00 or h==0x4687 or h>>11==0x1C:
            if far<o: break
            if h>>11==0x1C or (h&0xFF00) in(0x4700,0xBD00): o=far if far>o and not any(0 for _ in()) else o
    return tuple(out),lit,call
def find(a,lo=0,hi=END,d1=M,d2=F):
    s,lit,call=sig(d1,a); first=s[0]; r=[]
    for o in range(lo,hi,2):
        h=v.u16(d2,o)
        if isinstance(first,int) and h!=first: continue
        if sig(d2,o)[0]==s: r.append(o)
    return r
if __name__=='__main__':
    txt=open('/var/home/Seth/Projects/fomt-plus/analysis/ghidra/m1.c').read()
    for a in sorted({int(x,16)-0x8000000 for x in re.findall(r'func_0x(0[0-9a-f]{7})',txt)}):
        near=[x for x in find(a,max(0,a-0x9000),min(END,a+0x2000))]
        print(hex(a),[hex(x) for x in near][:8],M[a:a+16].hex(),[hex(x) for x in sig(M,a)[1]])
