"""A husband's line for one day only: is it gone the next morning?"""
import sys; sys.argv=['x','Rick']
from family import *
import her
n='Kai'; s=f"Proc08C(26, {romance.SCRIPT[675]})\nProc08C(35, {romance.SCRIPT[674]})\n"+SLEEP
real=open
o=Image.new('RGB',(1920,330)) if 'Image' in globals() else None
from PIL import Image
o=Image.new('RGB',(1680,330))
for k,base in enumerate(('kai-house-test','fomt-plus')):
    tag=f'Z{k}_'
    for x in glob.glob(A+f'shots/{tag}*'): os.remove(x)
    src=R+'build/fomt-plus.gba'; keep=R+'build/tmp-keep.gba'
    her_open=lambda p,*a,**k2: real(R+f'build/{base}.gba' if str(p).endswith('build/fomt-plus.gba') else p,*a,**k2)
    her.open=her_open
    rom(tag,{i:s for i in t}); r=R+f'build/tmp-{tag}.gba'
    play(r,tag,L+[day(2,2,10),H(20),'a','400']+['300']+'a 150 shot'.split()*7,sav(n,'crawl')); os.remove(r)
    for j,f in enumerate(sorted(glob.glob(A+f'shots/{tag}*'))[:7]): o.paste(Image.open(f).convert('RGB').resize((240,160)),(j*240,k*165))
o.save(A+'shots/kai.png')
