"""Print the engine handler of a named script function: handler.py Func127 ..."""
import re,sys
L=open('/var/home/Seth/Projects/fomt-plus/fomt/asm/code_0803EE94.s').read().split('\n')
st=[i for i,l in enumerate(L) if l.startswith('func_0803F8DC:')][0]; lab={}
for l in L[st:st+1200]:
    m=re.match(r'\s*\.4byte (\.L\w+) @ case (\d+)',l)
    if m: lab.setdefault(int(m[2]),m[1])
lib={m[2]:int(m[1],16) for m in re.finditer(r'(?:func|proc) (0x[0-9A-F]+) (\w+)',open('/var/home/Seth/Projects/fomt-plus/tools/mary/goodies/lib_fomt.txt').read())}
for n in sys.argv[1:]:
    i=next(k for k,l in enumerate(L) if l.startswith(lab[lib[n]]+':')); print('==',n,hex(lib[n]),'line',i+1); print('\n'.join(x for x in L[i:i+45] if x.strip()))
