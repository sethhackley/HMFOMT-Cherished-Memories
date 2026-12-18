"""The game's pictures of held items: analysis/shots/items/NAME.png and .bin (16 colour indexes, palette)"""
from cellar import *
from PIL import Image
import struct,json
D=A+'shots/items/'; os.makedirs(D,exist_ok=True)
SZ={(0,0):(8,8),(0,1):(16,16),(0,2):(32,32),(0,3):(64,64),(1,0):(16,8),(1,1):(32,8),(1,2):(32,16),(1,3):(64,32),(2,0):(8,16),(2,1):(8,32),(2,2):(16,32),(2,3):(32,64)}
o=Image.new('RGB',(1400,900),(90,90,90)); y0=0
for name,cmd in (('mushroom','Proc048(44)'),('poison','Proc048(45)'),('truffle','Proc048(46)'),('lumber','Proc049(89)')):
    run('IT_',SRC,warp(3,368,264)+cmd+'\n',EMPTY+[H(10)],['60',f'mem=7000000:{A}o',f'mem=6000000:{A}v',f'mem=5000000:{A}p'])
    oam,v,p=(open(A+x,'rb').read() for x in 'ovp'); [os.remove(A+x) for x in 'ovp']; p=p[512:1024]; v=v[0x10000:]; x0=0
    for i in range(128):
        a,b,c=struct.unpack_from('<3H',oam,8*i)
        if a>>8&3==2: continue
        w,h=SZ[a>>14,b>>14]; X=b&511; Y=a&255; pal=c>>12; t=c&1023
        if X>=240 or Y>=160 or w*h>1024: continue
        im=Image.new('RGB',(w,h),(200,0,200)); ix=[]
        for yy in range(h):
            for xx in range(w):
                q=v[(t+yy//8*(w//8)+xx//8)*32+yy%8*4+xx%8//2 & 0x7FFF]>>4*(xx&1)&15; ix.append(q)
                if q: cc=struct.unpack_from('<H',p,32*pal+2*q)[0]; im.putpixel((xx,yy),tuple((cc>>k&31)*255//31 for k in (0,5,10)))
        print('IT',name,i,w,h,'at',X,Y,'pal',pal)
        json.dump(dict(w=w,h=h,px=ix,pal=list(struct.unpack_from('<16H',p,32*pal))),open(D+f'{name}_{i}.json','w'))
        if x0+w*5<1400: o.paste(im.resize((w*5,h*5),0),(x0,y0)); x0+=w*5+10
    y0+=220
o.save(A+'shots/kai.png')
