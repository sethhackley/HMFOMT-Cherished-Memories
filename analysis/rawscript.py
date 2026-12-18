"""rawscript.py ID [start end | grep TEXT]: opcode listing of a vanilla script with its strings"""
import io,contextlib,re,struct,sys
R='/var/home/Seth/Projects/fomt-plus/'
ns={'__name__':'h'}; exec(compile(open(R+'tools/mary/goodies/script_dump.py').read(),'sd','exec'),ns); N=ns['OPCODE_NAME_TABLE']
lib={int(m[1],16):m[2] for m in re.finditer(r'(?:func|proc) (0x[0-9A-F]+) (\w+)',open(R+'tools/mary/goodies/lib_fomt.txt').read())}
def load(i,rom='fomt',tab=0xF89D4):
    d=open(R+f'roms/{rom}.gba','rb').read()
    o=struct.unpack_from('<I',d,tab+4*i)[0]-0x8000000; n=struct.unpack_from('<I',d,o+4)[0]; b=d[o+12:o+8+n]; p=0; ch={}
    while p<len(b)-8: t=b[p:p+4]; l=struct.unpack_from('<I',b,p+4)[0]; ch[t]=b[p+8:p+8+l]; p+=8+((l+3)&~3)
    s=ch.get(b'STR ',b''); st=[]
    if s:
        c=struct.unpack_from('<I',s,0)[0]; base=4+4*c
        for k in range(c): a=struct.unpack_from('<I',s,4+4*k)[0]; st.append(s[base+a:s.index(0,base+a)].decode('latin-1'))
    with contextlib.redirect_stdout(io.StringIO()): ins=ns['decode_code_chunk'](ch[b'CODE'])
    return sorted(ins.items()),st
def fmt(L): return ' | '.join(f"{pc}:{N.get(op,op)} {lib.get(a[0],a[0]) if a and op==0x21 else (a[0] if a else '')}" for pc,(op,a) in L)
if __name__=='__main__':
    L,st=load(int(sys.argv[1]))
    if sys.argv[2]=='grep':
        for i,s in enumerate(st):
            if re.search(sys.argv[3],s): print(i,repr(s))
    else: print(fmt([x for x in L if int(sys.argv[2])<=x[0]<int(sys.argv[3])]))
