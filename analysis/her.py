"""Helpers to test the girl's game: rom(name, {script: text or number}) patches the current build, go(...) plays it."""
import sys,struct,os; sys.path[:0]=['/var/home/Seth/Projects/fomt-plus/analysis','/var/home/Seth/Projects/fomt-plus/mod']
from newgame import *
import romance
HEAD=''.join(l for l in open(R+'analysis/scripts/fomt/0347.mary') if l.startswith('#include'))+'script %d Test\n{\n'
T=0xBF0000; G=0x4E0C; P=G+0x1CD4
FY=R+'analysis/saves/fomt.sav'
REC={'Kai':0x98,'Gray':0x154,'Rick':0x1E4,'Doctor':0x210,'Cliff':0x264}; WHO={'Rick':2,'Kai':26,'Cliff':23,'Gray':7,'Doctor':20}
LOAD='600 start 120 start 120 a 120 a 180 a 300'.split(); CLOCK='left:60 left:60 up:60 up:60 left:60 up:60 right:11 up:20 a:6'.split()
def rom(name,patch):
    d=bytearray(open(R+'build/fomt-plus.gba','rb').read()); at=0xD00000
    for sid,x in patch.items():
        if isinstance(x,int): d[T+4*sid:T+4*sid+4]=d[T+4*x:T+4*x+4]
        else:
            b=romance.compile_text(x if '#include' in x else HEAD%sid+x+'}\n'); d[at:at+len(b)]=b; struct.pack_into('<I',d,T+4*sid,0x08000000+at); at=(at+len(b)+3)&~3
    p=R+f'build/tmp-{name}.gba'; open(p,'wb').write(d); return p
def sheet(tag,name,cols=6): os.system(f'cd {R}; distrobox enter fomt-dev -- python3 analysis/grid.py {tag} {name} {cols} 240 160')
def ram(steps,r,tag,sav=FY):
    f=R+f'analysis/{tag}.bin'; play(r,tag,steps+['dumpram='+f],sav); d=open(f,'rb').read(); os.remove(f); return d
