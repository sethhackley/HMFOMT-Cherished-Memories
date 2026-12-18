"""Pressing A on the puppy, at both homes."""
import sys; sys.argv=['x']; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/analysis')
from puppy_rooms import *
for q in glob.glob(A+'shots/PT*'): os.remove(q)
for c,l,x,y in ((1,41,100,112),(2,14,152,132)): room(f'PT{c}_','girl',l,x,y,1,'shot a 20 shot a 60 shot a 100 shot a 100 shot a 60 shot a 60 shot a 60 shot'.split(),src=A+f'saves/pup_c{c}.sav')
sheet('PT','kai.png',8)
