# does the town mind? the morning's own question (is there golden lumber on the farm?), then out of the front door
from st8 import *
ask='Proc03F(572, Func0C9())\n'
day5=[day(1,1,5),H(8)]
posts=[obj(i,0x16,1,31) for r in range(6,20) for i in range(43*r+4,43*r+38,2)]
for tag,more in (('TA_',[]),('TB_',[obj(43*12+21,0x1A)])):
    d=run(tag,SRC,ask+at(29,300,150,0),NONE+bag([])+day5+clear+posts+more,'60 shot down:60 30 right:6 10 down:80 150 shot 120 shot a 100 shot a 100 shot a 100 shot'.split())
    print('EGG',tag,'posts',sum(P(d,i)['t']=='0x16' and P(d,i)['st']==8 for i in range(1075)),'loc',d[F:F+8].hex())
film(['TA_','TB_'],6)
