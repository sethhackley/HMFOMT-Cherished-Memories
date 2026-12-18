from mapview import *
def crops():
    u8=lambda a,n:list(rom[a-0x8000000:a-0x8000000+n])
    T=[]
    for k in range(0x27):
        p=struct.unpack_from('<I',rom,0xE93F8+12*k)[0]; T.append((p,u8(0x80E93FC+12*k,6),struct.unpack_from('<H',rom,0xE9402+12*k)[0]))
    return T
if __name__=='__main__':
    for k,t in enumerate(crops()): print(hex(k),hex(t[0]),t[1],t[2])
    for p in (0x86D6518,0x86D6520,0x86D6528,0x86D6458,0x86D6608):
        print(hex(p),[hex(x) for x in struct.unpack_from('<6H',rom,p-0x8000000)])
