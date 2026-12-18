import sys; sys.argv=['x','x']
from cel18 import *
import glob,shutil
from PIL import Image
shutil.copy(R+'build/fomt-plus.sav',A+'live_copy.sav')
for tag,src,k,s in (('CZ1_',R+'build/basement-test.sav','left:3 40','shot up:20 10 a 100 shot a 100 '+'down 10 '*5+'shot a 60 a 60 a 100 shot'),):
    for q in glob.glob(A+f'shots/{tag}*'): os.remove(q)
    rom(tag,{}); play(R+f'build/tmp-{tag}.gba',tag,('600 start 120 start 120 '+(''+k+' a 120 ' if k else 'a 120 ')+'a 480 '+s+f' mem=2000000:{A}z').split(),src); os.remove(R+f'build/tmp-{tag}.gba')
    d=open(A+'z','rb').read(); os.remove(A+'z'); print(tag,info(d))
os.remove(A+'live_copy.sav')
fs=sorted(glob.glob(A+'shots/CZ*.png')); o=Image.new('RGB',(960,160*((len(fs)+3)//4)))
for i,f in enumerate(fs): o.paste(Image.open(f),(i%4*240,i//4*160))
o.save(A+'shots/kai.png')
