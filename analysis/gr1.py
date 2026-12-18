from st10 import *
import shutil
for rom,tag in ((R+'build/fomt-plus.gba','M'),(R+'fomt/baserom.gba','V')):
  for k,keys in (('1','left:3 40 a 120'),('2','a 120 right:3 40')):
    shutil.copy(R+'build/stone-test.sav',A+'c.sav')
    shutil.copy(rom,R+'build/tmp-gr.gba')
    play(R+'build/tmp-gr.gba',f'Q{tag}{k}_',f'600 start 120 start 120 {keys} shot a 480 mem=2000000:{A}z1 shot'.split(),A+'c.sav')
    d=open(A+'z1','rb').read(); print('EGG',tag,k,'date',d[G+16:G+19].hex(),'job',d[G+0x1F78:G+0x1F7A].hex(),'gold',int.from_bytes(d[G+0x1AA8:G+0x1AAC],'little'),'loc',d[F:F+12].hex(),'stones',count(d))
film(('QM1_','QM2_','QV1_','QV2_'),2)
