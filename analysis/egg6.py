from egg2 import *
H0=G+0x1F4
d0=run('EG_',SRC,'',[H(10)],['shot']); b1=d0[H0+1]; print('EGG house',d0[H0:H0+8].hex())
FR=[f'poke={H0+1:x}:{b1|2:02x}',f'poke={H0+8:x}:2d0000052d9d0001']
import sys
for n in (0,1):
    d=run(f'EG{n}_',SRC,f'Proc048(45)\n{MARKED}Proc034(3, 1)\nProc0A{n}()\nProc036(3, 1)\n',FR+[H(10)],'100 shot right 30 shot a 60 shot right 30 a 60 shot right 30 a 60 shot'.split()); print('EGG',n,d[H0+8:H0+8+16].hex(),'held',d[F+0x54:F+0x58].hex(),'bag',d[F+0x64:F+0x6c].hex())
fs=sorted(glob.glob(A+'shots/EG0_*.png'))+sorted(glob.glob(A+'shots/EG1_*.png')); o=Image.new('RGB',(240*5,320))
for i,f in enumerate(fs): o.paste(Image.open(f),(i%5*240,i//5*160))
o.save(A+'shots/kai.png')
