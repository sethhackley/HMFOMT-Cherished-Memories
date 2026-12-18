import sys; sys.argv=['x','Rick']
from flow import *
import glob
for x in glob.glob(R+'analysis/shots/K*'): os.remove(x)
S=R+'analysis/saves/kai_events_test.sav'; g=R+'build/fomt-plus.gba'
D1='600 start 120 start 120 a 120 a 480'.split(); D2='600 start 120 start 120 a 120 a 480'.split()
# Data 1
play(g,'K0_',['600','start','120','start','120','left','30','a','120','a','480','shot','right:60','150','shot']+'a 130 shot'.split()*22,S)
play(g,'K1_',D2+['shot','right:60','150','shot']+'a 130 shot'.split()*22,S)
sheet('K','kai.png',8)
