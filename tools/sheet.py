import glob,sys
from PIL import Image
f=sorted(glob.glob(sys.argv[1]+'[0-9]*.png')); im=[Image.open(x) for x in f]; w,h=im[0].size
s=Image.new('RGB',(w*4,h*((len(im)+3)//4)))
for i,x in enumerate(im): s.paste(x,(i%4*w,i//4*h))
s.save(sys.argv[2])
