import sys
from where_kai import *
OLD='/home/Seth/.claude/jobs/5486d2fe/tmp/old.gba'; NEW=R+'build/fomt-plus.gba'
from PIL import Image
o=Image.new('RGB',(1200,960)); y=0
for r in (OLD,NEW):
    for x,n in enumerate(('Rick','Kai','Cliff','Gray','Doctor')):
        tag=f'E{y}{x}_'
        for f in glob.glob(A+f'shots/{tag}*'): os.remove(f)
        play(r,tag,L+[day(2,0,15),H(19),f'poke={G+0x13:x}:1e','240','shot'],sav(n,'preg')); o.paste(Image.open(sorted(glob.glob(A+f'shots/{tag}*'))[-1]).convert('RGB'),(x*240,y*160))
    y+=1
for k,(slot,f) in enumerate(((1,'baby'),(2,'baby'),(1,'child'),(2,'child'),(1,'boy-baby'),(2,'boy-baby'))):
    tag=f'E9{k}_'; tmp=R+'build/tmp-e.sav'; shutil.copy(R+f'build/{f}-test.sav',tmp)
    for q in glob.glob(A+f'shots/{tag}*'): os.remove(q)
    play(NEW,tag,'600 start 120 start 120'.split()+(['left','40'] if slot==1 else [])+'a 120 a 480 shot'.split(),tmp); os.remove(tmp)
    o.paste(Image.open(sorted(glob.glob(A+f'shots/{tag}*'))[-1]).convert('RGB'),(k%5*240,(2+k//5)*160))
for k,(s,w) in enumerate(((659,'pop'),(660,'ann'),(662,'kar'),(663,'mary'))):
    tag=f'E8{k}_'; i=run(tag,A+'saves/boy_Mary_preg.sav',f'Proc034(1, 1)\nProc038({s})\n',[],('a 130 shot '*14).split())
    fs=[Image.open(f).convert('RGB') for f in sorted(glob.glob(A+f'shots/{tag}*'))]
    fs=[f for f in fs if len(f.getcolors(1<<16))>1]; o.paste(fs[min(9,len(fs)-1)],(k*240,4*160)); o.paste(fs[-1],(k*240,5*160))
o.save(A+'shots/kai.png')
LD='600 start 120 start 120 left 40 a 120 a 480'.split()
trace('K2_',R+'build/baby-test.sav',LD+[H(17),f'poke={G+0x13:x}:14']+'down:60 10 left:26 10 down:40 200 left:10 down:60 250 W'.split()+'600 W'.split()*13)
