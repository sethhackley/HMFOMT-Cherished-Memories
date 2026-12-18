"""film.py SCRIPT FRAMES [girl=1] [poke...]: plays a script from the house clock, a shot every FRAMES game frames with A presses between"""
import sys,struct,os,glob; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/analysis')
from newgame import *
S=os.environ.get('SAV',R+'analysis/saves/fomt.sav'); base=open(R+'build/fomt-plus.gba','rb').read(); T=0xBF0000
GO='600 start 120 start 120 a 120 a 180 a 300'.split(); GO2='left:60 left:60 up:60 up:60 left:60 up:60 right:11 up:20 a:6'.split()
sid,n,g=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]); pokes=sys.argv[4:]
for x in glob.glob(R+f'analysis/shots/F{sid}_*'): os.remove(x)
d=bytearray(base); d[T+4*347:T+4*347+4]=base[T+4*sid:T+4*sid+4]; p=R+f'build/tmp-f{sid}.gba'; open(p,'wb').write(d)
play(p,f'F{sid}_',GO+[f'poke=6fbf:{0x40 if g else 0:02x}']+['poke='+x for x in pokes]+GO2+os.environ.get('STEP','110 shot a 5').split()*n,S); os.remove(p)
os.system(f'distrobox enter fomt-dev -- python3 analysis/grid.py F{sid}_ film{sid}.png {os.environ.get("COLS","8")} 240 160')
