import sys; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/analysis')
from newgame import *
G=R+'build/fomt-plus.gba'
LONG='a 20 '*13; LONG=LONG.split()+'a 90 a 90'.split()
TOP='600 start 120 start 150'.split()
B='right:200 30 a 60 a 60 a 120'.split()
play(G,'Y1_',TOP+'right 30 a 100'.split()+LONG+['shot']+'a 30 shot a 120 shot'.split()+LONG+['shot']+LONG+'60 shot 12 shot a 6 shot 8 shot 8 shot 16 shot 60 shot 200 shot'.split())
