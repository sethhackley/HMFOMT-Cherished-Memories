from flow import *
import girl_text,struct
d=bytearray(open(R+'build/tmp-fl.gba','rb').read()); f=open(R+'roms/fomt.gba','rb').read()
want=dict(girl_text.chunks(romance.her_script(open(R+'roms/mfomt.gba','rb').read(),1061),0))[b'CODE']
at=d.find(want); print(hex(at), d.count(want)); C=at+4
say=lambda k,to: bytes([0x23,k,0x21,0x21,0,0,0,0x18])+struct.pack('<I',to)
for i,(a,to) in enumerate(((0x1c5c,0x49d0),(0x1c66,0x49d0),(0x1c70,0x49d0),(0x1ed0,0x49d0),(0x1f07,0x49d0),(0x1cd,0x49d0))):
    e=bytearray(d); b=say(0x20,to); e[C+a:C+a+len(b)]=b; p=R+'build/tmp-pr.gba'; open(p,'wb').write(e)
    base=LOAD+married('none')+[f'poke={P+REC["Rick"]+20:x}:60ea',f'poke={G+0x1C34:x}:4b01',day(3,1,1),H(10)]+CLOCK+['200']
    play(p,f'K{i}_',base+['b:4']+'60 shot 100 shot'.split(),FY)
sheet('K','kai.png',6)
