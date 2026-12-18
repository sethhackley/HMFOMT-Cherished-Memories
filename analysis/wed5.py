import sys; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/analysis')
from gotz4 import *
S=R+'analysis/saves/wedding_test.sav'
load='600 start 120 start 120 a 120 a 480'.split()
run_('real',S,'X5_',load+'right:60 20 up:30 20 right:20 20 a 60 a 1200 shot 400 shot 400 shot 400 shot a 250 shot a 150 shot a 150 shot a 150 shot a 400 shot 400 shot a 500 shot a 300 shot a 300 shot a 300 shot a 300 shot a 300 shot a 600 shot a 1500 shot a 1500 shot'.split())
