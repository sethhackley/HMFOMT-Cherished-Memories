"""What May and Stu say: the puppy once, then the usual; the other child and the gift of an item are as before; the puppy petted."""
import sys; sys.argv=['x']; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/analysis')
from puppy_rooms import *
for q in glob.glob(A+'shots/PT*'): os.remove(q)
def talk(k,c,who,l,x,y,days,steps):
    S=A+f'saves/pup_c{c}.sav'; tag=f'PT{k}_'; tmp=R+f'build/tmp-{tag}.sav'; shutil.copy(S,tmp); r=R+f'build/tmp-{tag}.gba'
    rom(tag,{i:f'Proc083({who})\nProc03F({DY}, {days})\n'+warp(l,x,y,1)+f'SetEntityPosition({who}, {x}, {y-18}, 0)\nProc038({1029 if who==5 else 1019})\n' for i in t})
    play(r,tag,L+[day(1,1,15),H(13),f'poke={G+8:x}:00','down:4','10','a','300']+steps+['mem=2000000:'+A+'q.bin'],tmp); os.remove(tmp); os.remove(r)
    d=open(A+'q.bin','rb').read(); os.remove(A+'q.bin'); print('>>',k,'said',d[D+0x2F]&63)
T='shot a 130 shot a 130 shot a 130 shot a 130 shot'.split()
talk(0,1,5,41,100,124,0,T); talk(1,1,5,41,100,124,1,T); talk(2,2,16,14,150,136,0,T); talk(3,2,16,14,150,136,1,T); talk(4,2,5,41,100,124,0,T)
sheet('PT','kai.png',5)
