import sys; a=sys.argv[1:]; sys.argv=['x']
sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/analysis')
from puppy import *
import puppy
def dbg(tag,body):
    r=R+f'build/tmp-{tag}.gba'; rom(tag,{romance.PUPPIES:body} if body else {})
    for x in glob.glob(A+f'shots/{tag}*'): os.remove(x)
    tmp=R+f'build/tmp-{tag}.sav'; shutil.copy(SRC['boy'],tmp)
    play(r,tag,L+[day(1,1,15),H(9),f'poke={G+8:x}:00',AGE]+'down:60 10 left:26 10 down:40 200 left:10 down:60 250 shot 200 shot a 200 shot'.split(),tmp); os.remove(r); os.remove(tmp)
dbg('PD_',''); dbg('PE_','Proc037(1)\n'); dbg('PF_','TalkOpen()\nTalkMessage("Hello.\\x05")\nTalkClose()\n')
for x in sorted(glob.glob(A+'shots/P[DEF]_*')): print(x)
for x in glob.glob(A+'shots/P_*'): os.remove(x)
for k,x in enumerate(sorted(glob.glob(A+'shots/P[DEF]_*'))): shutil.copy(x,A+f'shots/P_{k:02}.png')
sheet('P_','kai.png',3)
