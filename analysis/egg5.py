from egg2 import *
run('ED_',SRC,warp(3)+'Proc048(45)\n'+MARKED,EMPTY+[H(10)],'l 60 start 120 right 30 a 120 right 30 right 30 up 30 shot'.split())
for k in ('r','l','select','b','r:40'):
    d=run('EF'+k[0]+str(len(k))+'_',SRC,warp(3)+'Proc048(45)\n'+MARKED,EMPTY+[H(10)],f'60 {k} 60 shot 200 shot'.split()); print('EGG',k,'held',d[F+0x54:F+0x5A].hex(),'stamina word',d[F+0x44:F+0x48].hex(),'bag',d[F+0x64:F+0x6c].hex())
fs=sorted(glob.glob(A+'shots/ED_*.png'))+sorted(glob.glob(A+'shots/EF*.png')); o=Image.new('RGB',(240*6,320))
for i,f in enumerate(fs[:12]): o.paste(Image.open(f),(i%6*240,i//6*160))
o.save(A+'shots/kai.png')
