"""The Lv99 mushroom: picked from a log, looked at in the bag; then the pot, the stew, the credits and the title."""
from cellar import *
from cel14 import S
import glob
from PIL import Image
sys.path.insert(0,R+'mod'); import romance
V=romance.STAND_FLAGS; F=G+0x1BD8; SCENE=f'Proc034(2, 1)\nProc016(6, 198, 232)\nSetEntityPosition(0, 222, 250, 0)\nSetEntityPosition(13, 222, 232, 0)\nProc035(2, 1)\nProc048(45)\n'
def sheet3(tag,cols=6):
    fs=sorted(glob.glob(A+f'shots/{tag}*.png'),key=lambda f:int(f[len(A+'shots/'+tag):-4])); o=Image.new('RGB',(240*cols,160*((len(fs)+cols-1)//cols)))
    for i,f in enumerate(fs): o.paste(Image.open(f),(i%cols*240,i//cols*160))
    o.save(A+'shots/kai.png')
if __name__=='__main__':
    d=run('EA_',SRC,warp(3,368,264),EMPTY+S((0,0,0),(1,0,0),(2,3,0),(6,5,0))+[H(10)],'right:10 10 a 100 shot a 120 shot a 100 shot a 60 shot l 120 shot select 60 shot b 60 shot'.split()); print('EGG held',d[F+0x54:F+0x5C].hex(),d[F+0x60:F+0x74].hex()); sheet3('EA_',4)
