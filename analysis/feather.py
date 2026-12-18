from flow import *
import itertools
base=LOAD+married('none')+[f'poke={P+REC["Rick"]+20:x}:60ea',f'poke={G+0x1C34:x}:4b01',day(3,1,1),H(10)]+CLOCK+['200']
for i,k in enumerate(('b:20','r:20','l:20','select:20','l+b:20','l+a:20','r+a:20','r+b:20')):
    play(R+'build/tmp-fl.gba',f'K{i}_',base+[k,'shot','60','shot','a','60','shot'],FY)
sheet('K','kai.png',6)
