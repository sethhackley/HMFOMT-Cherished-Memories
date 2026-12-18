from ep1 import *
import ep1
T='down=l 10 a 40'
open_='start 60 '+'right 20 '*4+'a 100 '
down='down:8 30 '*4
def pg(tag,src,pre,wood,st,keys): return run(tag,src,f'Proc03F(40, {wood})\n'+at(2,700,130,0),pre+NONE+bag([])+[day(1,1,5),H(10)],(stones(st) if st is not None else [])+keys.split())
pg('EA_',BOY,['left:8','20'],999,999,open_+down+'shot')
pg('EB_',SRC,[],0,0,open_+down+'shot')
d=pg('EC_',SRC,[],77,88,open_+down+'right 40 left 40 '*25+down+'shot b 60 b 60 shot down:40 30 shot '+open_+down+'shot'); print('EGG still running',count(d))
pg('ED_',SRC,[],5,None,open_+down+'shot')
L='01590000'
d=run('EE_',SRC,at(2,700,230,0),NONE+bag([L]*3)+[day(1,1,5),H(8)]+clear,f'{T} a 60 shot a 60 shot'.split()); print('EGG lumber on the field, picked up',d[F+0x54:F+0x58].hex())
for x in (700,692,708):
    d=run('EF_',SRC,'Proc03F(40, 10)\n'+at(2,x,124,1),NONE+bag([L]*3)+[day(1,1,5),H(8)],f'{T} a 60 shot'.split()); print('EGG lumber to the woodbin',x,d[F+0x54:F+0x58].hex(),int.from_bytes(d[G+0x24:G+0x26],'little')&0x3FF)
film(['EA_','EB_','EC_','ED_','EE_','EF_'],4)
