import sys; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/mod')
from mapdata import *
from PIL import Image,ImageDraw
rom=open('/var/home/Seth/Projects/fomt-plus/fomt/baserom.gba','rb').read()
o=Image.new('RGB',(1500,1150),(90,90,90)); y0=0
for n,(x,y,w,h) in ((47,(23,11,7,8)),(45,(0,11,7,8)),(20,(11,9,8,8)),(40,(16,16,11,6)),(6,(73,12,8,5))):
    m=Map(rom,n); x0=0
    for k in (0,1,2):
        sub=[[l[(y+j)*m.w+x+i] for j in range(h) for i in range(w)] for l in m.layers]
        i=draw(m.img,m.pal,sub,w,h,(k,)); i=i.resize((i.width*4,i.height*4),0); o.paste(i,(x0,y0)); x0+=i.width+8
        print(n,k,sorted({e>>12 for e in sub[k] if e&0x3FF!=0x3FF}))
    i=draw(m.img,m.pal,sub,w,h); i=i.resize((i.width*4,i.height*4),0); o.paste(i,(x0,y0)); y0+=h*32+6
o.save('/var/home/Seth/Projects/fomt-plus/analysis/shots/kai.png')
