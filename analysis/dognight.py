"""One night at a time: the dog's place with and without free_dog."""
from dogtrap import *
rom('sl',{i:SLEEP for i in t}); N=R+'build/tmp-sl.gba'; b=bytearray(open(N,'rb').read())
for a,h in ((0xC024,"00b5031c1a789007"),(0x9BBA8,"10b5041c2d342178")): b[a:a+8]=bytes.fromhex(h)
V=R+'build/tmp-van.gba'; open(V,'wb').write(b)
for name,r in (('original',V),('new',N)):
  for lv,x,y in ((2,94,75),(2,94,140),(1,94,75),(1,200,60)):
    out=[]
    for n in (1,2,3,4):
        d=ram(LD+[f'poke={H0:x}:{q[H0]&0xfc|lv:02x}',put(x,y),H(20),'down:4','10','a','300']+('a 150 '*n).split()+['500'],r,'FD',shutil.copy(src,R+'build/tmp-q.sav'))
        out.append(((d[G+17]>>2)+1,d[G+18]&31,loc(d[G+0x1C70:])))
    print('>>',name,lv,(x,y),out)
