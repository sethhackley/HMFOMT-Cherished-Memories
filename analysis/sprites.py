import struct
d=open('/var/home/Seth/Projects/fomt-plus/roms/fomt.gba','rb').read(); m=open('/var/home/Seth/Projects/fomt-plus/roms/mfomt.gba','rb').read()
SZ=(4,16,8,32,32,8,4); NM='anims frames oam tiles pals affine steps'.split()
def parse(r,o):
    t={};s=o
    for n,z in zip(NM,SZ):
        if o+4>len(r): return None
        c,p=struct.unpack_from('<HH',r,o)
        if p or (c==0 and n in('anims','frames','oam','tiles','pals','steps')): return None
        t[n]=(o+4,c); o+=4+c*z
    t['end']=o; t['start']=s
    # check: anims' step ranges
    a,c=t['anims']
    for i in (0,c//2,c-1):
        n,st=struct.unpack_from('<HH',r,a+4*i)
        if n+st>t['steps'][1] or n==0 and c<3: return None
    return t if o<=len(r) else None
def scan(r):
    L=len(r); refs=set()
    for (v,) in struct.iter_unpack('<I',r[:L//4*4]):
        if 0x8000000<=v<0x8000000+L and v%4==0: refs.add(v-0x8000000)
    return [p for o in sorted(refs) if o>0x100000 and (p:=parse(r,o))]
if __name__=='__main__':
    for nm,r in(('F',d),('M',m)):
        for p in scan(r):
            if p['frames'][1]>30: print(nm,hex(p['start']),hex(p['end']),{n:p[n][1] for n in NM})
