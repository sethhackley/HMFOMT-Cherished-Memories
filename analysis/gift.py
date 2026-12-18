import sys; sys.argv=['x','Rick']
from flow import *
L2={'Rick':(11,72,96,1,'Rick',21),'Cliff':(23,272,88,1,'Cliff',21),'Popuri':(10,184,104,2,'Kai',21),'Ann':(22,151,96,2,'Cliff',21)}
for n,(l,x,y,f,m,it) in L2.items():
    clear=[F[k] for k in (79,80,89,90,99,100,108,109,118,119,124,125,126,127,133,134,141,142,149,150,157,158) if k in F]
    rom('ld',{347:''.join(f'Proc03F({q}, 0)\n' for q in clear)+f'Proc048({it})\n'+warp(l,x,y,f,'Proc0C8()\n')})
    o=R+'analysis/ew0.bin'
    play(R+'build/tmp-ld.gba',f'K{n}_',LOAD+married('none')+[f'poke={P+REC[m]+20:x}:1027',f'poke={G+0x1C34:x}:0000',day(3,1,1),H(10)]+CLOCK+'200 shot a 90 shot a 60 shot a 60 shot a 60 shot a 60 shot'.split()+['mem=2000000:'+o],FY)
    d=open(o,'rb').read(); print('>>',n,'love of',m,int.from_bytes(d[P+REC[m]+20:P+REC[m]+22],'little'))
sheet('K','kai.png',6)
