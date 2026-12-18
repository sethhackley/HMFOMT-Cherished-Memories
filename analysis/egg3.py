from egg2 import *
T=[]
def keep(tag,d=None): T.append(tag)
stew('EC1_',1,'200 a 100 a 100 a 120 a 150 a 60 150 shot 60 shot 60 shot 60 shot 40 shot 40 shot'.split())                 # the animation itself
d=stew('EC2_',0,'200 a 100 a 100 a 120 a 150 a 60 300 300 shot 900 shot'.split()); print('EGG plain poison',d[G+16:G+19].hex(),d[FLD+4*711+3],d[FLD+4*712+3])
run('EC3_',SRC,'Proc034(1, 1)\nProc0AB()\n'+warp(0),EMPTY+[H(10)],'900 shot'.split()*8)                                  # credits as after a wedding
stew('EC4_',1,('200 a 100 a 100 a 120 a 150 a 60 6000 start 120 start 120 start 120 shot a 120 shot a 480 shot').split())           # the save afterwards
run('EC5_',SRC,warp(3)+'Proc048(45)\n'+MARKED,EMPTY+[H(10)],'l 60 shot start 120 right 30 a 120 shot down 30 shot a 60 shot a 100 shot a 100 shot a 200 shot'.split())
fs=[]
for t in ('EC1_','EC2_','EC3_','EC4_','EC5_'): fs+=sorted(glob.glob(A+f'shots/{t}*.png'))+['']*((-len(glob.glob(A+f'shots/{t}*.png')))%8)
o=Image.new('RGB',(240*8,160*(len(fs)//8)))
for i,f in enumerate(fs):
    if f: o.paste(Image.open(f),(i%8*240,i//8*160))
o.save(A+'shots/kai.png')
