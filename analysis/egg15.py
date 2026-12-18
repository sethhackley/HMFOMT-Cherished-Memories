from stew_test_saves import *
import glob
for it in ('002d9d00','002d0000'):
  for i,k in enumerate(('down=r b 300','down=r a 300','down=b r 300','down=a r 300','down=r down=b 300','down=l b 300')):
    d=run(f'EN{i}_',SRC,at(29,264,130,1)+'Proc048(45)\n'+(MARKED if it[4:6]=='9d' else ''),[H(11)],f'400 down:20 20 {k} shot'.split()) if 0 else run(f'EN{i}_',SRC,at(29,264,130,1),bag([])+[H(11),f'poke={F+0x54:x}:{"00"+it[0:0]+"00"+it[2:6]}'],f'400 down:20 20 {k} shot'.split())
    print('EGG',it,k,'held',d[F+0x54:F+0x58].hex(),'stats',d[F+0x40:F+0x4c].hex())
