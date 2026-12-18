import sys; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/analysis')
from sprmap import *
from PIL import Image
for nm,a,b in (('kid',0x7537d0,0x6f950c),):
    P,Q=parse(d,a),parse(m,b); n=P['frames'][1]; print(nm,n,P['anims'][1])
    W=16; H=(n+W-1)//W; s=Image.new('RGB',(W*64,H*128),(200,190,150))
    for i in range(n):
        for k,(r,p) in enumerate(((d,P),(m,Q))):
            for j,c in enumerate(cell(r,p,i)):
                if c: s.putpixel((i%W*64+j%64,i//W*128+k*64+j//64),c)
    s.save('/var/home/Seth/Projects/fomt-plus/analysis/shots/sheet_kid.png')
