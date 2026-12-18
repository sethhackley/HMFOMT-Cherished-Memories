"""allmaps.py: every map of the game as a picture, analysis/shots/maps/NN.png"""
import sys,os; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/mod')
from mapdata import *
from PIL import Image,ImageDraw
R='/var/home/Seth/Projects/fomt-plus/'; D=R+'analysis/shots/maps/'; os.makedirs(D,exist_ok=True)
rom=open(R+'fomt/baserom.gba','rb').read(); ims=[]
for n in range(66):
    try: m=Map(rom,n); im=draw(m.img,m.pal,m.layers,m.w,m.h).convert('RGB')
    except Exception as e: print(n,e); continue
    im.save(D+f'{n:02}.png'); ims.append((n,im)); print(n,m.w,m.h,end=' | ')
for p in range(0,len(ims),22):
    o=Image.new('RGB',(1500,1000)); d=ImageDraw.Draw(o); 
    for i,(n,im) in enumerate(ims[p:p+22]):
        t=im.copy(); t.thumbnail((246,246)); x,y=i%6*250,i//6*250; o.paste(t,(x,y)); d.text((x+2,y+2),str(n),fill=(255,0,0))
    o.save(D+f'all{p//22}.png')
