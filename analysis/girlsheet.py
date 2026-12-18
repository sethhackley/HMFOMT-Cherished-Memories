import sys; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/analysis')
from sprmap import *
from PIL import Image
L=list(range(0,516,9))+[66,126,130,134,270,338,398,402,454,510]
W=20; s=Image.new('RGB',(W*64,((len(L)+W-1)//W)*128),(200,190,150))
for i,a in enumerate(L):
    for k,(r,P) in enumerate(((d,F),(m,M))):
        px=cell(r,P,steps(r,P,a)[0][0])
        for j,c in enumerate(px):
            if c: s.putpixel((i%W*64+j%64,i//W*128+k*64+j//64),c)
s.save('/var/home/Seth/Projects/fomt-plus/analysis/shots/sheet_k.png')
bad=[a for a in range(26,514) if [t for f,t in steps(d,F,a)]!=[t for f,t in steps(m,M,a)]]
print('different timing',len(bad),bad[:20])
fr=set(f for a in range(26,514) for f,t in steps(m,M,a)); 
print('girl frames',len(fr),'tiles',sum(len(frame(m,M,f)[1])//32 for f in fr))
