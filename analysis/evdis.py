"""evdis.py GAME SCRIPT : lists an event script's bytecode (for the ones mary cannot decompile)."""
import sys,struct,re; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/mod')
import girl_text,translate
R='/var/home/Seth/Projects/fomt-plus/'
def lib(g):
    out={}
    for l in open(R+f'tools/mary/goodies/lib_{g}.txt'):
        m=re.match(r'(proc|func) (0x\w+) (\w+)',l)
        if m: out[int(m[2],16)]=m[3]
    return out
N={0:'nop',1:'equ',2:'addequ',3:'subequ',4:'mulequ',5:'divequ',6:'modequ',7:'add',8:'sub',9:'mul',10:'div',11:'mod',12:'and',13:'or',14:'inc',15:'dec',16:'neg',17:'not',18:'cmp',19:'pushm',20:'popm',21:'dup',22:'disc',23:'pushi',24:'jmp',25:'blt',26:'ble',27:'beq',28:'bne',29:'bge',30:'bgt',31:'bi',32:'end',33:'call',34:'push16',35:'push8',36:'switch'}
N[31]='jpi';N[32]='end'
def show(g,n,rom=None,T=None):
    d=open(rom or R+f'roms/{g}.gba','rb').read(); T=T or {'fomt':0xF89D4,'mfomt':translate.MF_TABLE}[g]
    at=struct.unpack_from('<I',d,T+4*n)[0]-0x8000000; L=lib(g)
    ch=girl_text.chunks(d,at)
    for name,data in ch:
        print(name,len(data))
        if name==b'CODE':
            i=4 if 0 else 0
            while i<len(data):
                op=data[i]; s=translate.SIZE.get(op,0); v=int.from_bytes(data[i+1:i+1+s],'little',signed=op in(0x22,0x23)) if s else ''
                print(f'{i:04x} {N.get(op,hex(op))} {L.get(v,hex(v)) if op==33 else v}'); i+=1+s
        if name==b'STR ':
            for k,x in enumerate(girl_text.strings(data)): print(k,x[:160])
        if name==b'JUMP': print(len(data),data[:400].hex())
if __name__=='__main__': show(sys.argv[1],int(sys.argv[2]))
