"""lines.py GAME SCRIPT... : a script's texts from the original ROMs, one a line ( / = new line, | = new page)."""
import sys,struct; sys.path.insert(0,'/var/home/Seth/Projects/fomt-plus/mod')
import girl_text,translate
R='/var/home/Seth/Projects/fomt-plus/'; T={'fomt':0xF89D4,'mfomt':translate.MF_TABLE}; D={g:open(R+f'roms/{g}.gba','rb').read() for g in T}
def texts(g,n,d=None):
    d=d or D[g]; at=struct.unpack_from('<I',d,T[g]+4*n)[0]-0x8000000
    if not 0<=at<len(d) or d[at:at+4]!=b'RIFF': return []
    c=dict(girl_text.chunks(d,at)); return [t.decode('latin1') for t in girl_text.strings(c[b'STR '])] if b'STR ' in c else []
def flat(t): return t.replace('\x05\x0c',' | ').replace('\x05\r\n',' ~ ').replace('\r\n',' / ').replace('\x05','').replace('\xff)','NAME').replace('\xff*','BABY').replace('\xff','<>')
if __name__=='__main__':
    for n in map(int,sys.argv[2:]):
        print(f'=== {sys.argv[1]} {n}')
        for k,t in enumerate(texts(sys.argv[1],n)): print(k,flat(t))
