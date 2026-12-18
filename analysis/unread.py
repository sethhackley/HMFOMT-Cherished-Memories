import sys,struct,os,glob; R='/var/home/Seth/Projects/fomt-plus/'; sys.path[:0]=[R+'mod']
import girl_text,translate,romance,difflib
f=open(R+'roms/fomt.gba','rb').read(); o=open(R+'roms/mfomt.gba','rb').read()
over={a for a,_ in romance.M['overlay']}; inv={v:k for k,v in romance.M['script'].items()}
def ops(d,t,i,names,own):
    p=struct.unpack_from('<I',d,t+4*i)[0]-0x8000000
    c=dict(girl_text.chunks(d,p)) if own is None else own; C=c[b'CODE'][4:]; pc=0; out=[]
    while pc<len(C):
        op=C[pc]; z=translate.SIZE.get(op,0); a=int.from_bytes(C[pc+1:pc+1+z],'little')
        out.append(names[a][0] if op==0x21 else ('%02x'%op)+('' if 0x18<=op<=0x1e or not z else f'({a})')); pc+=1+z
    return out,c
FN=translate.lib('fomt')
for i in range(1328):
    p=struct.unpack_from('<I',f,0xF89D4+4*i)[0]-0x8000000
    if not 0<p<len(f) or f[p:p+4]!=b'RIFF' or os.path.exists(R+f'analysis/scripts/fomt/{i:04d}.mary'): continue
    m=inv.get(i)
    if m is None: print(i,'no MF counterpart',i in over); continue
    a,_=ops(f,0xF89D4,i,FN,None)
    try: h=dict(girl_text.chunks(romance.her_script(o,m),0)); b,_=ops(None,0,0,FN,h) if 0 else (ops(f,0xF89D4,i,FN,h)[0],0)
    except AssertionError as e: print(i,m,'translate gap',str(e)[:200],'overlaid',i in over); continue
    if a!=b:
        s=difflib.SequenceMatcher(None,a,b,autojunk=False); print(i,m,'overlaid' if i in over else 'NOT OVERLAID',[(' '.join(a[x:y])[:300],' '.join(b[u:v])[:300]) for t,x,y,u,v in s.get_opcodes() if t!='equal'][:8])
    else: print(i,m,'same code')
