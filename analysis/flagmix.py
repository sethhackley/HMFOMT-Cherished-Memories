"""Scripts she shares with the boy that read a heart event flag, with what that flag means in her game."""
import sys; sys.path.insert(0,'analysis')
from exits import *
back={}
for m,f in romance.FLAG.items():
    if 70<=m<=120 or m in range(378,402): back.setdefault(f,[]).append(m)
openers,_=A; closed=set(A[1])
scene={romance.FLAG.get(m) for m in openers if m in closed}
get=T['Func03E']; own=set(sw.values()); rows={}
done={1025,993,797,798,982}
for f in range(1328):
    p=struct.unpack_from('<I',us,0xBF0000+4*f)[0]
    if p in sw or f in done: continue
    p-=0x08000000
    if not 0<=p<len(us) or us[p:p+4]!=b'RIFF': continue
    code=dict(girl_text.chunks(us,p))[b'CODE'][4:]; pc=0; last=None; fl=set()
    while pc<len(code):
        op=code[pc]; s=t.SIZE.get(op,0); a=int.from_bytes(code[pc+1:pc+1+s],'little')
        if op==0x21 and a==get and last is not None and 70<=last<=118: fl.add(last)
        last=a if op in (0x17,0x22,0x23) else None; pc+=1+s
    if fl: rows.setdefault(tuple(sorted(fl)),[]).append(f)
for fl,ids in rows.items(): print(ids,'\n   flags',[(x,'MF'+str(back.get(x)),'scene' if x in scene else 'PERMANENT/other') for x in fl])
