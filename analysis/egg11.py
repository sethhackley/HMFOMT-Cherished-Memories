from stew_test_saves import *
import glob
BAG=bag(['542d9d00','002d0000'])
FEST='Proc034(2, 1)\nProc016(6, 198, 260)\nSetEntityPosition(0, 198, 260, 0)\nProc03F(420, 1)\nProc038(1217)\n'
for w,s in (('house',at(29,264,130,1)),('fest',FEST)):
  for i,k in enumerate(('down=l a:20 60','down=a l:20 60','down=l a 20 down=l a','down=b l:20 60','down=r a:20 60')):
    d=run(f'EK{i}{w[0]}_',SRC,s,BAG+D+[H(11)],f'400 {k} shot'.split()); print('EGG',w,k,'held',d[F+0x54:F+0x58].hex(),'bag',d[F+0x64:F+0x70].hex(),'tool',d[F+0x5C:F+0x5E].hex())
