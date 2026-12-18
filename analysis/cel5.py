from cellar import *
ims=[]
from PIL import Image
for n,x,y in ((3,360,240),(0,264,300),(0,440,168),(3,300,160)):
    go('CF_',warp(n,x,y),EMPTY+[H(10)],['shot','right:60','30','shot','down:60','30','shot','left:60','20','shot'])
    ims.append(Image.open(A+'shots/kai.png').copy())
o=Image.new('RGB',(ims[0].width,sum(i.height for i in ims)));y=0
for i in ims: o.paste(i,(0,y)); y+=i.height
o.save(A+'shots/kai.png')
