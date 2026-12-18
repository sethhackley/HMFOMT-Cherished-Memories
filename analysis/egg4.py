from egg2 import *
run('ED_',SRC,warp(3)+'Proc048(45)\n'+MARKED,EMPTY+[H(10)],'l 60 start 120 right 30 a 120 right 30 shot right 30 shot right 30 shot right 30 shot up 30 shot a 60 shot'.split())
d=run('EE_',SRC,warp(3)+'Proc048(45)\n'+MARKED,EMPTY+[H(10)],'60 r 90 shot 60 shot a 60 shot 120 shot 300 shot 600 shot'.split()); print('EGG eaten',d[F+0x44:F+0x5c].hex(),d[G+16:G+19].hex())
fs=sorted(glob.glob(A+'shots/ED_*.png'))+sorted(glob.glob(A+'shots/EE_*.png')); o=Image.new('RGB',(240*6,320))
for i,f in enumerate(fs): o.paste(Image.open(f),(i%6*240,i//6*160))
o.save(A+'shots/kai.png')
