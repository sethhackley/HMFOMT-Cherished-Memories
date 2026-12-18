from flow import *
import glob
SL='Proc034(2, 1)\nProc05C(50, -5)\nProc038(988)\n'
n=sys.argv[1]
for x in glob.glob(R+'analysis/shots/F[23]_*'): os.remove(x)
rom('sl',{347:SL}); Lw='600 start 120 start 120 a 120 a 180 a 300 down:12 left:30 left:30 left:30 up:40 up:40 up:40'.split()
C2=[]
y,s,d=DAY[n]
# morning of the wedding and the ceremony
play(R+'build/tmp-sl.gba','F2_',Lw+[day(y,s,d+6),f'poke={G+0x12:x}:06']+C2+['a']+['shot']+'500 shot a 100 shot'.split()*3+'a 130 shot'.split()*25+'a 300 shot'.split()*8+'start 400 shot start 300 shot a 200 shot a 200 shot a 300 shot a 400 shot'.split()+['mem=2000000:'+R+'analysis/ew.bin'],T1); sheet('F2_',f'flow2{n}.png',10)
