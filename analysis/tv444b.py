"""Mashing A and B for a long time at 4:44: does it ever end?"""
from where_kai import *
def at444(tag,r,keys,src=A+'saves/boy_Mary_wed.sav',pre=[]):
    trace(tag,src,['600','start','120','start','120','a','120','a','480',*pre,f'poke={G+0x12:x}:{4|(44&7)<<5:02x}',f'poke={G+0x13:x}:{0x78|44>>3:02x}','30']+'up:60 10 a 60'.split()+keys.split(),r)
if __name__=='__main__':
    at444('T2_',R+'build/fomt-plus.gba','a 100 b 100 '*60+'shot left:60 shot left:60 shot b 60 shot'); sheet('T2_','kai.png',4)
