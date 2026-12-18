"""The dog (Data 2 of fixes-test, sleeping), Mary's first words with a baby, Carter."""
from dogtrap import *
from PIL import Image
NEW=R+'build/fomt-plus.gba'; o=Image.new('RGB',(1440,640))
def put_row(tag,y):
    for x,f in enumerate(sorted(glob.glob(A+f'shots/{tag}*'))[:6]): o.paste(Image.open(f).convert('RGB'),(x*240,y*160))
def clean(tag):
    for x in glob.glob(A+f'shots/{tag}*'): os.remove(x)
# nights with the dog placed at several spots, house level 1 and 2; and the night the house is built
SL='a 150 '*12
clean('FD_'); rom('sl',{i:SLEEP for i in t})
for lv,x,y in ((2,94,75),(2,200,60),(2,300,75),(2,94,140),(1,94,75),(1,200,60)):
    d=ram(LD+[f'poke={H0:x}:{q[H0]&0xfc|lv:02x}',put(x,y),H(20),'down:4','10','a','300']+(SL+'600').split(),R+'build/tmp-sl.gba','FD',shutil.copy(src,R+'build/tmp-q.sav'))
    print('>> level',lv,'dog',(x,y),'->',loc(d[G+0x1C70:]),'day',(d[G+17]>>2)+1,'bytes',d[G+0x1C70:G+0x1CA0].hex()==q[G+0x1C70:G+0x1CA0].hex())
B1=d[G+0x1F78]; 
for lv in (0,1):
    d=ram(LD+[f'poke={H0:x}:{q[H0]&0xfc|lv:02x}',put(94,75),f'poke={G+0x1F78:x}:11',H(20),'down:4','10','a','300']+(SL+'600').split(),R+'build/tmp-sl.gba','FD',shutil.copy(src,R+'build/tmp-q.sav'))
    print('>> build: level',lv,'->',d[H0]&3,'dog',loc(d[G+0x1C70:]),'construction',hex(d[G+0x1F78]),'day',(d[G+17]>>2)+1)
src2=A+'saves/boy_Mary_wed.sav'; clean('FM_')
run('FM_',src2,'Proc03F(204, 2)\nProc038(1014)\n',[H(9),'down:4','10'],'200 shot a 200 shot a 200 shot'.split()); put_row('FM_',0)
for k,ans in enumerate(([],['down','30'])):
    clean(f'FC{k}'); run(f'FC{k}_',R+'build/fixes-test.sav','Proc03F(131, 2)\nProc03F(243, 2)\nProc038(1024)\n',[day(1,2,14),H(9),'down:4','10'],'a 200 a 200 a 200 a 200 a 200 a 200 a 200 shot'.split() if 0 else '200 shot a 200 shot'.split()+ans+'a 200 shot a 200 shot a 200 shot a 200 shot'.split()); put_row(f'FC{k}_',1+k)
o.save(A+'shots/kai.png')
