import sys; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/analysis')
from sprmap import *
from PIL import Image
# find May and Stu: draw all distinct standing frames 560-1440
import math
s=Image.new('RGB',(24*64,12*64),(120,160,220))
for i in range(288):
    a=516+i*8+0
    if a>=F['anims'][1]: break
    S=steps(d,F,a)
    if not S: continue
    for j,c in enumerate(cell(d,F,S[0][0])):
        if c: s.putpixel((i%24*64+j%64,i//24*64+j//64),c)
s.save('/var/home/Seth/Projects/fomt-plus/analysis/shots/sheet_kid.png')
