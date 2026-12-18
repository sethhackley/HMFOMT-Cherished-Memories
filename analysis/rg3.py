"""Finds the rings and degree icons of More Friends (sprites on screen) in both ROMs."""
import struct,os; T=os.environ['T']; R='/var/home/Seth/Projects/fomt-plus/'
M=open(R+'roms/mfomt.gba','rb').read(); F=open(R+'roms/fomt.gba','rb').read()
for n in ('d0','d1','d2'):
    v=open(f'{T}/{n}.vram','rb').read(); p=open(f'{T}/{n}.pal','rb').read(); o=open(f'{T}/{n}.oam','rb').read()
    for i in range(128):
        a,b,c=struct.unpack_from('<3H',o,i*8)
        if a&0x300==0x200 or (a&255)>=160 and (a&255)<200: continue
        t=c&0x3ff; sz=(a>>14,b>>14)
        if sz!=(0,1): continue
        tl=v[0x10000+t*32:0x10000+t*32+128]; pal=p[0x200+(c>>12)*32:0x220+(c>>12)*32]
        f=lambda d,x:[hex(k) for k in range(0,len(d)-128,4) if d[k:k+len(x)]==x][:4]
        print(n,i,'xy',b&511,a&255,'tile',hex(t),'pal',c>>12,'MF',f(M,tl),f(M,pal),'F',f(F,tl),f(F,pal))
