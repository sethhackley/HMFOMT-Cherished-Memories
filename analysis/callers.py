"""callers.py ADDR...: Thumb bl callers and pointer words in the original ROM"""
import struct,sys
rom=open('/var/home/Seth/Projects/fomt-plus/fomt/baserom.gba','rb').read()
T=[int(a,16)&~1 for a in sys.argv[1:]]
hit={t:[] for t in T}; ptr={t:[] for t in T}
for a in range(0,0xE0000,2):
    hi,lo=struct.unpack_from('<HH',rom,a)
    if hi>>11==0x1e and lo>>11==0x1f:
        o=(hi&0x7ff)<<12|(lo&0x7ff)<<1; t=0x8000000+a+4+o-(o>>22<<23)
        if t in hit: hit[t].append(hex(0x8000000+a))
for a in range(0,len(rom)-3,4):
    v=struct.unpack_from('<I',rom,a)[0]
    if v&~1 in ptr and v>>25==4: ptr[v&~1].append(hex(0x8000000+a))
for t in T: print(hex(t),'bl',hit[t],'ptr',ptr[t])
