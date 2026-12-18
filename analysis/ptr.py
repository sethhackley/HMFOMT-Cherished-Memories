import sys; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/analysis')
from newgame import *
import struct
A=R+'analysis/'
mem=lambda t:[f'mem=2000000:{A}{t}_e.bin',f'mem=3000000:{A}{t}_i.bin']
play(R+'build/fomt-plus.gba','GC_',NEW+NAME+'a 200 a 200 a 90'.split()+'a 170'.split()*75+mem('n'))
play(R+'build/fomt-plus.gba','GD_','600 start 120 start 120 a 120 a 480'.split()+mem('l'),A+'saves/fomt.sav')
play(R+'build/fomt-plus.gba','GE_','600 start 120 start 120 a 120 a 480'.split()+mem('m'),A+'saves/seth_year1_original.sav')
M={t:(open(A+t+'_e.bin','rb').read(),open(A+t+'_i.bin','rb').read()) for t in 'nlm'}
def ptrs(t,v):
    return {b+o for b,r in zip((0x2000000,0x3000000),M[t]) for o in range(0,len(r),4) if struct.unpack_from('<I',r,o)[0]==v}
L=ptrs('l',0x2004e0c); print('loaded refs',[hex(x) for x in sorted(L)]); L2=ptrs('m',0x2004e0c); print([hex(x) for x in sorted(L2)])
for a in sorted(L&L2):
    b,r=((0x2000000,M['n'][0]),(0x3000000,M['n'][1]))[a>=0x3000000]; print(hex(a),'new:',hex(struct.unpack_from('<I',r,a-b)[0]))
