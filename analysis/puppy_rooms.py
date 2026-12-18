"""The puppy's rooms. 41: Yodel Farm, 14: Ellen's house."""
import sys; a=sys.argv[1:]; sys.argv=['x']; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/analysis')
from puppy import *
def room(tag,who,l,x,y,f,steps,setup='',src=None):
    for q in glob.glob(A+f'shots/{tag}*'): os.remove(q)
    tmp=R+f'build/tmp-{tag}.sav'; shutil.copy(src or SRC[who],tmp); r=R+f'build/tmp-{tag}.gba'
    rom(tag,{i:setup+warp(l,x,y,f) for i in t}); play(r,tag,L+[day(1,1,15),H(13),f'poke={G+8:x}:00',TO[who],'10','a','400']+steps,tmp); os.remove(tmp); os.remove(r)
if __name__=='__main__':
    for k,(l,x,y) in enumerate(((41,184,100),(14,150,120))): room(f'PR{k}_','girl',l,x,y,1,'shot 60 shot 60 shot a 60 shot a 100 shot a 100 shot'.split())
    sheet('PR','kai.png',6)
