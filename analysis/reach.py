"""In the built game: can any script a girl runs start a bachelorette's heart event or wedding?"""
import sys,struct; R='/var/home/Seth/Projects/fomt-plus/'; sys.path[:0]=[R+'mod']
import romance,girl_text,translate,build
d=open(R+'build/fomt-plus.gba','rb').read(); N=build.NEW_TABLE-0x8000000; a=build.GIRL_SCRIPTS-0x8000000
tab=[struct.unpack_from('<I',d,N+4*i)[0] for i in range(romance.FIRST_NEW+len(romance.NEW))]; swap={}
while struct.unpack_from('<I',d,a)[0]: k,v=struct.unpack_from('<II',d,a); swap[k]=v; a+=8
ev={16,20,24,29,34,36,37,38,39,44,46,49,51,52,55,57,59,61,62,64,66,69,72,76,78}
for who,sw in (('girl',swap),('boy',{})):
    bad=[];n=0
    for i,p in enumerate(tab):
        q=sw.get(p,p)-0x8000000
        if i in ev or d[q:q+4]!=b'RIFF': continue
        c=dict(girl_text.chunks(d,q))[b'CODE'][4:]; pc=0; last=None; n+=1
        while pc<len(c):
            op=c[pc]; z=translate.SIZE.get(op,0); arg=int.from_bytes(c[pc+1:pc+1+z],'little')
            if op==0x21 and arg==0x37 and last in ev: bad.append((i,last))
            last=arg if op in(0x17,0x22,0x23) else None; pc+=1+z
    print(who,'scripts',n,'leading to one:',bad)
# every scene written for the girl must be started by something she runs (or by the game's code)
