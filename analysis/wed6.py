import sys; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/analysis')
from gotz4 import *
S=R+'analysis/saves/wedding_test.sav'
load='600 start 120 start 120 a 120 a 480'.split()
run_('real',S,'X6_',load+'right:60 20 up:30 20 right:20 20 a 60 a 2400 a 250 a 150 a 150 a 150 a 1200 a 6000 shot 3000 shot 3000 shot 3000 shot a 400 shot a 400 shot a 400 shot'.split())
