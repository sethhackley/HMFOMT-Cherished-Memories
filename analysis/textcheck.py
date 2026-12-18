"""Every line of the finished game: none of the old slips (mod/typos.py) and no Japanese may be left."""
import sys,struct,re; R='/var/home/Seth/Projects/fomt-plus/'; sys.path.insert(0,R+'mod'); import girl_text,typos
d=open(R+'build/fomt-plus.gba','rb').read(); u=lambda a:struct.unpack_from('<I',d,a)[0]
NT=0xBF0000; heads=[(f'b{i}',u(NT+4*i)) for i in range(1,1440)]
at=int(re.search(r'GIRL_SCRIPTS\b.*?= *(0x\w+)',open(R+'mod/build.py').read())[1],16) if 0 else 0xAA0000
while u(at): heads.append((f'g{next((i for i in range(1440) if u(NT+4*i)==u(at)),-1)}',u(at+4))); at+=8
olds=[(w,typos.decode(o)) for w,o,n in typos.FIXES if o[0]!='#' and (len(o)>14 or not w and len(o)>7)]
left={}; jp=[]; n=0
for h,p in heads:
    p-=0x8000000
    if not 0<p<len(d) or d[p:p+4]!=b'RIFF': continue
    c=dict(girl_text.chunks(d,p)); n+=1
    for k,t in enumerate(girl_text.strings(c[b'STR ']) if b'STR ' in c else []):
        t=t.decode('latin1')
        if typos.foreign(t): jp.append((h,k,t.encode('latin1').decode('cp932','replace')[:40]))
        for w,o in olds:
            if o in t and o+'.' not in t and o+'?' not in t and o+'!' not in t: left.setdefault((w,o),[]).append(f'{h}.{k}')
print(n,'scripts; old text left:',left); print('Japanese left',jp)
