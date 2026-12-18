from tv444b import *
from PIL import Image
o=Image.new('RGB',(1440,320)); rom('ch',{i:'Proc034(1, 1)\nProc016(12, 184, 120)\nSetEntityPosition(0, 156, 68, 3)\nProc035(1, 1)\n' for i in t})
for y,ans in enumerate((['down:4','30'],[])):
    tag=f'Y{y}_'
    trace(tag,R+'build/fixes-test.sav','600 start 120 start 120 left 40 a 120 a 480 down:4 10 a 400 right:40 20 shot a 200 shot a 120 shot'.split()+ans+'shot a 200 shot a 200 shot'.split(),R+'build/tmp-ch.gba')
    for x,f in enumerate(sorted(glob.glob(A+f'shots/{tag}*'))[:6]): o.paste(Image.open(f).convert('RGB'),(x*240,y*160))
o.save(A+'shots/kai.png')
