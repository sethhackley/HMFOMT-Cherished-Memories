"""Which of the girl's new scenes does nothing start in her game? And for shared scripts: what does More Friends' version start that ours does not?"""
import sys,struct; R='/var/home/Seth/Projects/fomt-plus/'; sys.path[:0]=[R+'mod']
import romance,girl_text,translate
N,GS=0xBF0000,0xAA0000
d=open(R+'build/fomt-plus.gba','rb').read(); o=open(R+'roms/mfomt.gba','rb').read()
tab=[struct.unpack_from('<I',d,N+4*i)[0] for i in range(romance.FIRST_NEW+len(romance.NEW))]; swap={}; a=GS
while struct.unpack_from('<I',d,a)[0]: k,v=struct.unpack_from('<II',d,a); swap[k]=v; a+=8
def starts(rom,q,call,other=None):
    if rom[q:q+4]!=b'RIFF': return []
    c=dict(girl_text.chunks(rom,q))[b'CODE'][4:]; pc=0; last=None; out=[]; prev=None
    while pc<len(c):
        op=c[pc]; z=translate.SIZE.get(op,0); g=int.from_bytes(c[pc+1:pc+1+z],'little')
        if op==0x21 and g==call: out.append(last)
        if op==0x21 and g==other: out.append(last)
        last=g if op in(0x17,0x22,0x23) else None; pc+=1+z
    return out
inv={v:k for k,v in romance.SCRIPT.items()}
FL={v[0]:k for k,v in translate.lib('fomt').items()}; ML={v[0]:k for k,v in translate.MF.items()}
got={}
for i,p in enumerate(tab):
    for t in starts(d,swap.get(p,p)-0x8000000,FL['Proc038'],FL['Proc08C']): got.setdefault(t,[]).append(i)
mgot={}
for m in range(1411):
    q=struct.unpack_from('<I',o,translate.MF_TABLE+4*m)[0]-0x8000000
    if 0<q<len(o):
        for t in starts(o,q,ML['Proc038'],ML['Proc08C']): mgot.setdefault(t,[]).append(m)
print('new scenes nothing starts:')
for i in range(romance.FIRST_NEW,len(tab)):
    if i not in got: print('  ',i,'MF',inv.get(i),'started in MF by',mgot.get(inv.get(i)),'->ours',[romance.SCRIPT.get(x) for x in mgot.get(inv.get(i),[])])
if __name__=='__main__':
    print('differences in what is started:')
    for i,p in enumerate(tab[:romance.FIRST_NEW]):
        m=inv.get(i)
        if m is None: continue
        q=struct.unpack_from('<I',o,translate.MF_TABLE+4*m)[0]-0x8000000
        if not 0<q<len(o): continue
        mine=set(starts(d,swap.get(p,p)-0x8000000,FL['Proc038'])); his={romance.SCRIPT.get(x,('MF',x)) for x in starts(o,q,ML['Proc038'])}
        if mine!=his: print('  ',i,'MF',m,'hers' if p in swap else 'shared','only ours',mine-his,'only MF',his-mine)
