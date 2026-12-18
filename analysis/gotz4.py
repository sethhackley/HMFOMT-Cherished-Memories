import sys; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/analysis')
from beach6 import *
g=0x4E0C; B=g+0x1F64+0x14
SL='Proc034(2, 1)\nProc05C(50, -5)\nProc038(988)\n'
rom('z',347,SL)
def state(st,t,sav=Y3,n='z'):
    f=R+'analysis/v.bin'; run_(n,sav,t,st+['dumpram='+f,'shot']); d=open(f,'rb').read()
    return dict(date=(d[g+16],d[g+17]&3,(d[g+17]>>2)+1),weather=d[g+8],gotz=hex(d[B]),flag=d[B+1]&1,loc=int.from_bytes(d[g+0x1F64:g+0x1F68],'little')&1023,owned=d[g]>>2&1)
if __name__=='__main__':
    print(state(WALK+[day(3,1,2),f'poke={B:x}:be','a','900'],'xa_'))
