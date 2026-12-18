from cel27 import *
tags=[]
for m,r in ((3,0),(2,1),(1,2),(2,0),(1,1),(0,2)):
    t=f'DC{m}{r}_'; tags.append(t)
    d=run(t,SRC,warp(r,400,176),lv(m)+[H(10)],'shot right:32 10 up:60 100 shot'.split()); print('room',r+1,'missing',m,'now at',int.from_bytes(d[G+0x1BD8+0x24:G+0x1BD8+0x28],'little')&1023, d[MISS])
sheet2(tags,4)
D=[]
for n in (600,99):
    D.append(run('DD_',SRC,f'Proc03F(40, {n})\n'+at(40,200,125,1),NONE+money+[H(12)],('a 60 a 100 '+'down 10 '*5+'a 60 a 60 a 100 b 100 b 100 b 100').split())); print('lumber start',n,info(D[-1])[5:8],[hex(i-G) for i in range(G,G+0x2400,2) if int.from_bytes(D[-1][i:i+2],'little')&0x3FF in ((500,) if n==600 else (99,))][:6])
