from stew_test_saves import *
import glob
for i,(it,pre) in enumerate((('00002d9d',[]),('00002d00',[f'poke={F+0x45:x}:0a']))):
    d=run(f'EO{i}_',SRC,at(29,264,130,1),bag([])+[H(11),f'poke={F+0x54:x}:{it}']+pre,'400 down:20 20 down=l b 40 shot 60 shot 100 shot 300 shot down:30 60 shot right:30 60 shot a 300 shot'.split()); print('EGG',it,'stats',d[F+0x40:F+0x4c].hex(),d[G+16:G+19].hex())
fs=[f for i in (0,1) for f in sorted(glob.glob(A+f'shots/EO{i}_*.png'))]; o=Image.new('RGB',(240*7,320))
for i,f in enumerate(fs): o.paste(Image.open(f),(i%7*240,i//7*160))
o.save(A+'shots/kai.png')
