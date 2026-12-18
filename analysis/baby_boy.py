import sys; sys.argv=['x','Rick']
from family import *
from her import *
from hus3 import *
for r in ('/home/Seth/.claude/jobs/5486d2fe/tmp/old.gba',R+'build/fomt-plus.gba'):
    out=[]
    for h in (8,12,19,21):
        d=ram(LOAD+[H(h),f'poke={P+0x29:x}:05']+'left:60 left:60 up:60 up:60 left:60 up:60 400'.split(),r,'bb',FY); out.append((h,d[P+4:P+10].hex(),d[P+0x29],d[G+0x21B3]>>6))
    print('>>',out)
