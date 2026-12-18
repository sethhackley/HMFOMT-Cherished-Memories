"""The puppy at May's and at Stu's, and what they say about him: once, then their usual lines."""
import sys; sys.argv=['x']; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/analysis')
from puppy_rooms import *; import puppy_save
GO=lambda s: s.split()
for c,(l,x,y,s) in enumerate(((41,100,124,16),(14,120,112,5)),1):
    puppy_save.make(SRC['girl'],f'Proc03F({ST}, 3)\nProc03F({CH}, {c})\nProc03F({DY}, 0)\n','down:4',2,8)
    shutil.copy(A+'saves/pup2.sav',A+f'saves/pup_c{c}.sav')
    room(f'PR{c}_','girl',l,x,y,1,GO('shot 100 shot 100 shot 100 shot 100 shot 100 shot 100 shot 100 shot'),src=A+f'saves/pup_c{c}.sav')
sheet('PR','kai.png',8)
