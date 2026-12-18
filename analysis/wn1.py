from st8 import *
import family
S_='if Func03E(1) == 3\n{\n'+at(2,792,196,0)+'}\nelse\n{\n'+family.SLEEP+'}\n'
base=43*4+0
def w(i,t,age=0): return obj(i,t,1,age).replace(':',':').replace(obj(i,t,1,age).split(':')[1],(int.from_bytes(bytes.fromhex(obj(i,t,1,age).split(':')[1]),'little')|3).to_bytes(3,'little').hex())
row=[]
for r in (2,4):
    for k,(t,a) in enumerate(((0x16,31),(0x16,31),(0x18,0),(0x18,0),(0x1A,0),(0x1A,0),(0x16,0),(0x17,0),(0x19,0))): row.append(w(43*r+27+k,t,a))
run('WN_',BOY,S_,['left:8','20',day(1,2,30),H(8)],['300']+'a 150 '.split()*12+['600']+[x.replace(':000000',':030000') for x in clear]+row+[H(10),'a','200','shot'])
film(('WN_',),1)
from PIL import Image
im=Image.open(R+'analysis/shots/kai.png'); im.resize((im.width*5,im.height*5),0).save(R+'analysis/shots/kai.png')
