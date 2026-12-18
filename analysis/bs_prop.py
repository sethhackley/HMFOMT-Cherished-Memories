import sys; sys.argv=['x','Rick']
from flow import *
import glob,re
S=R+'analysis/saves/bachelors_test.sav'; L='600 start 120 start 120 a 120 a 480'.split()
t=[int(p[-9:-5]) for p in glob.glob(R+'analysis/scripts/fomt/*.mary') if '"Table' in open(p,encoding='latin-1').read()]
w=warp(12,88,155,3,'Proc0C8()\n')
rom('bs',{i:w for i in t})
for x in glob.glob(R+'analysis/shots/K*'): os.remove(x)
play(R+'build/tmp-bs.gba','K0_',L+[H(13),'a']+'200 shot b:8 80 shot'.split()+'a 110 shot'.split()*10,S); sheet('K','kai.png',6)
