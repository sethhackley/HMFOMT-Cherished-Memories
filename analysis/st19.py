import struct,sys
sys.path.insert(0,'mod')
from mapdata import *; from basement_art import crops,Picture,split
from PIL import Image
rom=open('fomt/baserom.gba','rb').read()
tiles,pal=crops(rom,1)
def desc(p): return struct.unpack_from('<12H',rom,p-0x8000000)
def pic(entries):
    o=Picture(16,16)
    for n,e in enumerate(entries):
        t=e&1023
        if t in (0x3ff,): continue
        for y in range(8):
            for x in range(8):
                sx=7-x if e&0x400 else x; sy=7-y if e&0x800 else y
                v=tiles[32*(t-0x2fe)+4*sy+sx//2]>>4*(sx&1)&15
                if v: o.px[8*(n//2)+y][8*(n%2)+x]=struct.unpack_from('<H',pal,32*((e>>12)-9)+2*v)[0]
    return o
if __name__=='__main__':
    light=lambda c:(split(c)[0]*3+split(c)[1]*6+split(c)[2])/10
    for name,p in (('lumber',0x86d6530),('golden',0x86d6464),('stone',0x86d6614)):
        d=desc(p); print(name,[hex(e) for e in d]); o=pic(d[2:6])
        for r in o.px: print(' '.join('..' if c is None else '%2d'%light(c) for c in r))
