from st19 import *
import stone_art as S
from basement_art import piece
m=Map(rom,0); lum,gol=pic(desc(0x86d6530)[2:6]),pic(desc(0x86d6464)[2:6]); L=S.light
wall=piece(m,1,25,36,9,10)
def make(f):
    o=Picture(16,16); o.px=[[None if lum.px[y][x] is None else max(1,min(7,round(f(x,y)))) for x in range(16)] for y in range(16)]; return o
g=lambda x,y:1+6*(L(gol.px[y][x])-14)/17
l=lambda x,y:1+6*(L(lum.px[y][x])-7)/21
def w(x,y):
    yy=64+(y-7)%7 ; xx=26+(x+(4 if y>=14 else 0)); c=wall.px[yy][xx]
    return 2 if c is None else 1+6*(L(c)-14)/16
top=lambda y:y<=6
side={2:-1.5,3:-.7,4:0,11:-.5,12:-1.2,13:-2}
A=make(g); B=make(l)
C=make(lambda x,y:(g(x,y)-.6 if y<=5 else w(x,y)+side.get(x,0)))
D=make(lambda x,y:.55*g(x,y)+.45*l(x,y) if y>5 else .7*g(x,y)+.3*l(x,y))
pal10=struct.unpack_from('<16H',pal,32)
o=Image.new('RGB',(4*112,96),(222,206,74))
for k,p in enumerate((A,B,C,D)):
    for cx,cy in ((0,1),(1,1),(2,1),(2,2),(2,3),(4,1)):
        for y in range(16):
            for x in range(16):
                v=p.px[y][x]
                if v: r,gg,b=split(pal10[v]); o.putpixel((k*112+8+16*cx+x,16*cy+y),(r*8,gg*8,b*8))
o.resize((4*112*4,384),0).save('analysis/shots/kai.png')
