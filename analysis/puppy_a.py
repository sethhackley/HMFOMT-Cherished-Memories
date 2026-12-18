"""The puppy after a night's sleep, at both homes, and a real talk with A."""
import sys; sys.argv=['x']; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/analysis')
from puppy_rooms import *
for q in glob.glob(A+'shots/PT*'): os.remove(q)
r=R+'build/tmp-pn.gba'
tag='PT2_'; tmp=R+'build/tmp-pn.sav'; shutil.copy(A+'saves/pup_c2.sav',tmp)
rom('pn',{i:'Proc083(16)\n'+warp(14,176,78,1) for i in t})
play(r,tag,L+[f'poke={G+0x12:x}:{8:02x}{0x28>>3:02x}','down:4','10','a','300','down:2']+'a 20 '.split()*6+'shot'.split()+'a 70 shot'.split()*17,tmp)
os.remove(tmp); os.remove(r); sheet('PT','kai.png',6)
