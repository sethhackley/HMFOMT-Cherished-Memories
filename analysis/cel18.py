from cel16 import *
money=[f'poke={G+0x1AA8:x}:{(80000).to_bytes(4,"little").hex()}']
info=lambda d: ('date',d[G+16:G+19].hex(),'weather',d[G+8],'job',d[GO:GO+2].hex(),'gotz at',int.from_bytes(d[G+0x1F64:G+0x1F66],'little')&1023,'gold',int.from_bytes(d[G+0x1AA8:G+0x1AAC],'little'),'built',d[FLD+4*1000+3:FLD+4*1004][0::4],'lumber',d[G+500:G+504].hex())
BUY='down 10 '*5+'a 60 shot a 60 shot a 60 shot a 100 shot a 100 shot a 100 shot a 100 shot'
S=A+'saves/cellar_ordered.sav'
if __name__=='__main__':
    d=run('CS_',SRC,'Proc03F(40, 600)\n'+at(40,200,125,1),NONE+money+[H(12)],('a 60 a 100 '+BUY).split()+'b 100 b 100 b 100'.split()); print(info(d)); sheet('CS_','kai.png',4)
