from gotz4 import *
b='be00'; d0=2
for n in range(6):
    s=state(WALK+[day(3,1,d0+n),f'poke={B:x}:{b}']+'a 2600'.split(),f'ya{n}_'); raw=open(R+'analysis/v.bin','rb').read()[B:B+2].hex(); print('morning of Summer',s['date'][2],s,raw); b=raw
    if s['owned']: break
