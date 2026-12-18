"""The six family test slots as they load, then baby-test 1 (clinic), baby-test 2 (birth) and child-test 1, 2 slept through."""
from where_kai import *
from PIL import Image
NEW=R+'build/fomt-plus.gba'; LD='600 start 120 start 120'.split(); o=Image.new('RGB',(1440,960)); pos=0
def shots(tag): return [i for i in (Image.open(f).convert('RGB') for f in sorted(glob.glob(A+f'shots/{tag}*')))]
for k,(slot,f) in enumerate(((1,'baby'),(2,'baby'),(1,'child'),(2,'child'),(1,'boy-baby'),(2,'boy-baby'))):
    trace(f'S{k}_',R+f'build/{f}-test.sav',LD+(['left','40'] if slot==1 else [])+'a 120 a 480 W shot'.split()); o.paste(shots(f'S{k}_')[-1],(k*240,0))
for k,(slot,f,n) in enumerate(((1,'baby',28),(1,'child',28),(2,'child',28),(1,'boy-baby',28),(2,'baby',60))):
    bed='up:60 10 right:80 20 a 100 a 100 a 400'
    trace(f'P{k}_',R+f'build/{f}-test.sav',LD+(['left','40'] if slot==1 else [])+'a 120 a 480'.split()+bed.split()+('a 130 shot '*22+'b 150 shot '*(n-22)+'W').split())
    s=[i for i in shots(f'P{k}_') if len(i.getcolors(1<<16))>1]; q=[]
    for i in s:
        if not q or i.tobytes()!=q[-1].tobytes(): q.append(i)
    for j,i in enumerate(q[3:4]+q[8:9]+q[12:13]+q[-3:]): o.paste(i,(j*240,(k+1)*160))
o.save(A+'shots/kai.png')
