"""Scenes that run until the player leaves (Proc0F2) set a flag to 1; a script on the way out must release everyone (Proc0F3) and set it to 2.
Lists each such flag and who closes it: More Friends, the boy's game, hers."""
import sys, struct, pathlib; R=pathlib.Path(__file__).resolve().parent.parent; sys.path.insert(0,str(R/'mod'))
import translate as t, girl_text, romance
def scan(rom,table,n,f2,f3,setf,swap={}):
    opens,closes={},{}
    for i in range(n):
        p=struct.unpack_from('<I',rom,table+4*i)[0]; p=swap.get(p,p)-0x08000000
        if not 0<=p<len(rom)-4 or rom[p:p+4]!=b'RIFF': continue
        code=dict(girl_text.chunks(rom,p))[b'CODE'][4:]; pc=0; st=[]; sets=[]; has=set()
        while pc<len(code):
            op=code[pc]; s=t.SIZE.get(op,0); a=int.from_bytes(code[pc+1:pc+1+s],'little')
            if op in (0x17,0x22,0x23): st.append(a)
            elif op==0x21:
                if a==setf and len(st)>1: sets.append((st[-2],st[-1]))
                if a in (f2,f3): has.add(a)
                st=[]
            else: st=[]
            pc+=1+s
        if f2 in has:
            for f,v in sets:
                if v==1: opens.setdefault(f,set()).add(i)
        if f3 in has:
            for f,v in sets:
                if v==2: closes.setdefault(f,set()).add(i)
    return opens,closes
cmd=lambda n:[k for k,v in t.MF.items() if v[0]==n][0]
mf=(R/'roms/mfomt.gba').read_bytes(); us=(R/'build/fomt-plus.gba').read_bytes()
sw={}; at=0xAA0000
while struct.unpack_from('<I',us,at)[0]: sw.update([struct.unpack_from('<II',us,at)]); at+=8
n=romance.FIRST_NEW+len(romance.NEW); T=t.FO
A=scan(mf,t.MF_TABLE,1420,cmd('Proc0F2'),cmd('Proc0F3'),cmd('Proc03F')); B=scan(us,0xBF0000,n,T['Proc0F2'],T['Proc0F3'],T['Proc03F']); C=scan(us,0xBF0000,n,T['Proc0F2'],T['Proc0F3'],T['Proc03F'],sw)
if __name__=='__main__':
    for f in sorted(A[0]):
        g=romance.FLAG.get(f,f if f<56 else None); want={romance.SCRIPT.get(i,('mf',i)) for i in A[1].get(f,())}; have=C[1].get(g,set())
        print('MF flag',f,'ours',g,'opened by MF',sorted(A[0][f]),'| closed MF->ours',sorted(want,key=str),'| hers',sorted(have),'' if have>=want else '   <<<<<< MISSING '+str(sorted(want-have,key=str)))
