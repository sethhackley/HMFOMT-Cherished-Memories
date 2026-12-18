"""Scripts she shares with the boy, compared command by command with More Friends' (texts ignored)."""
import sys; sys.path.insert(0,'analysis')
from exits import *
import difflib
inv={v:k for k,v in T.items()}; back={v:k for k,v in romance.SCRIPT.items()}
def dis(rom,p):
    c=dict(girl_text.chunks(rom,p)); code=c[b'CODE'][4:]; pc=0; o=[]; st=[]
    while pc<len(code):
        op=code[pc]; s=t.SIZE.get(op,0); x=int.from_bytes(code[pc+1:pc+1+s],'little')
        if op==0x21:
            n=inv.get(x,str(x)); o.append(n+('' if n=='TalkMessage' else str(st))); st=[]
        elif op in (0x17,0x22,0x23): st.append(x)
        elif op in (0x12,0x15,0x16) or 0x18<=op<=0x1e: pass
        else: st.append(f'{op:x}')
        pc+=1+s
    return o
done={1025,993,797,798,982}
for f in range(1328):
    p=struct.unpack_from('<I',us,0xBF0000+4*f)[0]
    if p in sw or f in done or f not in back: continue
    try: h=romance.her_script(mf,back[f])
    except Exception as e: print(f'## {f} MF{back[f]} cannot translate: {str(e)[:150]}'); continue
    if us[p-0x08000000:p-0x08000000+4]!=b'RIFF': continue
    d=[l for l in difflib.unified_diff(dis(us,p-0x08000000),dis(h,0),lineterm='',n=0) if not l.startswith(('---','+++','@@'))]
    d=[l for l in d if l[1:]!='TalkMessage']
    if d: print(f'## {f} MF{back[f]} {len(d)} lines:',' | '.join(d)[:420])
