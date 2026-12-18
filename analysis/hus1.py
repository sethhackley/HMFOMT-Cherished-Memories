from her import *
from visitors import day
SLEEP='Proc034(2, 1)\nProc05C(50, -5)\nProc038(988)\n'
r=rom('sl',{347:SLEEP}); d0=ram(LOAD,r,'H0_')
print('date',d0[G+16:G+19].hex(),'girl',hex(d0[G+0x21B3]),[(n,d0[P+o:P+o+24].hex()) for n,o in REC.items()])
def mar(n,c=6): return f'poke={P+REC[n]+22:x}:{d0[P+REC[n]+22]&~7|c:02x}'
GIRL=f'poke={G+0x21B3:x}:{d0[G+0x21B3]&0x3f|0x40:02x}'
if __name__=='__main__':
    for n in (sys.argv[1:] or ['Rick']):
        play(r,f'M{n}_',LOAD+[GIRL,mar(n)]+CLOCK+'1200 shot 200 shot 200 shot 300 shot 300 shot'.split(),FY); sheet(f'M{n}_',f'mar{n}.png')
