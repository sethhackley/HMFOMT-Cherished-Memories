from st8 import *
lot=[f'poke={G+0x1AA8:x}:{(200000).to_bytes(4,"little").hex()}']
def gotz(tag,wood,stone,keys,src=SRC):
    d=run(tag,src,f'Proc03F(40, {wood})\n'+at(40,200,125,1),(['left:8','20'] if src==BOY else [])+NONE+lot+bag([])+[H(12)],stones(stone)+keys.split())
    print('EGG',tag,'gold',int.from_bytes(d[G+0x1AA8:G+0x1AAC],'little'),'lumber',int.from_bytes(d[G+0x24:G+0x26],'little')&0x3FF,'stones',count(d),'job',d[G+0x1F78:G+0x1F7A].hex(),'flag',d[FLD+4*1010+3])
if __name__=='__main__':
    O='shot a 60 a 100 '+'down 10 '*2+'shot a 60 shot a 100 shot a 100 shot '
    gotz('GA_',999,999,O+'down 20 shot a 100 shot a 100 shot')
    gotz('GB_',999,999,O+'a 100 shot a 100 shot')
    gotz('GC_',50,999,O+'a 100 shot a 100 shot')
    gotz('GD_',999,5,O+'a 100 shot a 100 shot')
    gotz('GE_',50,5,O+'a 100 shot a 100 shot')
    gotz('GF_',999,999,O+'down 20 down 20 shot a 100 shot')
    gotz('GG_',999,999,O+'b 60 shot a 60 shot')
    film([f'G{c}_' for c in 'ABCDEFG'],8)
