from stew_test_saves import *
import sys
def store1(i,v): return f'poke={FLD+4*i+3:x}:{v:02x}'
def stones(n): return [store1(1004+i,c) for i,c in enumerate(b'STON')]+[store1(1008,n&255),store1(1009,n>>8)]
def count(d): return bytes(d[FLD+4*(1004+i)+3] for i in range(4)), d[FLD+4*1008+3]|d[FLD+4*1009+3]<<8
def film(tags,cols=6):
    fs=[f for t in tags for f in sorted(glob.glob(A+f'shots/{t}*.png'))]; o=Image.new('RGB',(240*cols,160*((len(fs)+cols-1)//cols)))
    for i,f in enumerate(fs): o.paste(Image.open(f),(i%cols*240,i//cols*160))
    o.save(A+'shots/kai.png')
if __name__=='__main__':
    ob=lambda d:(d[F+0x54:F+0x58].hex(),count(d))
    for tag,src,day_ in (('ST0_',SRC,(1,0,5)),('ST1_',BOY,(1,3,5))):
        pre=(['left:8','20'] if src==BOY else [])+NONE+bag([])+[day(*day_),H(12)]
        d=run(tag,src,at(2,856,124,1),pre,['shot']+stones(257)+'a 60 shot right:4 20 a 60 shot left:90 20 up:10 20 a 60 shot a 60 shot a 60 shot'.split())
        print('EGG',tag,ob(d))
    film(('ST0_','ST1_'))
