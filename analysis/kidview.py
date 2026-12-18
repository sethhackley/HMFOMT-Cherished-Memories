import sys; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/analysis')
from sprmap import *
from PIL import Image
s=Image.new('RGB',(24*64,9*64),(200,190,150))
for i in range(216):
    a=2140+i
    S=steps(d,F,a)
    if not S: continue
    for j,c in enumerate(cell(d,F,S[0][0])):
        if c: s.putpixel((i%24*64+j%64,i//24*64+j//64),c)
s.save('/var/home/Seth/Projects/fomt-plus/analysis/shots/sheet_kid.png')
