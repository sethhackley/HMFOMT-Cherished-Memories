import struct
def u32(d,o): return struct.unpack_from('<I',d,o)[0]
f=open('/var/home/Seth/Projects/fomt-plus/roms/fomt.gba','rb').read(); m=open('/var/home/Seth/Projects/fomt-plus/roms/mfomt.gba','rb').read()
def show(d,a):
    n=u32(d,a+4); l=u32(d,a+8)-0x8000000; print(hex(a),'chooser',hex(u32(d,a)),'n',n)
    for i in range(n):
        p=u32(d,l+4*i)
        if not p: print(i,'none'); continue
        p-=0x8000000; c,e=u32(d,p),u32(d,p+4)-0x8000000
        for k in range(c):
            t,q=struct.unpack_from('<II',d,e+8*k); q-=0x8000000; w=struct.unpack_from('<IhhH',d,q)
            x=w if 1 else 0; h=t//60+6; print(' ',i,f'{h%24}:{t%60:02}',d[q:q+12].hex(' ',2), 'bed' if d[q+4:q+8]==bytes.fromhex('a001d0ff') else '')
show(f,0xF29C0)
# the same table in More Friends: same list shape with the bed point
bed=bytes.fromhex('00000000a001d0ff')
i=m.find(bed)
while i>=0 and i<0x130000:
    print('mf point',hex(i),m[i:i+12].hex()); i=m.find(bed,i+1)
pts=[]
for a in range(0xFA000,0x106000,4):
    n=u32(m,a+4); l=u32(m,a+8)
    if n==6 and 0x80f0000<=l<0x8110000 and u32(m,a)&1 and 0x8030000<=u32(m,a)<0x8060000 and a+12==l-0x8000000: show(m,a); 
print('---- near the MF bed point')
for a in range(0xfb280,0xfb374,4):
    v=u32(m,a); 
    if v&1 and 0x803c000<=v<0x8042000: print('table?',hex(a)); show(m,a)
