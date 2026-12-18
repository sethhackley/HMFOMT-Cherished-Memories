from st8 import *
import family
from st18 import fence
S_='if Func03E(1) == 3\n{\n'+at(2,792,196,0)+'}\nelse\n{\n'+family.SLEEP+'}\n'
run('WN_',BOY,S_,['left:8','20',day(1,2,30),H(8)],['300']+'a 150 '.split()*12+['600']+[x.replace(':000000',':030000') for x in clear]+[x[:x.index(':')+1]+'%02x'%(int(x[x.index(':')+1:][:2],16)|3)+x[x.index(':')+3:] for x in fence(0x16,31)]+[H(10),'a','200','shot'])
film(('WN_',),1)
