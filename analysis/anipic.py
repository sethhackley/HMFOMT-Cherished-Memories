"""anipic.py OUT ROM PACKADDR ANIM...: first picture of each animation"""
import sys,struct; from PIL import Image
out,rom,at,ids=sys.argv[1],open(sys.argv[2],'rb').read(),int(sys.argv[3],16),list(map(int,sys.argv[4:]))
P=[]
for z in (4,16,8,32,32,8,4):
    n=struct.unpack_from('<H',rom,at)[0]; P.append([rom[at+4+i*z:at+4+(i+1)*z] for i in range(n)]); at+=4+n*z
print([len(p) for p in P])
SZ={(0,0):(1,1),(0,1):(2,2),(0,2):(4,4),(0,3):(8,8),(1,0):(2,1),(1,1):(4,1),(1,2):(4,2),(1,3):(8,4),(2,0):(1,2),(2,1):(1,4),(2,2):(2,4),(2,3):(4,8)}
im=Image.new('RGB',(64*8,64*((len(ids)+7)//8)),(90,160,90))
for i,a in enumerate(ids):
    n,s=struct.unpack('<HH',P[0][a]); f,d=struct.unpack('<HH',P[6][s]); no,o,nt,t,np,p,_,_=struct.unpack('<8H',P[1][f]); print(a,'steps',n,'frame',f,no,nt,np,p)
    for k in range(no)[::-1]:
        a0,a1,a2,_=struct.unpack('<4H',P[2][o+k]); w,h=SZ[a0>>14,a1>>14]; y=(a0&255)-(256 if a0&128 else 0); x=(a1&511)-(512 if a1&256 else 0)
        pal=struct.unpack('<16H',P[4][p+(a2>>12)]) if p+(a2>>12)<len(P[4]) else [0]*16
        for ty in range(h):
            for tx in range(w):
                td=P[3][t+(a2&1023)+ty*w+tx]
                for q in range(64):
                    c=td[q//2]>>(4*(q&1))&15
                    if c:
                        X,Y=tx*8+q%8,ty*8+q//8
                        if a1&0x1000: X=w*8-1-X
                        X+=x+32+i%8*64; Y+=y+48+i//8*64
                        if 0<=X<im.width and 0<=Y<im.height: v=pal[c]; im.putpixel((X,Y),((v&31)*8,(v>>5&31)*8,(v>>10&31)*8))
im.resize((im.width*2,im.height*2),0).save(out)
