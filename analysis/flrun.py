import sys; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/analysis')
from newgame import *
G=R+'build/fomt-plus.gba'; T='a 170'.split()
for k,c in (('A',['right','30']),('B',[])):
    play(G,f'F{k}_','600 start 120 start 150'.split()+c+'a 100'.split()+NAME+['a','120']+NAME*3+'60 a 300'.split()+T*16+(T+['shot'])*38)
