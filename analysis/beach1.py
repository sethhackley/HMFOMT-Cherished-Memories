import sys; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/analysis')
from visitors import *
run_=lambda n,s,t,st: print(t, subprocess.run([sys.executable,R+'tools/emu.py',R+'build/tmp-'+n+'.gba',s,R+'analysis/shots/'+t]+st,capture_output=True,text=True,timeout=170).returncode)
def go(l,x,y,f,pre=''): return pre+f'Proc034(2, 1)\nProc016({l}, {x}, {y})\nSetEntityPosition(0, {x}, {y}, {f})\nProc035(2, 1)\n'
if __name__=='__main__':
    rom('b0',347,go(1,200,200,0)); rom('b1',347,go(1,200,200,0,'Proc0C8()\n'))
    for n in('b0','b1'):
        for i,k in enumerate(('left:1','left:150','right:200','up:150','down:150')): run_(n,Y3,f'j{n}{i}_',WALK+['a','300',k,'20','shot'])
