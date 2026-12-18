import sys,struct
R='/var/home/Seth/Projects/fomt-plus/'
sys.path.insert(0,R+'fomt/tools/scripts')
from decompress import unpack
d=open(R+'roms/fomt.gba','rb').read()
PAL=struct.unpack_from('<32H',d,0x747A14)
rgb=lambda c:tuple((c>>s&31)*255//31 for s in(0,5,10))
def load():
    t,f,_=unpack(d,0x743058); maps=[]
    for i in range(20):
        p=struct.unpack_from('<I',d,0xFB1E4+4*i)[0]-0x8000000
        x,f2,_=unpack(d,p); maps.append(struct.unpack('<%dH'%(len(x)//2),bytes(x)))
    return bytes(t),maps
def pix(tiles,m):  # -> 240x160 list of (colour index 0..15, bank) or None where transparent
    out=[[None]*256 for _ in range(160)]
    for k,e in enumerate(m):
        n=e&1023;h=e>>10&1;v=e>>11&1;b=e>>12
        for y in range(8):
            for x in range(8):
                o=n*32+(7-y if v else y)*4+(7-x if h else x)//2
                c=tiles[o]>>(4*((7-x if h else x)&1))&15 if o<len(tiles) else 0
                if c: out[k//32*8+y][k%32*8+x]=(b,c)
    return out
if __name__=='__main__':
    from PIL import Image
    t,M=load(); print('tiles',len(t)//32,'maps',[len(m) for m in M])
    used=set(e&1023 for m in M for e in m); print('used',len(used),max(used),'blank',[hex(M[i][0]) for i in range(20)])
    print([hex(c) for c in PAL])
    W=Image.new('RGB',(5*242,4*162),(255,0,255))
    for i,m in enumerate(M):
        P=pix(t,m); 
        for y in range(160):
            for x in range(240):
                if P[y][x]: W.putpixel((i%5*242+x,i//5*162+y),rgb(PAL[P[y][x][0]*16+P[y][x][1]]) if P[y][x][0]<2 else (0,0,255))
    W.save(R+'analysis/shots/sheet_fl.png')
