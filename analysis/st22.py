from st8 import *
import family
W=['left:8','20']
S_='if Func03E(1) == 3\n{\n'+at(2,700,230,0)+'}\nelse\n{\n'+family.SLEEP+'}\n'
d=run('WN_',BOY,S_,W+[day(1,2,30),H(20)],['300']+'a 150 '.split()*12+['600','shot','a','200','shot','a','300','shot',f'mem=6000000:{A}v',f'mem=5000000:{A}p'])
print('EGG',d[G+16:G+19].hex())
film(('WN_',),3)
v=open(A+'v','rb').read()
from mapdata import Map
m=Map(open(R+'fomt/baserom.gba','rb').read(),1)
print('EGG ground entries',[hex(m.layers[0][y*128+90]) for y in (20,22,24,30)],'tile in vram',v[32*(m.layers[0][24*128+90]&1023):][:16].hex(), 'map img',m.img[32*(m.layers[0][24*128+90]&1023):][:16].hex())
