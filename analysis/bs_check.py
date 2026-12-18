import sys; sys.argv=['x','Rick']
from flow import *
import glob
S=R+'analysis/saves/bachelors_test.sav'; L='600 start 120 start 120 a 120 a 480'.split()
for x in glob.glob(R+'analysis/shots/K*'): os.remove(x)
# in the real build: walk out of the house; and from the save, warp next to each man at a good hour
play(R+'build/fomt-plus.gba','K0_',L+'shot right:40 20 shot left:60 down:60 20 shot down:120 60 shot'.split(),S)
sheet('K','kai.png',4)
