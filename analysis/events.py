import sys; sys.argv=['x','Rick']
from flow import *
import re
from PIL import Image
W={30,39,47,58,73,29,38,46,57,72}
ids=[]
for m in range(16,80):
    if m not in romance.SCRIPT or m in W: continue
    s=open(R+f'analysis/scripts/mfomt/{m:04d}.mary',encoding='latin-1').read()
    if 'TalkMessage' in s or 'Proc038' in s: ids.append(m)
print('>>',ids); o=Image.new('RGB',(10*120,80*len(ids))); out=[]
for k,m in enumerate(ids):
    clear=[F[q] for q in (79,80,89,90,99,100,108,109,118,119,124,125,126,127,133,134,141,142,149,150,157,158) if q in F]
    rom('ev',{347:''.join(f'Proc03F({q}, 0)\n' for q in clear)+f'Proc038({romance.SCRIPT[m]})\n'})
    for x in __import__('glob').glob(R+'analysis/shots/E_*'): os.remove(x)
    play(R+'build/tmp-ev.gba','E_',LOAD+married('none')+[f'poke={P+REC[n]+20:x}:409c' for n in REC]+[day(3,1,8),H(12)]+CLOCK+'200 shot'.split()+('a 80 '*7+'shot ').split()*9+['mem=3000000:'+R+'analysis/iw.bin'],FY)
    fs=sorted(__import__('glob').glob(R+'analysis/shots/E_*'))
    for j,f in enumerate(fs[:10]): o.paste(Image.open(f).convert('RGB').resize((120,80)),(j*120,k*80))
    print('>>',k,m,romance.SCRIPT[m],len(fs))
o.crop((0,0,1200,80*(len(ids)//2+1))).save(R+'analysis/shots/ev1.png'); o.crop((0,80*(len(ids)//2+1),1200,80*len(ids))).save(R+'analysis/shots/ev2.png')
