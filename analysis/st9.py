import family, random
from st8 import *
from family import SLEEP
_play=family.play
def play(r,*a):
    b=bytearray(open(r,'rb').read()); 
    if 'calm' not in sys.argv: assert b[0x9cc2:0x9cc4]==bytes.fromhex('fa1e'); b[0x9cc2:0x9cc4]=bytes.fromhex('0022')
    open(r,'wb').write(b); _play(r,*a)
family.play=play
def night(tag,share,seed,soil=0,date=(1,1,5)):
    random.seed(seed); f=[random.random()<share for _ in range(1075)]
    pk=[]
    for r in range(25):      # one poke per row piece of 8 plots, keeping byte 3
        for c in range(43): pk.append(obj(43*r+c,0x16,1,31) if f[43*r+c] else f'poke={FLD+4*(43*r+c):x}:{soil:02x}0000')
    d=run(tag,SRC,SLEEP,[day(*date),H(20)]+pk,stones(77)+['300']+'a 150 '.split()*12+['600','shot'])
    lost=[i for i in range(1075) if f[i] and not(P(d,i)['t']=='0x16' and P(d,i)['st']==8 and P(d,i)['age']==31)]
    new={}
    for i in range(1075):
        if not f[i] and P(d,i)['st']: new[P(d,i)['t']]=new.get(P(d,i)['t'],0)+1
    print('EGG',tag,'share',share,'fences',sum(f),'lost',lost,'new',new,'date',d[G+16:G+19].hex(),count(d),'tries',d[FLD+4*1011+3])
if __name__=='__main__':
    for k in range(6): night(f'SN{k}_',.25,k)
    night('SN6_',1,0); night('SN7_',.6,1)
    film([f'SN{k}_' for k in range(8)],8)
