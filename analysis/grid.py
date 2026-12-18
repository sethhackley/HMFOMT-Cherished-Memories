"""grid.py PREFIX OUT COLS W H: contact sheet of a prefix"""
import glob,sys
from PIL import Image
S='/var/home/Seth/Projects/fomt-plus/analysis/shots/'; p,o,c,w,h=sys.argv[1],sys.argv[2],*map(int,sys.argv[3:6])
f=sorted(glob.glob(S+p+'*.png')); s=Image.new('RGB',(w*c,h*((len(f)+c-1)//c)))
for i,x in enumerate(f): s.paste(Image.open(x).resize((w,h)),(i%c*w,i//c*h))
s.save(S+o)
