"""Corrected townspeople's lines with a moved line or page break, shown in the real window."""
from tv444b import *
import sys; sys.path.insert(0,R+'mod'); import typos
from lines import texts
from PIL import Image
P_=[('fomt',139,17),('fomt',571,90),('fomt',1009,12),('fomt',1013,25),('fomt',1063,1),('fomt',1164,5),('mfomt',610,10),('mfomt',641,8),('mfomt',1385,1),('fomt',689,3)]
T=[typos.text(g,s,k,texts(g,s)[k]) for g,s,k in P_]; T=[t for t in T if max(t.encode('latin1'))<0x80]; print(len(T),'lines')
q=lambda t:'"'+t.replace('\\','\\\\').replace('"','\\"').replace('\r','\\r').replace('\n','\\n').replace('\x05','\\x05').replace('\x0c','\\x0c')+'"'
src=''.join(f'const MESSAGE_{i} = {q(t)}\n' for i,t in enumerate(T))+'TalkOpen()\n'+''.join(f'TalkMessage(MESSAGE_{i})\n' for i in range(len(T)))+'TalkClose()\n'
for x in glob.glob(A+'shots/W9_*'): os.remove(x)
run('W9_',A+'saves/boy_Mary_wed.sav',src,[H(9),'left:4','10'],'200 shot a 200 shot'.split()+'a 200 shot'.split()*28)
f=sorted(glob.glob(A+'shots/W9_*')); seen=[]; 
for x in f:
    i=Image.open(x).convert('RGB').crop((0,96,240,160))
    if not seen or i.tobytes()!=seen[-1].tobytes(): seen.append(i)
o=Image.new('RGB',(960,66*((len(seen)+3)//4)))
for n,i in enumerate(seen): o.paste(i,(n%4*240,n//4*66))
o.resize((o.width*3//2,o.height*3//2)).save(A+'shots/kai.png'); print(len(seen))
