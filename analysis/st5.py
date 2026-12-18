from st3 import *
for d_,src in (((1,0,5),SRC),((1,1,5),SRC),((1,2,5),SRC),((1,3,5),SRC)):
  for h in (12,):
    run('ST9_',src,at(2,856,124,1),NONE+[day(*d_),H(h)],['100','shot',f'mem=5000000:{A}p']); p=struct.unpack('<256H',open(A+'p','rb').read()[:512])
    print('EGG',d_,h)
    for r in range(16):
        c=[tuple(p[16*r+i]>>k&31 for k in (0,5,10)) for i in range(16)]
        n=sorted((sum(x),i,x) for i,x in enumerate(c) if i and max(x)-min(x)<=3 and sum(x)>0); 
        if len(n)>4 or r==10: print('EGG  row',r,[(i,x) for _,i,x in n])
