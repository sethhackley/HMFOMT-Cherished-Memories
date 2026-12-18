import sys; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/analysis')
from sprmap import *
from PIL import Image
import json
A=json.load(open('/var/home/Seth/Projects/fomt-plus/mod/data/mfomt_maps.json'))['anim']
mf=[0,1,2,3,4,8,12,16,20,*range(611,671,4)]
s=Image.new('RGB',(len(mf)*64,3*64),(200,190,150))
def put(r,P,a,x,y):
    if a is None or a>=P['anims'][1]: return
    S=steps(r,P,a)
    if not S: return
    for j,c in enumerate(cell(r,P,S[0][0])):
        if c: s.putpixel((x*64+j%64,y*64+j//64),c)
for i,a in enumerate(mf):
    put(m,M,a,i,0)                # More Friends
    put(d,F,A.get(str(a)),i,1)    # what we turn it into
    put(d,F,a if a<100 else a-12,i,2)  # this game, same place
print([(a,A.get(str(a))) for a in mf]); s.save('/var/home/Seth/Projects/fomt-plus/analysis/shots/child.png')
