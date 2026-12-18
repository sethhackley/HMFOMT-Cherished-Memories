"""The Goddess at the fireworks and the full moon: walks in through the maps' own entry scripts (goddess_fest.py)."""
import sys; sys.argv=['x','wed']
from goddess_save import *
name=[f'poke={P+0x18:x}:'+b'Leo\0\0\0\0\0\0\0\0\0'.hex()]
def go(tag,src,d0,h,m,x,y,steps,poke=[],give='',gate=991):
    s=f'if Func03E(580) != 3\n{{\nProc03F(580, 3)\n{give}Proc034(1, 1)\nProc0F7({h}, 10)\nProc12A()\nProc016({m}, {x}, {y})\nSetEntityPosition(0, {x}, {y}, 1)\nProc035(1, 1)\nProc038({gate})\n}}\n'
    d=run(tag,src,s,['left:4','200','left:4','10',d0]+name+poke,['300','shot']+steps); print('>>',tag,d[G+16:G+19].hex(),d[M:M+0x1c].hex())
if __name__=='__main__':
    for x in glob.glob(A+'shots/GD*'): os.remove(x)
    c=s('crawl')
    fire=dict(give='Proc03F(414, 1)\n',gate=1191)
    go('GDa_',c,day(2,1,24),20,1,24,280,'400 b 60 right:10 60 right:40 20 shot down:130 20 shot right:45 20 shot up:170 20 shot a 200 shot a 300 a 600 shot 300 shot 300 shot 300 a 400 shot a 300 a 400 shot'.split()+'500 shot a 100 '.split()*6+['1200','shot'],**fire)
    sheet('GD','kai.png',8)
