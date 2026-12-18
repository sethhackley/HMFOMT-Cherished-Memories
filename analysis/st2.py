import sys; sys.path.insert(0,'mod')
import stone_art as S; from mapdata import *; from basement_art import crops; from PIL import Image
rom=open('fomt/baserom.gba','rb').read(); o=Image.new('RGB',(1300,1040))
for n in (0,1):
    img,l,t,c,used=S.farm(rom,n,1500,1501); print(n,'tiles',used,len(S.FREE[n]))
    m=Map(rom,n); tt,cc=crops(rom,0); img=img[:0x2fe*32]+tt; pal=m.pal[:8*32]+cc
    for px,py in [(94+2*i,22) for i in range(6)]+[(104,24+2*i) for i in range(3)]+[(112,26)]:
        for k,tile in enumerate(S.FENCE): l[1][(py+k//2)*128+px+k%2]=tile|10<<12
    im=draw(img,pal,l,m.w,m.h).crop((650,20,975,280))
    o.paste(im.crop((0,0,325,130)).resize((1300,520),0),(0,520*n))
    if n==0: im.crop((90,130,290,220)).resize((1200,540),0).save('analysis/shots/f.png')
o.save('analysis/shots/kai.png')
