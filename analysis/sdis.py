"""Disassembles a script the decompiler refuses: sdis.py SCRIPT [from [to]]"""
import sys,struct; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/mod'); import girl_text as g, re
F=open('/var/home/Seth/Projects/fomt-plus/roms/fomt.gba','rb').read()
SIZE={0x13:4,0x14:4,0x17:4,0x22:2,0x23:1,0x18:4,0x19:4,0x1A:4,0x1B:4,0x1C:4,0x1D:4,0x1E:4,0x21:4,0x24:4}
N={0x18:'jmp',0x19:'jlt',0x1a:'jle',0x1b:'jeq',0x1c:'jne',0x1d:'jge',0x1e:'jgt',0x21:'call',0x24:'switch',0x17:'push',0x22:'push',0x23:'push',0x13:'var',0x14:'setvar',0x12:'cmp',0xd:'and',0xe:'or'}
s=int(sys.argv[1]); p=dict(g.chunks(F,struct.unpack_from('<I',F,0xF89D4+4*s)[0]-0x8000000)); c=p[b'CODE'][4:] if False else p[b'CODE']
lo=int(sys.argv[2]) if len(sys.argv)>2 else 0; hi=int(sys.argv[3]) if len(sys.argv)>3 else len(c)
o=0; line=[]
while o<len(c):
    op=c[o]; n=SIZE.get(op,0); v=int.from_bytes(c[o+1:o+1+n],'little')
    t=f"{N.get(op,hex(op))}{' '+(hex(v) if op==0x21 else str(v)) if n else ''}"
    if lo<=o<=hi:
        line.append(t)
        if op in(0x21,) or 0x18<=op<=0x1e: print(o,' '.join(line)); line=[]
    o+=1+n
