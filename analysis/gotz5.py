from gotz4 import *
for t,b in (('xb_','be'),('xc_','b5'),('xd_','30')):
    print(b,state(WALK+[day(3,1,2),f'poke={B:x}:{b}']+'a 600 shot 600 shot 600 shot a 300 shot a 300'.split(),t))
