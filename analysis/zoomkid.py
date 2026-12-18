from PIL import Image
import glob
A='/var/home/Seth/Projects/fomt-plus/analysis/shots/'
f=sorted(glob.glob(A+'KG_*'))
B=[(8,(110,40,150,80)),(19,(50,30,180,115)),(20,(50,30,180,115)),(22,(50,30,180,115)),(23,(50,30,180,115)),(24,(50,30,180,115)),(25,(100,60,140,100))]
s=Image.new('RGB',(4*480,2*400))
for i,(k,b) in enumerate(B):
    im=Image.open(f[k]).convert('RGB').crop(b); z=min(470//im.width,390//im.height); s.paste(im.resize((im.width*z,im.height*z),0),(i%4*480,i//4*400))
s.save(A+'sheet_kid.png')
