"""Describe each script variable (Func03E) of both games from the code of its case."""
import struct,subprocess,re,sys,json,collections
R='/var/home/Seth/Projects/fomt-plus/'
def find_handler(d):
    out=[]
    for m in re.finditer(rb'\xf0\xb5\x57\x46\x4e\x46\x45\x46\xe0\xb4.\xb0\x05\x1c',d,re.S): out.append(m.start())
    return out
def u32(d,o): return struct.unpack_from('<I',d,o)[0]
def u16(d,o): return struct.unpack_from('<H',d,o)[0]
def bl(d,o):
    a,b=u16(d,o),u16(d,o+2)
    if a>>11!=0x1E or b>>11!=0x1F: return None
    v=((a&0x7ff)<<12)|((b&0x7ff)<<1); v-=(v&0x400000)<<1
    return o+4+v
def table(d,h,ops):
    # ldr r1,[pc,#4]; adds; ldr; mov pc ; .word table
    for o in range(h,h+0x40,2):
        if u16(d,o)&0xFF00==0x4900 and u16(d,o+6)==0x4687: t=u32(d,((o+4)&~3)+(u16(d,o)&255)*4)-0x8000000; return [u32(d,t+4*i)-0x8000000 for i in range(ops)]
def varfn(d,case):
    o=case; n=[]
    while len(n)<1:
        x=bl(d,o)
        if x: n.append(x); o+=2
        o+=2
    return n[0]
def cases(d,fn):
    for o in range(fn,fn+0x60,2):
        if u16(d,o)&0xFF00==0x4900 and u16(d,o+6)==0x4687:
            t=u32(d,((o+4)&~3)+(u16(d,o)&255)*4)-0x8000000; break
    for o in range(fn,fn+0x30,2):
        if u16(d,o)&0xF800==0x4800 and 0x100<u32(d,((o+4)&~3)+(u16(d,o)&255)*4)<0x400: n=u32(d,((o+4)&~3)+(u16(d,o)&255)*4)+1; break
    return [u32(d,t+4*i)-0x8000000 for i in range(n)]
def trace(d,o):
    """straight-line symbolic run: constants in registers, until bl or return; -> ('call',target,regs,stack) or ('bits',offset,shifts)"""
    r={}; st={}; shifts=[]; off=None
    for _ in range(60):
        h=u16(d,o); b=bl(d,o)
        if b is not None: return ('call',b,{k:v for k,v in r.items() if k<4},st,shifts,o)
        if h>>11==4: r[(h>>8)&7]=h&255
        elif h>>11==0 and h: s,dn=(h>>3)&7,h&7; k=(h>>6)&31; shifts.append(('l',k)); r[dn]=(r[s]<<k)&0xffffffff if isinstance(r.get(s),int) else None
        elif h>>11==1: shifts.append(('r',(h>>6)&31)); r[h&7]=None
        elif h>>11==9: r[(h>>8)&7]=u32(d,((o+4)&~3)+(h&255)*4)
        elif h>>11==0x12: st[(h&255)*4]=r.get((h>>8)&7)
        elif h>>9==0x0C:
            a,b_=r.get((h>>3)&7),r.get((h>>6)&7); r[h&7]=(a if isinstance(a,int) else 0)+(b_ if isinstance(b_,int) else 0)
        elif h>>9==0x0E: a=r.get((h>>3)&7); r[h&7]=a+((h>>6)&7) if isinstance(a,int) else a
        elif h>>11==6: a=r.get((h>>8)&7); r[(h>>8)&7]=a+(h&255) if isinstance(a,int) else a
        elif h>>11 in(0xF,0x11,0xD):
            sz={0xF:1,0x11:2,0xD:4}[h>>11]; base=r.get((h>>3)&7)
            if isinstance(base,int) and base>0x400: off=(base+((h>>6)&31)*sz,sz)
            r[h&7]=None
        elif h>>12==8 or h>>13==3: # store byte/half/word reg+imm
            if h>>11==0xC and False: pass
            mbase=r.get((h>>3)&7)
            if isinstance(mbase,tuple): pass
        elif h>>11==0x1C: # b
            v=(h&0x7ff)<<1; v-=(v&0x800)<<1; return ('bits',off,shifts,r,st)
        elif h&0xFF00==0x4700: return ('bits',off,shifts,r,st)
        elif h&0xFF00==0x4600: r[(h&7)|((h>>4)&8)]=r.get((h>>3)&15)
        o+=2
    return ('?',)
if __name__=='__main__':
    for g,ops,op in(('fomt',0x147,0x3D),('mfomt',0x14B,0x3E)):
        d=open(R+f'roms/{g}.gba','rb').read(); hs=find_handler(d)
        for h in hs:
            t=table(d,h,ops)
            if t and all(h<x<h+0x7000 for x in t): break
        fn=varfn(d,t[op]); c=cases(d,fn); print(g,hex(h),'var fn',hex(fn),'vars',len(c))
        cnt=collections.Counter()
        for i,x in enumerate(c):
            q=trace(d,x); cnt[(q[0],hex(q[1]) if q[0]=='call' else '')]+=1
            if 60<=i<=84 or i in(380,500): print(i,hex(x),q[:5] if q[0]=='call' else q[:3])
        print(cnt.most_common(12))
