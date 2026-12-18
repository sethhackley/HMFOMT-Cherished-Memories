"""Which minutes give the 4:44 broadcast, AM and PM."""
from tv444b import *
from PIL import Image
o=Image.new('RGB',(1440,320)); src=A+'saves/boy_Mary_wed.sav'
for k,(h,m) in enumerate(((4,39),(4,40),(4,44),(4,49),(4,50),(5,44),(16,39),(16,40),(16,49),(16,50),(6,44),(18,44))):
    for x in glob.glob(A+'shots/TM_*'): os.remove(x)
    play(R+'build/fomt-plus.gba','TM_',['600','start','120','start','120','a','120','a','480',f'poke={G+0x12:x}:{h|(m&7)<<5:02x}',f'poke={G+0x13:x}:{0x78|m>>3:02x}','30']+'up:60 10 a 60 a 180 shot'.split(),src)
    o.paste(Image.open(glob.glob(A+'shots/TM_*')[0]).convert('RGB'),(k%6*240,k//6*160))
o.save(A+'shots/kai.png')
