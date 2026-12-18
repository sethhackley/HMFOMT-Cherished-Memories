import sys; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/analysis')
from flash import *
import sprmap as S
H='.123456789abcdef'
t,M=load()
def show(i,b):
    P=pix(t,M[i]); x0,y0,x1,y1=b; print('--',i,b)
    for y in range(y0,y1): print('%3d '%y+''.join('.' if not P[y][x] else (H[P[y][x][1]] if P[y][x][0]==0 else 'BK'[P[y][x][1]-1]) for x in range(x0,x1)))
for a in [(1,(118,48,140,73)),(3,(110,56,138,96)),(5,(120,60,148,100)),(7,(104,72,130,100)),(9,(60,50,92,84)),(11,(96,62,122,90)),(13,(112,66,134,88)),(15,(106,64,134,90)),(15,(134,64,156,90)),(19,(114,24,138,50)),(19,(118,62,140,90))]: show(*a)
lum=sorted((sum(rgb(PAL[k])),k) for k in range(1,16))
def sep(c): 
    v=.3*c[0]+.59*c[1]+.11*c[2]
    return min(range(1,16),key=lambda k:abs((.3*rgb(PAL[k])[0]+.59*rgb(PAL[k])[1]+.11*rgb(PAL[k])[2])-v))
for nm,r,P,al in(('girl',S.m,S.M,(402,403,404,405)),('stu',S.d,S.F,(2232,2233,2234,2235))):
    for a in al:
        px=S.cell(r,P,S.steps(r,P,a)[0][0]); ys=[j//64 for j,c in enumerate(px) if c]; xs=[j%64 for j,c in enumerate(px) if c]
        print('==',nm,a)
        for y in range(min(ys),max(ys)+1): print(''.join(H[sep(px[y*64+x])] if px[y*64+x] else '.' for x in range(min(xs)-1,max(xs)+2)))
