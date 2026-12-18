# nights: pairs multiply, singles do not, the pond fills up to 100 and stays
from fp3 import *
import sys
N=12
def nights(tag,f,pre=[],n=N):
    one='a 120 a 60 a 60 b 200 b 60 b 60'.split()
    # the test script sleeps when the farmer looks at his table; each morning the next night begins the same way
    steps=f[:]
    for k in range(n): steps+=[f'mem=2000000:{A}m{k}']+['a','400','b','60','b','60','b','60']+(['shot'] if k%4==0 else [])
    d=run(tag,SAV,SLEEP,NONE+pre+[H(20)],['300']+steps); log=[]
    for k in range(n):
        r=open(A+f'm{k}','rb').read(); os.remove(A+f'm{k}'); log.append((r[G+16]>>2 if 0 else r[G+16:G+18].hex(),*pond(r)[0]))
    return log,(d[G+16:G+18].hex(),*pond(d)[0])
if __name__=='__main__':
    for tag,f in (('NA_',fish(2,1,0)),('NB_',fish(30,30,39)),('NC_',fish(10,1,2))): print('EGG',tag,*nights(tag,f))
    film(['NA_'],3)
