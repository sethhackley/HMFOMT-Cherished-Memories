import sys; sys.argv=['x','x']
from cel18 import *
import shutil
for src in ('basement-test','fomt-plus'):
    for k in ('left:3 40','right:3 40'):
        shutil.copy(R+f'build/{src}.sav',A+'c.sav'); tag='CY9_'; rom(tag,{}); r=R+f'build/tmp-{tag}.gba'
        play(r,tag,f'600 start 120 start 120 {k} a 120 a 480 mem=2000000:{A}z'.split(),A+'c.sav'); os.remove(r)
        d=open(A+'z','rb').read(); print('SLOT',src,k[:5],info(d),'lumber',int.from_bytes(d[G+0x24:G+0x26],'little')&0x3FF,'missing',d[FLD+4*710+3])
os.remove(A+'c.sav'); os.remove(A+'z')
