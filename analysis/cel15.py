from cellar import *
from cel14 import S,stand
F=G+0x1BD8
import glob
from PIL import Image
home='right:4 10 up:100 10 left:150 10 up:60 100 shot'.split()
res=[]
for k,(tag,st) in enumerate((('CO_',(3,5,0)),('CP_',(5,5,4)),('CQ_',(4,5,2)))):
    d=go(tag,warp(3,368,264),EMPTY+S((0,0,0),(1,0,0),(2,3,0),st)+[H(10)],['shot','right:10','10','a','100','shot','a','100','shot','a','100','shot','a','60','left:10','10','up:100','10','left:80','10','up:60','100','shot'],cols=5); print('ripe',st,stand(d)[3],d[F+0x54:F+0x58].hex())
fs=sorted(glob.glob(A+'shots/C[OPQ]_*.png')); o=Image.new('RGB',(240*5,160*((len(fs)+4)//5)))
for i,f in enumerate(fs): o.paste(Image.open(f),(i%5*240,i//5*160))
o.save(A+'shots/kai.png')
