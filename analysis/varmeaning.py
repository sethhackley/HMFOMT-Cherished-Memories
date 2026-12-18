"""Describe each script variable by following its case in the ROM (static, no emulation): which GameData bits it
reads, or which call (event id, entity, count, rival) it makes. Writes vars.json."""
import sys,json,collections; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/analysis')
from vars import *
E_,G_=0x10000000,0x20000000
def follow(d,fn,o,end):
    r={0:E_,2:E_}; st={}; seen=0; first=None
    def val(x): return r.get(x)
    while seen<120:
        seen+=1; h=u16(d,o); b=bl(d,o); rd=(h>>3)&7; lo=h&7
        if b is not None:
            if fn<=b<end: o=b; continue
            return ['call',b,r.get(1),r.get(2),r.get(3),st.get(0),r.get(0)] if not first else ['flag',*first]
        n=o+2; t=h>>11
        if t==4: r[(h>>8)&7]=h&255
        elif t in(0,1) and True:
            k=(h>>6)&31; v=r.get(rd)
            if isinstance(v,int): r[lo]=(v<<k)&0xffffffff if t==0 else v>>k
            elif isinstance(v,tuple) and v[0]=='v':
                _,off,sz,bits=v  # bits: list of source bit for each of 32 positions
                if t==0: bits=([None]*k+bits)[:32]
                else: kk=k or 32; bits=bits[kk:]+[None]*kk
                r[lo]=('v',off,sz,bits)
            else: r[lo]=None
        elif t==9: r[(h>>8)&7]=u32(d,((o+4)&~3)+(h&255)*4)
        elif t==0x12: st[(h&255)*4]=r.get((h>>8)&7)
        elif h>>9 in(0x0C,0x0D):
            a,c=r.get(rd),r.get((h>>6)&7); r[lo]=(a+c if h>>9==0xC else a-c) if isinstance(a,int) and isinstance(c,int) else None
        elif h>>9 in(0x0E,0x0F): a=r.get(rd); k=(h>>6)&7; k=k if h>>9==0xE else -k; r[lo]=a+k if isinstance(a,int) else (a if k==0 else None)
        elif t in(6,7): a=r.get((h>>8)&7); k=(h&255)*(1 if t==6 else -1); r[(h>>8)&7]=a+k if isinstance(a,int) else None
        elif t in(0xD,0xF,0x11):
            sz={0xD:4,0xF:1,0x11:2}[t]; a=r.get(rd); a=a+((h>>6)&31)*sz if isinstance(a,int) else None
            if a==E_+0x350: r[lo]=G_
            elif a is not None and G_<=a<G_+0x4000:
                r[lo]=('v',a-G_,sz,list(range(sz*8))+[None]*(32-sz*8)); 
            else: r[lo]=None
        elif h>>8==0x42 or h>>6==0x100>>0 and False: pass
        elif h&0xFFC0==0x4000: # ands
            a,c=r.get(lo),r.get(rd)
            if isinstance(a,int) and isinstance(c,tuple): a,c=c,a
            if isinstance(a,tuple) and isinstance(c,int): r[lo]=('v',a[1],a[2],[x if c>>i&1 else None for i,x in enumerate(a[3])])
            else: r[lo]=None
        elif h&0xFF00==0x4600: r[(h&7)|((h>>4)&8)]=r.get((h>>3)&15)
        elif h>>11==0x1C: v=(h&0x7ff)<<1; v-=(v&0x800)<<1; n=o+4+v
        elif h>>8 in(0xBC,0xBD,0x47,0xB0) or h>>12==0xD or h>>11==5:
            for x in (r.get(2),r.get(0),r.get(1),r.get(3)):
                if isinstance(x,tuple):
                    bits=[i for i in x[3] if i is not None]
                    if bits: return ['flag',x[1]+bits[0]//8,bits[0]%8,len(bits)]
            return ['const',r.get(2),r.get(0)]
        o=n
    return ['?']
if __name__=='__main__':
    out={}
    for g,fn,end in(('fomt',0x4590c,0x49000),('mfomt',0x46024,0x4a500)):
        d=open(R+f'roms/{g}.gba','rb').read(); c=cases(d,fn); out[g]=[follow(d,fn,x,end) for x in c]
        print(g,len(c),collections.Counter(x[0] for x in out[g]), collections.Counter(hex(x[1]) for x in out[g] if x[0]=='call').most_common(8))
    json.dump(out,open(R+'analysis/vars.json','w'))
    for g in out: print(g,' '.join(f"{i}:{x[2:6] if x[0]=='call' else x[1:]}".replace(' ','') for i,x in enumerate(out[g]) if 62<=i<=118))
