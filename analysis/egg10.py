from stew_test_saves import *
import glob
BAG=bag(['542d9d00','002d0000'])
for i,k in enumerate(('l+b','r+b','l+a','select','b','l+r')):
    s='Proc034(2, 1)\nProc016(6, 198, 260)\nSetEntityPosition(0, 198, 260, 0)\nProc03F(420, 1)\nProc038(1217)\n'
    d=run(f'EK{i}_',SRC,s,BAG+D+[H(11)],f'300 {k}:8 60 shot {k}:8 60'.split()); print('EGG',k,'held',d[F+0x54:F+0x58].hex(),'bag',d[F+0x64:F+0x70].hex())
fs=sorted(glob.glob(A+'shots/EK?_*.png')); o=Image.new('RGB',(240*len(fs),160))
for i,f in enumerate(fs): o.paste(Image.open(f),(i*240,0))
o.save(A+'shots/kai.png')
