from cellar import *
import struct
tag='CC_'
for name,sc in (('mine',warp(0)),('inn',warp(0).replace('576, 288, 176','23, 40, 248').replace('288, 176','40, 248'))):
    d=go(tag,sc,EMPTY+[H(10)],['400','shot']); open(A+name+'.ram','wb').write(d)


for n in ('inn','mine'):
    d=open(A+n+'.ram','rb').read()
    print(n,'map',d[0x27f0:0x2810].hex(' ',4)); print(n,d[0x39050:0x39090].hex(' ',4)); os.remove(A+n+'.ram')
