from hus3 import *
B=R+'build/tmp-wB.gba'
def ents(steps,r=B,lo=0x80E6A00,hi=0x80E7500):
    play(r,'q',steps+['mem=2000000:'+R+'analysis/ew.bin'],FY); d=open(R+'analysis/ew.bin','rb').read(); out=[]
    for i in range(0x14,len(d)-0x48,4):
        v=struct.unpack_from('<I',d,i)[0]
        if lo<=v<hi: out.append((hex(i-0x14),hex(v),d[i-0x14:i+0x38].hex(' ',4)))
    return out
if __name__=='__main__':
    for nm,who in (('Kai',married('Kai')),('Mary',[])):
        print(nm); [print(' ',*e) for e in ents(LOAD+who+[H(23)]+CLOCK+['400'])]
