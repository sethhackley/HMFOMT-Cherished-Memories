from cel11 import *
F=G+0x1BD8; tool=lambda i,n=1: [f'poke={F+0x5C:x}:{i:02x}{n:02x}','20']
lv=[f'poke={F+0x2c+4*k+2:x}:05' for k in range(6)]
st6=[f'poke={F+0x46:x}:ff']
c=[]
for px in range(11): c+=plot(0,px,0,1,px%5,5,9)+plot(0,px,1,1,0x14,1)+plot(0,px,2,1,0x18,8,0)
def film(tag,script,pre,steps): 
    d=run(tag,SRC,script,EMPTY+st6+lv+pre+[H(10)],steps); return d
base=real(run('CW0_',SRC,warp(3),EMPTY+[H(10)],['10']))
def out(d,n):
    r=real(d); ins=[r[43*y+x] for y in range(7) for x in range(11)]
    print(n,'outside bed changed',sum(r[i]!=base[i] for i in range(1075) if not(i%43<11 and i//43<7)),'bed plots set',sum(v!=0 for v in ins))
    for y in range(7): print('   ',' '.join('%05x'%r[43*y+x] for x in range(11)))
# mystrile hoe charged fully at the right end, facing right, then down at the bottom
d=film('CW1_',warp(0,438,200),[],tool(12)+['right:6','10','b:400','120','shot','down:60','10','b:400','120','shot']); out(d,'hoe')
d=film('CW2_',warp(0,438,200),[],tool(36)+['up:30','10','left:20','10','b','120','right:40','10','down:20','10','right:4','10','b:400','120','shot','left:6','10','b:400','120','shot']); out(d,'can')
# pick, then sickle, hammer, axe
d=film('CW3_',warp(0,288,178),c,['shot','down:6','10','a','100','shot','a','100','shot']+tool(4)+['b:300','120','shot']+tool(28)+['b:300','120','shot']+tool(20)+['b:300','120','shot']); out(d,'pick'); print(d[F+0x54:F+0x58].hex())
import glob
from PIL import Image
fs=sorted(glob.glob(A+'shots/CW[123]*.png')); o=Image.new('RGB',(960,160*((len(fs)+3)//4)))
for i,f in enumerate(fs): o.paste(Image.open(f),(i%4*240,i//4*160))
o.save(A+'shots/kai.png')
