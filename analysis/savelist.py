"""What each save holds (both slots): gender, date, wife flags, child."""
import sys; sys.argv=['x','Rick']
from family import *
fs=sorted(glob.glob(A+'saves/*.sav'))+[R+'build/fomt-plus.sav']
for f in fs:
    if 'fam_' in f or '/V' in f: continue
    for slot in (1,2):
        tmp=R+'build/tmp-list.sav'; shutil.copy(f,tmp)
        d=ram('600 start 120 start 120'.split()+(['left','40'] if slot==1 else ['right','40'])+'a 120 a 480'.split(),R+'build/fomt-plus.gba','ls',tmp); os.remove(tmp)
        flag=lambda b: d[G+b]
        print('>>',f.split('/')[-1],slot,'girl' if d[G+0x21B3]>>6==1 else 'boy','yr',d[G+16],'season',d[G+17]&3,'day',(d[G+17]>>2)+1,'house',d[G+0x1F4]&3,d[G+0x1F5]>>4&1,'child',d[P+3]&2,'wed',{n:d[P+o+22]&7 for n,o in REC.items()},'name',bytes(d[G+0x1C00:G+0x1C1C]).hex())
