from st8 import *
import family
S_='if Func03E(1) == 3\n{\n'+at(2,792,196,0)+'}\nelse\n{\n'+family.SLEEP+'}\n'
base=43*4+0
def w(i,t,age=0): return obj(i,t,1,age).replace(':',':').replace(obj(i,t,1,age).split(':')[1],(int.from_bytes(bytes.fromhex(obj(i,t,1,age).split(':')[1]),'little')|3).to_bytes(3,'little').hex())
row=[]
for r in (2,4):
    for k,(t,a) in enumerate(((0x16,31),(0x16,31),(0x18,0),(0x18,0),(0x1A,0),(0x1A,0),(0x16,0),(0x17,0),(0x19,0))): row.append(w(43*r+27+k,t,a))
run('WN_',BOY,S_,['left:8','20',day(1,2,30),H(8)],['300']+'a 150 '.split()*12+['600']+[x.replace(':000000',':030000') for x in clear]+row+[H(10),'a','200','shot',f'mem=6000000:{A}vr',f'mem=5000000:{A}pr'])
import struct
try: v=open(A+'vr','rb').read(); pr=open(A+'pr','rb').read()
except Exception as e: print('EGG',e); raise SystemExit
rom=open(R+'build/fomt-plus.gba','rb').read(); van=open(R+'fomt/baserom.gba','rb').read()
import sys; sys.path.insert(0,R+'mod'); import stone_art as S; from basement_art import split
fe=S.fence(van); b=[v.find(f) for f in fe]; print('EGG fence at',[hex(x) for x in b], 'base',hex(b[0]-757*32))
base=b[0]-757*32
maps_=[]
for a in range(0,0x10000,2):
    e=struct.unpack_from('<H',v,a)[0]
    if e==0xA000|757 and struct.unpack_from('<H',v,a+2)[0]==0xA000|758: maps_.append(a)
print('EGG maps',[hex(x) for x in maps_])
a=maps_[0]
for d in (0,64): print('EGG',[hex(struct.unpack_from('<H',v,(a&~63)+((a+d+2*k)&63)+((a&~0)-(a&~0))+d if 0 else a+d+2*k)[0]) for k in range(18)])
seen=[]
for k in range(4,18,2):
    ts=[struct.unpack_from('<H',v,a+d+2*k+q)[0] for d in (0,64) for q in (0,2)]
    if ts in seen: continue
    seen.append(ts); print('EGG',[hex(t) for t in ts],[[hex(0x8000000+i) for i in [van.find(v[base+32*(t&1023):base+32*(t&1023)+32])] ] for t in ts])
    for h in (0,2):
        for y in range(8): print('EGG  ',''.join('%x'%(v[base+32*(t&1023)+4*y+x//2]>>(4*(x&1))&15) for t in ts[h:h+2] for x in range(8)).replace('0','.'))
for p in (9,10,11,12,13): print('EGG pal',p,[(i,)+tuple(split(x)) for i,x in enumerate(struct.unpack_from('<16H',pr,32*p))])
