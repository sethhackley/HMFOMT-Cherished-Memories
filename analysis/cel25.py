import sys; sys.argv=['x','x']
from cel18 import *
import glob,collections,shutil
for f in sorted(glob.glob(R+'build/*.sav'))+[A+'saves/seth_year1_original.sav',A+'saves/kai_base.sav',A+'saves/fomt.sav']:
    shutil.copy(f,A+'c.sav'); tag='CY9_'; rom(tag,{}); r=R+f'build/tmp-{tag}.gba'
    play(r,tag,f'600 start 120 start 120 a 120 a 480 mem=2000000:{A}z'.split(),A+'c.sav'); os.remove(r)
    d=open(A+'z','rb').read(); b=d[FLD:FLD+4300]
    c=collections.Counter(b[3::4]); print('SAVE',f.split('/')[-1],d[G+16:G+19].hex(),dict(c.most_common(6)))
    if 'fomt-plus' in f or 'original' in f:
        for y in range(25): print('SAVE',bytes(b[4*(43*y+x)+3] for x in range(43)).hex(),' ',sum(b[4*(43*y+x)]|b[4*(43*y+x)+1] for x in range(43)))
os.remove(A+'c.sav'); os.remove(A+'z')
