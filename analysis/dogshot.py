"""Where the dog is in each test save: step outside and look round the house."""
from tv444b import *
from PIL import Image
o=Image.new('RGB',(1440,320)); EXIT={'fixes':'right:22 10 down:44 10 left:20 10 down:60 250'}
for k,(f,s) in enumerate((('fixes',1),('fixes',2),('baby',1),('baby',2),('child',1),('child',2),('boy-baby',1),('boy-baby',2))):
    tag=f'DG{k}_'
    trace(tag,R+f'build/{f}-test.sav','600 start 120 start 120'.split()+(['left','40'] if s==1 else [])+'a 120 a 480'.split()+(EXIT.get(f,'down:60 10 left:26 10 down:40 200 left:10 down:60 250')).split()+['W','shot'],R+'build/fomt-plus.gba')
    o.paste(Image.open(sorted(glob.glob(A+f'shots/{tag}*'))[-1]).convert('RGB').resize((360,160)),(k%4*360,k//4*160))
o.save(A+'shots/kai.png')
