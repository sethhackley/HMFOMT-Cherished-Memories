import sys; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/analysis')
from newgame import *
A=R+'analysis/'; G=R+'build/fomt-plus.gba'; T='a 170'.split()
TOP='600 start 120 start 150'.split(); REST=NAME+['a','120']+NAME+NAME+NAME+['60']
DIARY='b 100 b 100 up:50 20 right:60 20 up:30 20 shot a 60 a 60 a 60 a 60 a 120 a 200'.split()
def flag(f): d=open(f,'rb').read(); print('gender',d[int.from_bytes(open(A+'i.bin','rb').read()[0xCE0:0xCE4],'little')-0x2000000+0x21B3]>>6)
M=[f'mem=2000000:{A}e.bin',f'mem=3000000:{A}i.bin']
play(G,'X1_',TOP+'right 30 a 100'.split()+REST+'shot a 300 shot'.split()+T*3+['shot']+T*70+DIARY+M+[f'dumpsav={A}g.sav']); flag(A+'e.bin')
play(G,'X2_',TOP+'a 100'.split()+REST+'a 300 shot'.split()+M); flag(A+'e.bin')
# "No" on the last page goes back; the girl is still picked; change to the boy
play(G,'X3_',TOP+'right 30 a 100'.split()+REST+'down 20 a 200 shot left 30 a 100'.split()+REST+'shot a 300 shot'.split()+M); flag(A+'e.bin')
play(G,'X4_','600 start 120 start 120 a 120 a 480 shot'.split()+M,A+'g.sav'); flag(A+'e.bin')
play(G,'X5_','600 start 120 start 120 a 120 a 480 shot'.split()+M,A+'saves/live_before_girl.sav'); flag(A+'e.bin')
