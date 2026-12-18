import sys; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/analysis')
from flash import *
from PIL import Image,ImageDraw
t,M=load()
B={1:(112,46,148,124),3:(48+0,32,0,0)}
def crop(i,box,z=10):
    P=pix(t,M[i]); x0,y0,x1,y1=box; im=Image.new('RGB',((x1-x0)*z,(y1-y0)*z),(120,160,220))
    for y in range(y0,y1):
        for x in range(x0,x1):
            q=P[y][x]
            if q: im.paste(rgb(PAL[q[0]*16+q[1]]),((x-x0)*z,(y-y0)*z,(x-x0)*z+z-1,(y-y0)*z+z-1))
    return im
L=[(1,(116,48,144,76)),(3,(104,56,132,96)),(5,(88,52,148,100)),(7,(104,66,132,100)),(9,(64,52,92,80)),(11,(96,60,144,92)),(13,(108,64,136,92)),(15,(104,64,160,92)),(17,(112,48,140,76)),(19,(112,24,140,52)),(19,(112,62,140,92))]
W=Image.new('RGB',(1900,1250)); x=y=h=0
for i,b in L:
    c=crop(i,b,11)
    if x+c.width>1900: x=0;y+=h+6;h=0
    W.paste(c,(x,y)); ImageDraw.Draw(W).text((x+3,y+3),str(i),(255,0,0)); x+=c.width+6; h=max(h,c.height)
W.save(R+'analysis/shots/sheet_fz.png')
