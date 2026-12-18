"""The TV at 4:44 AM (and 4:30, for comparison): walk up to it and press A."""
import sys
from where_kai import *
out=sys.argv[2] if len(sys.argv)>2 else 'kai.png'
# the clock: hour 5 bits, minute 6 bits, from G+0x12
def tv(tag,src,h,m,r,n=10):
    trace(tag,src,['600','start','120','start','120','a','120','a','480',f'poke={G+0x12:x}:{h|(m&7)<<5:02x}',f'poke={G+0x13:x}:{0x78|m>>3:02x}','30']+'up:60 10 shot a 60 shot'.split()+'a 60 shot 300 shot'.split()*n+'b 60 shot b 60 shot left:30 down:30 30 shot'.split(),r)
tv('T1_',A+'saves/boy_Mary_wed.sav',4,44,R+'build/fomt-plus.gba'); sheet('T1_','kai.png',5)
