from cel16 import *
money=[f'poke={G+0x1AA8:x}:{(80000).to_bytes(4,"little").hex()}']
o='a 60 a 100 shot down 10 shot down 10 shot down 10 shot down 10 shot down 10 shot down 10 shot'.split()
d=run('CS_',SRC,'Proc03F(40, 600)\n'+at(40,200,125,1),NONE+money+[H(12)],o); sheet('CS_','kai.png',4)
