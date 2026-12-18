"""Watches the puppy for minutes: does he ever move while an animation that stands still is on?"""
import sys; sys.argv=['x']; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/analysis')
from puppy_rooms import *
import re,collections
T='/home/Seth/.claude/jobs/5486d2fe/tmp/sl/'; os.makedirs(T,exist_ok=True)
nm=subprocess.run(['distrobox','enter','fomt-dev','--','arm-none-eabi-nm',R+'build/obj/husband.elf'],capture_output=True,text=True).stdout
V=int(re.search(r'(\w+) . puppy_vtable',nm)[1],16)
for c,l,x,y,w in ((1,41,56,110,0),(2,14,30,140,0),(1,41,56,110,37)):
    st=[str(w+1)]
    for b in range(100): st+=sum((['12',f'mem=2000000:{T}{b*6+i}.bin'] for i in range(6)),[])
    room('SL_','girl',l,x,y,1,st,src=A+f'saves/pup_c{c}.sav')
    seen=collections.Counter(); slid=collections.Counter(); last=None
    for i in range(600):
        f=f'{T}{i}.bin'; d=open(f,'rb').read(); os.remove(f)
        o=next(j for j in range(0,len(d)-4,4) if struct.unpack_from('<I',d,j)[0]==V)-0x14
        pos=struct.unpack_from('<hh',d,o+10)[0],struct.unpack_from('<h',d,o+14)[0]; anim=struct.unpack_from('<H',d,o+0x22)[0]; sp=struct.unpack_from('<ii',d,o+0x18)
        seen[anim]+=1
        if last and last[0]!=pos and last[1]==anim and anim not in (946,950): slid[anim]+=1
        if any(sp) and anim not in (946,950): slid['speed',anim]+=1
        last=pos,anim
    print('>>',c,'seen',dict(seen),'SLID',dict(slid))
