"""build/puppy-test: Data 1 (boy), the morning Barley comes to ask; Data 2 (girl), the morning he brings the puppy."""
import sys; sys.argv=['x']; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/analysis')
from puppy import *
def make(src,body,turn,slot,h):
    rom('fx',{i:'Proc083(4)\nProc083(5)\nProc083(16)\nProc080(4, 180)\n'+body for i in t}); f=A+f'saves/pup{slot}.sav'; tag=f'X{slot}_'
    for x in glob.glob(A+f'shots/{tag}*'): os.remove(x)
    play(R+'build/tmp-fx.gba',tag,L+[day(1,1,15),H(h),f'poke={G+8:x}:00',AGE,turn,'10','a','300','60','shot']+'start 150 a 150 a 120'.split()+(['right','40'] if slot==2 else [])+'a 200 shot a 200 b 60 b 100 shot'.split()+['dumpsav='+f],src); os.remove(R+'build/tmp-fx.gba'); return open(f,'rb').read()
if __name__=='__main__':
    a=make(SRC['boy'],'Proc037(1)\n','left:4',1,9)
    b=make(SRC['girl'],f'Proc03F({ST}, 2)\nProc03F({DY}, 21)\n','down:4',2,8)
    o=R+'build/puppy-test.sav'; open(o,'wb').write(b[:0x28]+a[0x28:0x4000]+b[0x4000:]); shutil.copy(R+'build/fomt-plus.gba',R+'build/puppy-test.gba')
