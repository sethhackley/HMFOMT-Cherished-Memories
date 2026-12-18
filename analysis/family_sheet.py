import sys; from PIL import Image
S='/var/home/Seth/Projects/fomt-plus/analysis/shots/'; n=sys.argv[1]; y=0; ims=[]
import glob
for s in sys.argv[2:]:
    fs=sorted(glob.glob(S+f'W{n}{s}_*.png')); fs=[f for f in fs if not f.endswith('_.png')]; last=None
    for f in fs:
        i=Image.open(f).convert('RGB')
        c=i.getcolors(1<<16)
        if c and len(c)==1 or i.getpixel((5,100))==i.getpixel((5,60))==i.getpixel((100,5)) and len(c)<12: continue
        d=i.tobytes()
        if d==last: continue
        last=d; ims.append(i)
o=Image.new('RGB',(8*240,(len(ims)+7)//8*160))
for k,i in enumerate(ims): o.paste(i,(k%8*240,k//8*160))
o.save(S+'kai.png'); print(len(ims),o.size)
