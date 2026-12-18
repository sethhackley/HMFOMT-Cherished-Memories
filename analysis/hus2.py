from hus1 import *
from concurrent.futures import ThreadPoolExecutor
H=lambda h,m=0: f'poke={G+0x12:x}:{h:02x}'
def go(n):
    play(r,f'N{n}_',LOAD+[GIRL,mar(n)]+CLOCK+'1200 shot 300 shot'.split()+['start:2','20','start:2','20',H(22)]+'up:20 left:30 200 right:40 right:40 up:60 shot 600 shot 900 shot'.split(),FY); sheet(f'N{n}_',f'hus{n}.png',5)
for n in REC: go(n)
os.system(f'cd {R}analysis/shots; python3 -c "pass"')
