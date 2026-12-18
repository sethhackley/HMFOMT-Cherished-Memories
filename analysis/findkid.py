import sys; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/analysis')
from sprmap import *
from PIL import Image
s=Image.new('RGB',(24*64,12*64),(200,190,150)); 
import sys
a0=int(sys.argv[1]); st=int(sys.argv[2])
for i in range(24*12):
    a=a0+i*st
    if a>=F['anims'][1]: break
    S=steps(d,F,a)
    if not S: continue
    for j,c in enumerate(cell(d,F,S[0][0])):
        if c: s.putpixel((i%24*64+j%64,i//24*64+j//64),c)
s.save('/var/home/Seth/Projects/fomt-plus/analysis/shots/sheet_kid.png')
