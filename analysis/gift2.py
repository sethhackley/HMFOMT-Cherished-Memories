"""Gifts from the girl to each bachelorette (and one bachelor): friendship and love before and after."""
import sys; sys.argv=['x','Rick']
from flow import *
import glob
for x in glob.glob(R+'analysis/shots/K*'): os.remove(x)
ONLY=['Mary']
L2={'Popuri':(3,10,184,104,2,'Kai'),'Mary':(12,24,172,131,1,'Gray'),'Karen':(19,16,88,104,3,'Rick'),'Elli':(21,20,328,240,3,'Doctor'),'Ann':(25,22,151,96,2,'Cliff'),'Rick':(2,11,72,96,1,'Rick')}
for n,(i,l,x,y,f,m) in L2.items():
    if len(ONLY) and n not in ONLY: continue
    clear=[F[k] for k in (79,80,89,90,99,100,108,109,118,119,124,125,126,127,133,134,141,142,149,150,157,158) if k in F]
    if n=='Mary': l,x,y,f=24,156,115,3
    rom('ld',{347:''.join(f'Proc03F({q}, 0)\n' for q in clear)+'Proc048(21)\n'+warp(l,x,y,f,'Proc0C8()\n')})
    res=[]
    for k,st in enumerate(('200 shot 360','200 a 90 shot a 60 a 60 a 60 a 60')):
        o=R+f'analysis/ew{k}.bin'
        play(R+'build/tmp-ld.gba',f'K{n}{k}_',LOAD+married('none')+[f'poke={P+REC[q]+20:x}:1027' for q in REC]+[f'poke={P+0x15c:x}:64',f'poke={G+0x1C34:x}:0000',day(3,1,9) if n=='Mary' else day(3,1,1),H(11 if n=='Mary' else 10)]+CLOCK+st.split()+['mem=2000000:'+o],FY)
        res.append(open(o,'rb').read())
    a,b=res
    print('>>',n,'all love before/after',[(int.from_bytes(a[P+o+20:P+o+22],'little'),int.from_bytes(b[P+o+20:P+o+22],'little')) for o in REC.values()])
    print('>>   changed:',[(hex(j),a[P+j],b[P+j]) for j in range(0x4E0) if a[P+j]!=b[P+j]][:12])
sheet('K','kai.png',6)
