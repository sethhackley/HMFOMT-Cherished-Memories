from rg2 import *
import re
txt=open('/var/home/Seth/Projects/fomt-plus/analysis/ghidra/m1.c').read()
for x in sorted(set(re.findall(r'_DAT_08(0[0-9a-f]{5})',txt))): print(x,hex(v.u32(M,int(x,16))),end='; ')
print()
def sites(d,fn,bk=14):
    """how the first argument of calls to fn is made: GameData + constant"""
    out={}
    for a in range(0x9000,0xD2000,2):
        if v.bl(d,a)==fn:
            c=[]
            for b in range(a-2,a-bk*2,-2):
                h=v.u16(d,b)
                if h>>11==9: c.append(hex(v.u32(d,((b+4)&~3)+(h&255)*4)))
                elif h>>11==4: # movs; maybe shifted
                    s=v.u16(d,b+2); c.append(hex((h&255)<<((s>>6)&31)) if s>>11==0 else hex(h&255))
                elif (h>>8)>=0x30 and (h>>8)<0x38: c.append('+'+hex(h&255))
            out[hex(a)]=c
    return out
pairs={0xb194:0xb124,0xa1fa0:0x9ce1c,0xa0194:0x9b228,0x9b6c:0x9b00,0xcee8:0xce74,0xcf84:0xcf10,0xc5e4:0xc570,0xbf88:0xbf14,0xc638:0xc5c4,0xced8:0xce64,0x10f2c:0x10e48,0xf6d8:0xf5fc,0xf944:0xf868,0xf2e0:0xf204,0xf26c:0xf190,0xe5b8:0xe530,0xe9e0:0xe958,0xb478:0xb408,0x9f964:0x9aa28,0xf6b4:0xf5d8,0xa34d0:0x9e33c,0xa362c:0x9e498,0xa3800:0x9e66c,0xe5d0:0xe548,0xe9bc:0xe934}
import sys
if len(sys.argv)>1:
    for m,f in pairs.items():
        print(hex(m),hex(f)); s=sites(F,f)
        for a,c in list(s.items())[:5]: print('    F',a,c[:6])
