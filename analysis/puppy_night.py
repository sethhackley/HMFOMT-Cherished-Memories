"""The puppy after a night's sleep, at both homes, and a real talk with A."""
import sys; sys.argv=['x']; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/analysis')
from puppy_rooms import *
for q in glob.glob(A+'shots/PT*'): os.remove(q)
for k,(c,l,x,y) in enumerate(((1,41,100,124),(2,14,152,130))):
    tmp=R+'build/tmp-pn.sav'; shutil.copy(A+f'saves/pup_c{c}.sav',tmp); r=R+'build/tmp-pn.gba'
    rom('pn',{i:f'if Func03E(2) == 15\n{{\n{SLEEP}}}\nelse\n{{\n{warp(l,x,y,1)}}}\n' for i in t})
    play(r,f'PT{k}_',L+'down:4 10 a 900 b 150 b 150 b 150 shot'.split()+[H(8)]+'left:4 10 a 400 shot 100 shot 100 shot 100 shot 100 shot'.split()+['mem=2000000:'+A+'q.bin'],tmp); d=open(A+'q.bin','rb').read(); os.remove(A+'q.bin'); print('>>',c,d[G+16:G+19].hex(),d[D+0x2E:D+0x30].hex())
tag='PT2_'; tmp=R+'build/tmp-pn.sav'; shutil.copy(A+'saves/pup_c2.sav',tmp)
rom('pn',{i:'Proc083(16)\n'+warp(14,176,78,1) for i in t})
play(r,tag,L+[f'poke={G+0x12:x}:{8:02x}{0x28>>3:02x}','down:4','10','a','300']+'a 20 shot a 130 shot a 130 shot a 130 shot a 130 shot a 130 shot'.split(),tmp)
os.remove(tmp); os.remove(r); sheet('PT','kai.png',6)
