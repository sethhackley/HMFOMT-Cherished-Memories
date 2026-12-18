"""Kai's place, night after night, from baby-test as Seth plays it: evening, each morning, and an ordinary whole day."""
import sys; sys.argv=['x','Rick']
from family import *
K=P+0x27C
def w(d,a=K): v=struct.unpack_from('<3H',d,a); return f'loc {v[0]&0x3ff} ({(v[0]>>10)|(v[1]&0x3ff)<<6},{(v[1]>>10)|(v[2]&0x3ff)<<6})'
def trace(tag,src,steps,romf=R+'build/fomt-plus.gba'):
    n=0; out=[]
    for s in steps:
        if s=='W': out+=[f'mem=2000000:{A}{tag}{n}.bin',]; n+=1
        else: out.append(s)
    tmp=R+f'build/tmp-{tag}.sav'; shutil.copy(src,tmp)
    for x in glob.glob(A+f'shots/{tag}*'): os.remove(x)
    play(romf,tag,out,tmp); os.remove(tmp)
    for i in range(n):
        f=A+f'{tag}{i}.bin'; d=open(f,'rb').read(); os.remove(f)
        b=d[G+17]; print('>>',tag,i,'year',d[G+16],'season',b&3,'day',(b>>2)+1,'%02d:%02d'%(d[G+18]&31,d[G+19]&63),'weather',d[G+8],'Kai',w(d),'raw',d[K:K+20].hex())
if __name__=='__main__':
    LD='600 start 120 start 120'.split()
    rom('wk',{i:SLEEP for i in t}); Z=R+'build/tmp-wk.gba'
    night='a 400'.split()+'a 130'.split()*22+'b 100 W shot'.split()
    trace('K1_',R+'build/baby-test.sav',LD+'left 40 a 120 a 480 W shot'.split()+night*5,Z); sheet('K1_','kai.png',6)
    os.remove(Z)
