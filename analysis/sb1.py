"""Special bachelors, test 1: Won's proposal (girl, love 60000, the feather), then his engagement flags."""
from hus3 import *
import special
F=romance.FLAG
SAVE='start 120 a 150 a 120 a 200 a 200'.split()
STORE=lambda i: G+0x9DC+4*i+3
MAGIC=[f'poke={STORE(special.MAGIC_AT+j):x}:{b:02x}' for j,b in enumerate(b'SPCL')]+[f'poke={STORE(i):x}:00' for i in range(special.FIRST,special.MAGIC_AT)]
def flags(**vals):
    by={}
    for m,v in vals.items():
        k=special.FLAGS.index(int(m[1:])); a=STORE(special.FIRST+k//4); by[a]=by.get(a,0)|v<<2*(k%4)
    return [f'poke={a:x}:{v:02x}' for a,v in by.items()]
def love(k,v): a=STORE(special.RECORD_AT+special.RECORD*k); return [f'poke={a:x}:{v&255:02x}',f'poke={a+4:x}:{v>>8:02x}']
if __name__=='__main__':
    for x in __import__('glob').glob(R+'analysis/shots/S1_*'): os.remove(x)
    s=f'Proc03F({F[25]}, 1)\n'+warp(13,191,121,0)
    r=rom('s1',{347:s})
    d=ram(LOAD+love(0,60000)+flags(f703=1,f706=1)+[H(10),f'poke={G+0x1C34:x}:4b01']+CLOCK+['200','shot','down:2','40','b:8','60','shot']+'a 110 shot'.split()*10+'300 shot'.split()+SAVE+['dumpsav='+R+'analysis/sb1.sav'],r,'S1_',R+'analysis/sbgirl.sav')
    sheet('S1_','sb1.png',6)
    k=special.FLAGS.index
    print('won love', d[STORE(special.RECORD_AT)]|d[STORE(special.RECORD_AT+1)]<<8, 'engaged', d[STORE(special.FIRST+k(389)//4)]>>(2*(k(389)%4))&3)
