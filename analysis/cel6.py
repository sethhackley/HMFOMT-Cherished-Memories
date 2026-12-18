from cellar import *
W=warp(0).replace('Proc016(576, 288, 176)','Proc016(29, 32, 110)').replace('288, 176','32, 110')
down='right:144 10 up:40 90 shot'.split()
up='up:40 90 shot'.split()
d=go('CG_',W,EMPTY+[H(10),f'poke={G+500:x}:02'] if 0 else EMPTY+[H(10)],['shot','left:8','10','down:60','90','shot','down:10','5']+down+['down:10','5']+down+['down:10','5']+down+
   ['down:10','5']+up+['down:10','5','left:144','10']+up+['down:10','5','left:144','10']+up+['down:10','5','left:144','10']+up+['right:40','10','shot','down:60','10','shot'],cols=4)
print('house',d[G+500:G+504].hex())
