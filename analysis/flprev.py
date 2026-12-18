import sys; sys.path[:0]=['/var/home/Seth/Projects/fomt-plus/analysis','/var/home/Seth/Projects/fomt-plus/mod']
from flash import *
import re, flashback
from PIL import Image
src=open(R+'mod/build.py').read(); ns={'struct':struct}; exec(src[src.index('def read_pack'):src.index('def write_pack')],ns)
gt,gm=flashback.build(bytearray(d),ns['read_pack'](d,0x58BA28)); print('tiles',len(gt)//32)
t,M=load(); z=5
V=[(0,(104,40,152,88)),(1,(100,48,148,96)),(2,(84,54,150,102)),(3,(96,60,144,108)),(4,(84,46,132,94)),(5,(92,54,150,102)),(6,(96,56,144,104)),(7,(100,52,160,100)),(8,(104,40,152,88)),(9,(104,20,152,116))]
W=Image.new('RGB',(1620,1250)); x=y=h=0
for i,(x0,y0,x1,y1) in V:
    B=pix(t,M[2*i])
    for mm,tt in ((M[2*i+1],t),(struct.unpack('<640H',gm[i]),gt)):
        P=pix(tt,mm); im=Image.new('RGB',(x1-x0,y1-y0))
        for yy in range(y0,y1):
            for xx in range(x0,x1):
                q=P[yy][xx] or B[yy][xx]
                if q: im.putpixel((xx-x0,yy-y0),rgb(PAL[q[0]*16+q[1]]))
        im=im.resize((im.width*z,im.height*z),0)
        if x+im.width>1620: x=0;y+=h+4;h=0
        W.paste(im,(x,y)); x+=im.width+4; h=max(h,im.height)
W.save(R+'analysis/shots/sheet_fz.png')
