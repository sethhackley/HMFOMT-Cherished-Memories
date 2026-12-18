"""Draws mod/data/cherished.txt, the gold words of the title screen (160x16; a digit is a colour of title.GOLD).
Lettering rendered from URW Bookman Demi Italic."""
from PIL import Image,ImageDraw,ImageFont
S=8; F=ImageFont.truetype('/usr/share/fonts/urw-base35/URWBookman-DemiItalic.otf',14*S)
im=Image.new('L',(220*S,30*S)); ImageDraw.Draw(im).text((10*S,4*S),'Cherished Memories',fill=255,font=F)
m=im.crop(im.getbbox()); m=m.resize((150,12),Image.BOX); p=m.load()
on={(x+5,y+2) for x in range(150) for y in range(12) if p[x,y]>.45*255}
g=[['.']*160 for _ in range(16)]
for x,y in on:
    for a in (-1,0,1):
        for b in (-1,0,1): g[y+b][x+a]='1'
for x,y in on: g[y][x]='2233445566778'[y-2]
open('/var/home/Seth/Projects/fomt-plus/mod/data/cherished.txt','w').write('\n'.join(map(''.join,g))+'\n')
