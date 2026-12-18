"""The basement level by level: order at Gotz's, the last night of work, the room above before and after."""
from cel18 import *
import glob
from PIL import Image
MISS=FLD+4*710+3
def sheet2(tags,cols=5):
    fs=[f for t in tags for f in sorted(glob.glob(A+f'shots/{t}*.png'))]; o=Image.new('RGB',(240*cols,160*((len(fs)+cols-1)//cols)))
    for i,f in enumerate(fs): o.paste(Image.open(f),(i%cols*240,i//cols*160))
    o.save(A+'shots/kai.png')
def lv(m): return NONE if m is None else EMPTY+[store(710,m)]
if __name__=='__main__':
    from cel11 import crops,st
    tags=[]
    for m in (None,3,2,1,0):
        t=f'DA{m}_'; tags.append(t)
        d=run(t,SRC,'Proc03F(40, 600)\n'+at(40,200,125,1),lv(m)+money+[H(12)],('a 60 a 100 '+'down 10 '*5+'shot a 60 shot a 60 a 100 shot b 100 b 100 b 100').split()); print('order',m,info(d),'lumber left',d[G+500:G+508].hex())
        if m==0: continue
        full=crops+st if m else crops
        d=run('DB_',SRC,SLEEP,lv(m)+(full if m else [])+[day(1,1,11),H(20),f'poke={GO:x}:1f01'],'600 b 100 b 100 600'.split())
        print('finished',m,'->',d[MISS],info(d)[7:10],info(d)[5],'plots kept',sum(d[FLD+4*i+3]!=0 for i in range(693)),'stands',[d[FLD+4*(694+4*n)+3] for n in range(4)])
    sheet2(tags,3)
