import sys; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/analysis')
from newgame import *
A=R+'analysis/'; S=A+'saves/'
L='600 start 120 start 120 a 120 a 480'.split()
def girl(src,dst,extra=()):
    play(R+'build/fomt-plus.gba','SA_',L+[f'dumpram={A}q.bin'],src)
    b=open(A+'q.bin','rb').read()[0x6FBF]
    play(R+'build/fomt-plus.gba','SB_',L+[f'poke=6fbf:{(b&0x3f)|0x40:02x}',*extra]+f'start 120 a 150 a 120 a 200 a 200 dumpsav={dst}'.split(),src)
if __name__=='__main__':
    girl(S+'fomt.sav',A+'girl_t.sav')
    play(R+'build/fomt-plus.gba','SC_',L+'down:40 20 shot left:30 20 shot start 60 right 20 right 20 shot a 160 shot b 100 b 100 down:60 120 shot a 60 a 60 a 60 shot'.split()+[f'dumpram={A}q.bin'],A+'girl_t.sav')
    q=open(A+'q.bin','rb').read(); print(hex(q[0x6FBF]),hex(q[0x6FC0]))
    for v in range(0,9):
        play(R+'build/fomt-plus.gba',f'SD{v}_',L+[f'poke=6fc0:{(q[0x6FC0]&~0x3c)|(v<<2):02x}','down:40','20','shot'],A+'girl_t.sav')
