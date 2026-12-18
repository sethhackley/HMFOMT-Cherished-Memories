"""Data 2 of build/puppy-test: the puppy to May and to Stu; which friendship bytes move."""
import sys; sys.argv=['x']; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/analysis')
from puppy import *
M=[]
for who in ('May','Stu'):
    tmp=R+'build/tmp-pg.sav'; shutil.copy(R+'build/puppy-test.sav',tmp); f=A+'pg.bin'; g=A+'pg0.bin'
    play(R+'build/puppy-test.gba','PG_',L+[f'mem=2000000:{g}']+OUT['girl']+'a 130 '.split()*8+(['down:4','20'] if who=='Stu' else [])+'a 130 '.split()*7+['800',f'mem=2000000:{f}','shot'],tmp)
    a=open(g,'rb').read(); b=open(f,'rb').read(); M.append(b); os.remove(tmp); os.remove(f); os.remove(g)
    print('>>',who,'state',b[D+0x2E]>>5,'child',b[D+0x2F]>>6,'changed friendship',[(hex(o),a[P+o],b[P+o]) for o in range(0x30,0x478) if b[P+o]-a[P+o] in (10,50)])
