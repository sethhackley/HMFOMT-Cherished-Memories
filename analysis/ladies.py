import sys; sys.argv=['x','Rick']
from flow import *
L2={'Popuri':(10,184,104,2,'Kai'),'Mary':(24,172,131,1,'Gray'),'Karen':(16,88,104,3,'Rick'),'Elli':(20,328,240,3,'Doctor'),'Ann':(22,151,96,2,'Cliff'),'=Rick':(11,72,96,1,'Rick'),'=Cliff':(23,272,88,1,'Cliff')}
for n,(l,x,y,f,m) in L2.items():
    clear=[F[k] for k in (79,80,89,90,99,100,108,109,118,119,124,125,126,127,133,134,141,142,149,150,157,158) if k in F]
    rom('ld',{347:''.join(f'Proc03F({q}, 0)\n' for q in clear)+warp(l,x,y,f,'Proc0C8()\n')})
    for k,tool in enumerate(('4b01','0000')):
        o=R+f'analysis/ew{k}.bin'
        play(R+'build/tmp-ld.gba',f'K{n}{k}_',LOAD+married('none')+[f'poke={P+REC[m]+20:x}:1027',f'poke={G+0x1C34:x}:{tool}',day(3,1,1),H(10)]+CLOCK+['200','shot']+(['b:8'] if k==0 else ['a'])+'90 shot a 60 shot a 60 shot a 60 a 60 a 60 a 60'.split()+['mem=2000000:'+o],FY)
        d=open(o,'rb').read(); print('>>',n,('feather','talk')[k],'love of',m,int.from_bytes(d[P+REC[m]+20:P+REC[m]+22],'little'),'count',d[P+REC[m]+22]&7)
sheet('K','kai.png',8)
