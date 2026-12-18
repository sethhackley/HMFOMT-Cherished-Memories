import sys; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/analysis')
from newgame import *
ASK='a 200 a 200 a 90 down 20 a 150 shot a 60 a 60 shot'.split()
S=NEW+NAME+ASK+'a 170'.split()*43+'shot'.split()+'a 170 shot'.split()*8+'a 170'.split()*14+'a 300 shot'.split()*10
play(R+'build/fomt-plus.gba','GB_',S+['dumpram='+R+'analysis/ng.bin'])
d=open(R+'analysis/ng.bin','rb').read(); print('flag byte',hex(d[0x6FBF]),'date',d[0x4E1C:0x4E1F].hex())
