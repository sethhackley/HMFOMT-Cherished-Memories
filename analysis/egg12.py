from stew_test_saves import *
BAG=bag(['542d9d00','002d0000'])
for i,k in enumerate(('down=l a','down=l a 100','down=l 10 a:4 100','down=l a 20 down=l a 200','down=l a 100 down=l a 100','down=l a 100 down=l a 100 down=l a 100')):
    d=run(f'EK{i}_',SRC,at(29,264,130,1),BAG+D+[H(11)],f'400 {k} shot'.split()); print('EGG',k,'held',d[F+0x54:F+0x58].hex(),'bag',d[F+0x60:F+0x84].hex())
d=run('EK9_',SRC,at(29,264,130,1),BAG+D+[H(11)],'400 shot'.split()); print('EGG start',d[F+0x54:F+0x58].hex(),'bag',d[F+0x60:F+0x84].hex())
import glob
fs=sorted(glob.glob(A+'shots/EK?_*.png')); o=Image.new('RGB',(240*7,160))
for i,f in enumerate(fs[:7]): o.paste(Image.open(f),(i*240,0))
o.save(A+'shots/kai.png')
