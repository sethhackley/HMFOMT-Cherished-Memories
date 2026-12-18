import sys; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/analysis')
from newgame import *
T='a 170'.split()
OUT='b 60 b 60 down 12 down 12 down 12'.split()
S=NEW+NAME+'a 200 a 200 a 90 down 20 a 150 a 60 a 60'.split()+T*20+(T+['shot'])*6+T*52+'b 100 b 100 shot'.split()+sys.argv[2].split()
play(R+'build/fomt-plus.gba',sys.argv[1],S)
