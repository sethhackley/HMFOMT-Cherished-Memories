import sys,struct; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/analysis')
from newgame import *
from concurrent.futures import ThreadPoolExecutor
S=R+'analysis/saves/fomt.sav'; base=open(R+'build/fomt-plus.gba','rb').read(); T=0xBF0000
GO='600 start 120 start 120 a 120 a 180 a 300'.split(); GO2='left:60 left:60 up:60 up:60 left:60 up:60 right:11 up:20 a:6 150 shot'.split()
play(R+'build/fomt-plus.gba','T0_',GO+[f'dumpram={R}analysis/q.bin'],S); b=open(R+'analysis/q.bin','rb').read()[0x6FBF]&0x3f
def go(a):
    sid,g=a; d=bytearray(base); d[T+4*347:T+4*347+4]=base[T+4*sid:T+4*sid+4]; p=R+f'build/tmp-t{sid}.gba'; open(p,'wb').write(d)
    play(p,f'T{sid}{"BG"[g]}_',GO+[f'poke=6fbf:{b|g<<6:02x}']+GO2+'a 110 a 110 shot'.split()*10,S)
ids=[int(x) for x in sys.argv[1:]]
for i in ids: go((i,1))
for g in ():
    play(R+'build/fomt-plus.gba','T0_',GO+[f'poke=6fbf:{b|g<<6:02x}','down:60','left:60','200','mem=3000000:'+R+'analysis/iw.bin'],S)
    w=open(R+'analysis/iw.bin','rb').read(); print(w[0xE80:0xEC0].split(b'\0')[0],w[0xEC0:0xF00].split(b'\0')[0])
